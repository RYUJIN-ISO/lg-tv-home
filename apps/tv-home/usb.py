# USB pictures + saving cropped wallpapers for NYX (run as root via exec).
#   python3 usb.py list                 stage pictures from /tmp/usb/* into cache/usb/,
#                                       print [{name, url, w, h}]
#   python3 usb.py chunk <id> <base64>  append part of a cropped JPEG
#   python3 usb.py finish <id> <name>   decode it into the library (library.py)
#   python3 usb.py screen <id> <file> <sig> <w> <h>   a screen-size copy (see SCREENS)
#   python3 usb.py screen-none <file> <sig>          the picture needs none
#   python3 usb.py move | move-state    take over the old library on /var (library.py)
# The web runtime can't read files outside the app folder, hence the staging.
import base64, glob, json, os, re, shutil, struct, sys, time

APP = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, APP)
import library as lib   # noqa: E402  (next to this file)
from library import LIB, THUMBS, free_bytes, path_of, write_new   # noqa: E402

CACHE = os.path.join(APP, "cache")
STAGE = os.path.join(CACHE, "usb")
# Screen-size copies of the pictures (at most 3840x2160, the TV's own
# resolution), made by NYX in the background (makeScreens in app.js): the
# TV's decoder refuses the full pictures in the background (img.decode), so
# the gallery used to show a soft preview, then hitch. They live on the app
# partition (3.7 GB free; /var is small) next to the apps, so they survive
# reinstalls, and get hard-linked into cache/ (cache.js): the web runtime
# loads nothing from outside the app folder and follows no symlinks there.
# Named <file>.<sig>.<w>x<h>.jpg (sig: the picture's size and time, so a
# turned or cut picture gets a new one); <file>.<sig>.none: no copy needed.
SCREENS = "/media/developer/atvhome-screens"
EXT = re.compile(r"\.(jpe?g|png)$", re.I)
MAX_FILES, MAX_BYTES = 30, 40 * 1024 * 1024
MIN_FREE = lib.MIN_FREE
SIG = re.compile(r"^[0-9]+-[0-9]+$")


def tmp_path(id_):
    return "/tmp/crop-%s.b64" % safe(id_)


def drop_old_parts():
    """Parts of sends that never finished (NYX closed half way) stay in
    RAM (/tmp) otherwise."""
    for p in glob.glob("/tmp/crop-*.b64") + glob.glob("/tmp/scr-*.b64"):
        try:
            if time.time() - os.path.getmtime(p) > 3600:
                os.remove(p)
        except OSError:
            pass


