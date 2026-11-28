# Where NYX's picture library lives, shared by usb.py and phone.py.
#
# LIB is on the app partition (several GB free), next to the apps but outside
# every app folder, so reinstalling or removing NYX never touches it.
# cache.js hard-links the pictures into NYX's cache/ (the web runtime
# loads nothing from outside the app folder and follows no symlinks out of
# it; a hard link is the file itself), so each picture is stored once.
# Earlier versions kept the library in OLD on /var (under 1 GB, shared with
# webOS) and copied every picture into cache/: twice the space.
#
# move() takes an old library over, one file at a time: copied, checked
# (SHA-256 of both), only then removed from OLD. Until it is done, a picture
# can be in either place: path_of() finds it, json() reads both side files,
# and cache.js lists both, so nothing is ever missing.
#   python3 usb.py move        start it in the background (once; prints the state)
#   python3 usb.py move-state  {state: idle|moving|done|full|error, done, total}
import hashlib, json, os, re, shutil, sys, time

LIB = "/media/developer/atvhome-pictures"
OLD = "/var/lib/webosbrew/atvhome/wallpapers"
THUMBS = os.path.join(LIB, "thumbs")
SIDE = ("meta.json", "taken.json", "prints.json", "authors.json")   # {file: ...}, see cache.js
PIC = re.compile(r"^[^./][^/]*\.(jpe?g|png|webp)$", re.I)
MIN_FREE = 150 * 1024 * 1024
STATE = "/tmp/atvhome-move.json"
LOCK = "/tmp/atvhome-move.lock"


def free_bytes(path=None):
    path = path or LIB
    os.makedirs(path, exist_ok=True)
    v = os.statvfs(path)
    return v.f_bavail * v.f_frsize


def path_of(name, sub=""):
    """The picture (or with sub="thumbs" its preview) where it is now, or None."""
    name = os.path.basename(name)
    for d in (LIB, OLD):
        p = os.path.join(d, sub, name)
        if os.path.isfile(p):
            return p
    return None


def exists(name):
    return path_of(name) is not None


def write_new(dst, data):
    """dst written in one step (a half-written file never shows up)."""
    d, n = os.path.split(dst)
    os.makedirs(d, exist_ok=True)
    tmp = os.path.join(d, "." + n + ".part")
    with open(tmp, "wb") as o:
        o.write(data)
    os.replace(tmp, dst)


def link(src, dst):
    """dst becomes src itself (a hard link; a copy across file systems)."""
    try:
        os.remove(dst)
    except OSError:
        pass
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def _load(path):
    try:
        with open(path) as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except Exception:
        return {}


def json_get(side):
    """A side file's entries from both places (LIB's win)."""
    d = _load(os.path.join(OLD, side))
    d.update(_load(os.path.join(LIB, side)))
    return d


def json_put(side, d):
    """Writes the side file to LIB, entries of pictures that are gone dropped;
    the one left in OLD goes (its entries are in d, see json_get)."""
    d = {k: v for k, v in d.items() if exists(k)}
    write_new(os.path.join(LIB, side), json.dumps(d).encode())
    try:
        os.remove(os.path.join(OLD, side))
    except OSError:
        pass


def _state(**kw):
    with open(STATE + ".tmp", "w") as f:
        json.dump(kw, f)
    os.replace(STATE + ".tmp", STATE)


def move_state():
    try:
        with open(STATE) as f:
            return json.load(f)
    except Exception:
        return {"state": "idle"}


def old_files():
    """What is still in OLD: (pictures, previews)."""
    def ls(d):
        try:
            return sorted(n for n in os.listdir(d) if PIC.match(n) and os.path.isfile(os.path.join(d, n)))
        except OSError:
            return []
    return ls(OLD), ls(os.path.join(OLD, "thumbs"))


def _sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def _move_one(src, dst_dir):
    n = os.path.basename(src)
    dst = os.path.join(dst_dir, n)
    os.makedirs(dst_dir, exist_ok=True)
    if os.path.exists(dst):
        if _sha(dst) == _sha(src):
            os.remove(src)          # (there already: a move that stopped half way)
            return
        stem, ext = os.path.splitext(n)   # another picture of that name: keep both
        k = 1
        while os.path.exists(os.path.join(dst_dir, "%s-old%d%s" % (stem, k, ext))):
            k += 1
        dst = os.path.join(dst_dir, "%s-old%d%s" % (stem, k, ext))
    part = os.path.join(dst_dir, "." + os.path.basename(dst) + ".part")
    shutil.copyfile(src, part)
    with open(part, "rb") as f:
        os.fsync(f.fileno())
    if _sha(part) != _sha(src):
        os.remove(part)
        raise IOError("copy of %s differs" % n)
    os.replace(part, dst)
    st = os.stat(src)
    os.utime(dst, (st.st_atime, st.st_mtime))   # "added" (meta.json) stays the same
    os.remove(src)


def move_run():
    """The move itself (usb.py move starts it detached). One copy at a time."""
    try:
        fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        try:                                    # a lock left by a move that died
            if time.time() - os.path.getmtime(LOCK) < 3600:
                return
            os.remove(LOCK)
            fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except OSError:
            return
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    try:
        pics, thumbs = old_files()
        total = len(pics) + len(thumbs)
        need = sum(os.path.getsize(os.path.join(OLD, n)) for n in pics) + \
            sum(os.path.getsize(os.path.join(OLD, "thumbs", n)) for n in thumbs)
        if total and free_bytes() - need < MIN_FREE:
            _state(state="full", done=0, total=total)
            return
        done = 0
        _state(state="moving", done=0, total=total)
        # Side files first (merged into LIB's), then previews, then pictures.
        for side in SIDE:
            if os.path.exists(os.path.join(OLD, side)):
                d = _load(os.path.join(OLD, side))
                d.update(_load(os.path.join(LIB, side)))
                write_new(os.path.join(LIB, side), json.dumps(d).encode())
                os.remove(os.path.join(OLD, side))
        for n in thumbs:
            _move_one(os.path.join(OLD, "thumbs", n), THUMBS)
            done += 1
            _state(state="moving", done=done, total=total)
        for n in pics:
            _move_one(os.path.join(OLD, n), LIB)
            done += 1
            _state(state="moving", done=done, total=total)
        for d in (os.path.join(OLD, "thumbs"), OLD):   # only when empty
            try:
                os.rmdir(d)
            except OSError:
                pass
        _state(state="done", done=done, total=total)
    except Exception as e:
        _state(state="error", error=str(e)[:200])
    finally:
        try:
            os.remove(LOCK)
        except OSError:
            pass


def move_start(script):
    """Starts move_run in the background (script: usb.py) unless it runs."""
    import subprocess
    pics, thumbs = old_files()
    if not pics and not thumbs:
        return {"state": "done"}
    if not os.path.exists(LOCK):
        subprocess.Popen([sys.executable, script, "move-run"], start_new_session=True,
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return {"state": "moving"}
