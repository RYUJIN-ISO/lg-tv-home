# USB pictures + saving cropped wallpapers for TV Home (run as root via exec).
#   python3 usb.py list                 stage pictures from /tmp/usb/* into cache/usb/,
#                                       print [{name, url, w, h}]
#   python3 usb.py chunk <id> <base64>  append part of a cropped JPEG
#   python3 usb.py finish <id> <name>   decode it into the wallpapers data dir
#   python3 usb.py screen <id> <file> <sig> <w> <h>   a screen-size copy (see SCREENS)
#   python3 usb.py screen-none <file> <sig>          the picture needs none
# The web runtime can't read files outside the app folder, hence the staging.
import base64, glob, json, os, re, shutil, struct, sys, time

APP = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(APP, "cache")
STAGE = os.path.join(CACHE, "usb")
WALLS = "/var/lib/webosbrew/atvhome/wallpapers"
# Screen-size copies of the pictures (at most 3840x2160, the TV's own
# resolution), made by TV Home in the background (makeScreens in app.js): the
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
MIN_FREE = 150 * 1024 * 1024   # as in phone.py: imports go to /var (about 1 GB, shared with webOS)
SIG = re.compile(r"^[0-9]+-[0-9]+$")


def free_bytes(path):
    v = os.statvfs(path)
    return v.f_bavail * v.f_frsize


def tmp_path(id_):
    return "/tmp/crop-%s.b64" % safe(id_)


def drop_old_parts():
    """Parts of sends that never finished (TV Home closed half way) stay in
    RAM (/tmp) otherwise."""
    for p in glob.glob("/tmp/crop-*.b64") + glob.glob("/tmp/scr-*.b64"):
        try:
            if time.time() - os.path.getmtime(p) > 3600:
                os.remove(p)
        except OSError:
            pass


def write_new(dst, data):
    """dst written in one step (a half-written picture never shows up)."""
    d, n = os.path.split(dst)
    tmp = os.path.join(d, "." + n + ".part")
    with open(tmp, "wb") as o:
        o.write(data)
    os.replace(tmp, dst)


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
    os.makedirs(WALLS, exist_ok=True)
    with open(tmp) as f:
        data = base64.b64decode(f.read())
    os.remove(tmp)
    if free_bytes(WALLS) - len(data) < MIN_FREE:
        sys.exit("full")
    base = safe(sys.argv[3])
    name = base + ".jpg"
    while os.path.exists(os.path.join(WALLS, name)):
        name = "%s-%d.jpg" % (base, int(time.time() * 1000) % 100000)
    write_new(os.path.join(WALLS, name), data)
    print(name)
elif cmd == "replace":
    # replace <id> <wallpaper file name>: a picture cut to its crop for good
    # (Crop, ✂): the chunks replace the file in one step, under the same name.
    tmp = "/tmp/crop-%s.b64" % safe(sys.argv[2])
    name = os.path.basename(sys.argv[3])
    dst = os.path.join(WALLS, name)
    if not os.path.isfile(dst):
        sys.exit("no such picture: " + name)
    with open(tmp) as f, open(dst + ".new", "wb") as o:
        o.write(base64.b64decode(f.read()))
    os.remove(tmp)
    os.replace(dst + ".new", dst)
    print("ok")
elif cmd == "delete":
    # delete <wallpaper file name>: the picture, its preview and its screen
    # copy go.
    name = os.path.basename(sys.argv[2])
    dst = os.path.join(WALLS, name)
    if not os.path.isfile(dst):
        sys.exit("no such picture: " + name)
    os.remove(dst)
    for extra in [os.path.join(WALLS, "thumbs", name)] + glob.glob(os.path.join(SCREENS, glob.escape(name) + ".*")):
        if os.path.isfile(extra):
            os.remove(extra)
    # and its entries in the side files (fingerprint, date the phone read);
    # meta.json (cache.js) drops it at the next listing
    for side in ("prints.json", "taken.json"):
        path = os.path.join(WALLS, side)
        try:
            with open(path) as f:
                d = json.load(f)
        except Exception:
            continue
        if d.pop(name, None) is not None:
            with open(path + ".tmp", "w") as f:
                json.dump(d, f)
            os.replace(path + ".tmp", path)
    print("ok")
elif cmd == "thumb":
    # thumb <name> <b64>: the 640x360 preview of an imported picture
    d = os.path.join(WALLS, "thumbs")
    os.makedirs(d, exist_ok=True)
    write_new(os.path.join(d, safe(sys.argv[2]) + ".jpg"), base64.b64decode(sys.argv[3]))
    print("ok")
elif cmd == "thumbfor":
    # thumbfor <wallpaper file name> <b64>: a library picture's preview (its
    # crop), under the same name as the picture so cache.js pairs them. Its
    # copy in cache/ is made here too and its URL printed (as cache.js would
    # give it), so TV Home shows it without listing everything again.
    name = os.path.basename(sys.argv[2])
    if not os.path.isfile(os.path.join(WALLS, name)):
        sys.exit("no such picture: " + name)
    d = os.path.join(WALLS, "thumbs")
    os.makedirs(d, exist_ok=True)
    data = base64.b64decode(sys.argv[3])
    write_new(os.path.join(d, name), data)
    try:
        write_new(os.path.join(CACHE, "th-" + name), data)
        print("cache/th-%s?v=%d" % (name, int(os.path.getmtime(os.path.join(d, name)))))
    except OSError:
        print("ok")
elif cmd == "fp":
    # fp <wallpaper file name> <16 hex> [<name> <hex> …]: fingerprints (TV Home,
    # fingerprint() in app.js), so duplicates under another name are found.
    new = {}
    for name, fp in zip(sys.argv[2::2], sys.argv[3::2]):
        name = os.path.basename(name)
        if os.path.isfile(os.path.join(WALLS, name)) and re.match(r"^[0-9a-f]{16}$", fp):
            new[name] = fp
    if not new:
        sys.exit("bad picture or fingerprint")
    path = os.path.join(WALLS, "prints.json")
    try:
        with open(path) as f:
            d = json.load(f)
    except Exception:
        d = {}
    d = {k: v for k, v in d.items() if os.path.exists(os.path.join(WALLS, k))}
    d.update(new)
    with open(path + ".tmp", "w") as f:
        json.dump(d, f)
    os.replace(path + ".tmp", path)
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
    src = os.path.join(WALLS, name)
    if not os.path.isfile(src) or not SIG.match(sig) or not (w + h).isdigit():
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
        link = os.path.join(CACHE, "scr-" + name + ".jpg")
        try:
            os.remove(link)
        except OSError:
            pass
        try:
            os.link(dst, link)
        except OSError:
            shutil.copyfile(dst, link)
        print("cache/scr-%s.jpg?v=%s" % (name, sig))
else:
    sys.exit("usage: usb.py list | chunk <id> <b64> | finish <id> <name> | thumb <name> <b64> | thumbfor <file> <b64> | "
             "replace <id> <file> | fp <file> <hex> | screen <id> <file> <sig> <w> <h> | screen-none <file> <sig>")