def size(path):
    """(w, h) from the JPEG SOF / PNG IHDR header, or None."""
    with open(path, "rb") as f:
        head = f.read(26)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:2] != b"\xff\xd8":
            return None
        f.seek(2)
        while True:
            b = f.read(1)
            while b and b != b"\xff":
                b = f.read(1)
            while b == b"\xff":
                b = f.read(1)
            if not b:
                return None
            if b[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                f.read(3)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            seglen = struct.unpack(">H", f.read(2))[0]
            f.seek(seglen - 2, 1)


def list_usb():
    found = []
    for root in glob.glob("/tmp/usb/*/*"):
        for dirpath, dirs, files in os.walk(root):
            if dirpath[len(root):].count(os.sep) >= 4:
                dirs[:] = []
            dirs[:] = [d for d in dirs if not d.startswith(".")]
            for n in files:
                p = os.path.join(dirpath, n)
                if EXT.search(n) and not n.startswith(".") and os.path.getsize(p) <= MAX_BYTES:
                    found.append(p)
    found.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    drop_old_parts()
    shutil.rmtree(STAGE, ignore_errors=True)
    os.makedirs(STAGE, exist_ok=True)
    out = []
    for i, p in enumerate(found[:MAX_FILES]):
        try:
            wh = size(p)
        except Exception:
            wh = None
        if not wh:
            continue
        dst = os.path.join(STAGE, "%02d%s" % (i, os.path.splitext(p)[1].lower()))
        shutil.copyfile(p, dst)
        out.append({"name": os.path.splitext(os.path.basename(p))[0], "url": "cache/usb/" + os.path.basename(dst),
                    "w": wh[0], "h": wh[1]})
    print(json.dumps(out))


def safe(s):
    return re.sub(r"[^A-Za-z0-9_-]", "", s)[:40] or "picture"


cmd = sys.argv[1] if len(sys.argv) > 1 else ""
if cmd == "list":
    list_usb()
elif cmd == "chunk":
    with open(tmp_path(sys.argv[2]), "a") as f:
        f.write(sys.argv[3])
    print("ok")
elif cmd == "finish":
    # finish <id> <name>: the picture into the library under a free name
    # (prints it; nothing when there is no room).
    tmp = tmp_path(sys.argv[2])
    with open(tmp) as f:
        data = base64.b64decode(f.read())
    os.remove(tmp)
    if free_bytes() - len(data) < MIN_FREE:
        sys.exit("full")
    base = safe(sys.argv[3])
    name = base + ".jpg"
    while path_of(name):
        name = "%s-%d.jpg" % (base, int(time.time() * 1000) % 100000)
    write_new(os.path.join(LIB, name), data)
    print(name)
elif cmd == "replace":
    # replace <id> <wallpaper file name>: a picture cut to its crop for good
    # (Crop, ✂): the chunks replace the file in one step, under the same name.
    # (A picture still in the old library: the new file goes to LIB.)
    tmp = "/tmp/crop-%s.b64" % safe(sys.argv[2])
    name = os.path.basename(sys.argv[3])
    was = path_of(name)
    if not was:
        sys.exit("no such picture: " + name)
    with open(tmp) as f:
        write_new(os.path.join(LIB, name), base64.b64decode(f.read()))
    os.remove(tmp)
    if was != os.path.join(LIB, name):
        os.remove(was)
    print("ok")
elif cmd == "delete":
    # delete <wallpaper file name>: the picture, its preview and its screen
    # copy go.
    name = os.path.basename(sys.argv[2])
    if not path_of(name):
        sys.exit("no such picture: " + name)
    for d in (LIB, lib.OLD):            # (in both while an old library is moved)
        for extra in (os.path.join(d, name), os.path.join(d, "thumbs", name)):
            if os.path.isfile(extra):
                os.remove(extra)
    for extra in glob.glob(os.path.join(SCREENS, glob.escape(name) + ".*")):
        os.remove(extra)
    # and its entries in the side files (fingerprint, date the phone read);
    # meta.json (cache.js) drops it at the next listing
    for side in ("prints.json", "taken.json", "authors.json"):
        d = lib.json_get(side)
        if d.pop(name, None) is not None:
            lib.json_put(side, d)
    print("ok")
elif cmd == "thumb":
    # thumb <name> <b64>: the 640x360 preview of an imported picture
    write_new(os.path.join(THUMBS, safe(sys.argv[2]) + ".jpg"), base64.b64decode(sys.argv[3]))
    print("ok")
elif cmd == "thumbfor":
    # thumbfor <wallpaper file name> <b64>: a library picture's preview (its
    # crop), under the same name as the picture so cache.js pairs them. It
    # is linked into cache/ here too and its URL printed (as cache.js would
    # give it), so NYX shows it without listing everything again.
    name = os.path.basename(sys.argv[2])
    if not path_of(name):
        sys.exit("no such picture: " + name)
    dst = os.path.join(THUMBS, name)
    write_new(dst, base64.b64decode(sys.argv[3]))
    old = os.path.join(lib.OLD, "thumbs", name)
    if os.path.isfile(old):
        os.remove(old)
    try:
        lib.link(dst, os.path.join(CACHE, "th-" + name))
        print("cache/th-%s?v=%d" % (name, int(os.path.getmtime(dst))))
    except OSError:
        print("ok")
elif cmd == "by":
    # by <name or -> <wallpaper file name> [...]: who made the pictures (- clears it).
    who = sys.argv[2]
    if who != "-" and not re.match(r"^[^\x00-\x1f'\"\\<>]{1,40}$", who):
        sys.exit("bad name")
    d = lib.json_get("authors.json")
    for name in sys.argv[3:]:
        name = os.path.basename(name)
        if not path_of(name):
            continue
        if who == "-":
            d.pop(name, None)
        else:
            d[name] = who
    lib.json_put("authors.json", d)
    print("ok")
elif cmd == "fp":
    # fp <wallpaper file name> <16 hex> [<name> <hex> …]: fingerprints (NYX,
    # fingerprint() in app.js), so duplicates under another name are found.
    new = {}
    for name, fp in zip(sys.argv[2::2], sys.argv[3::2]):
        name = os.path.basename(name)
        if path_of(name) and re.match(r"^[0-9a-f]{16}$", fp):
            new[name] = fp
    if not new:
        sys.exit("bad picture or fingerprint")
    d = lib.json_get("prints.json")
    d.update(new)
    lib.json_put("prints.json", d)
    print("ok")
elif cmd in ("screen", "screen-none"):
    # screen <id> <file> <sig> <w> <h>: the screen-size copy sent in parts
    # (sh appends them to /tmp/scr-<id>.b64: no Python per part), into
    # SCREENS and linked into cache/; prints its URL. screen-none <file>
    # <sig>: the picture is small enough itself.
    none = cmd == "screen-none"
    args = sys.argv[2:]
    if none:
        args = [""] + args + ["0", "0"]
    id_, name, sig, w, h = args[:5]
    name = os.path.basename(name)
    src = path_of(name)
    if not src or not SIG.match(sig) or not (w + h).isdigit():
        sys.exit("bad picture")
    st = os.stat(src)
    if sig != "%d-%d" % (st.st_size, int(st.st_mtime)):
        sys.exit("changed")            # turned or cut meanwhile: made again later
    os.makedirs(SCREENS, exist_ok=True)
    for old in glob.glob(os.path.join(SCREENS, glob.escape(name) + ".*")):
        os.remove(old)
    if none:
        open(os.path.join(SCREENS, "%s.%s.none" % (name, sig)), "w").close()
        print("ok")
    else:
        tmp = "/tmp/scr-%s.b64" % safe(id_)
        with open(tmp) as f:
            data = base64.b64decode(f.read())
        os.remove(tmp)
        if data[:2] != b"\xff\xd8":
            sys.exit("not a JPEG")
        dst = os.path.join(SCREENS, "%s.%s.%sx%s.jpg" % (name, sig, w, h))
        write_new(dst, data)
        lib.link(dst, os.path.join(CACHE, "scr-" + name + ".jpg"))
        print("cache/scr-%s.jpg?v=%s" % (name, sig))
elif cmd == "move":
    print(json.dumps(lib.move_start(os.path.abspath(__file__))))
elif cmd == "move-run":
    lib.move_run()
elif cmd == "move-state":
    print(json.dumps(lib.move_state()))
else:
    sys.exit("usage: usb.py list | chunk <id> <b64> | finish <id> <name> | thumb <name> <b64> | thumbfor <file> <b64> | "
             "replace <id> <file> | fp <file> <hex> | screen <id> <file> <sig> <w> <h> | screen-none <file> <sig>")
