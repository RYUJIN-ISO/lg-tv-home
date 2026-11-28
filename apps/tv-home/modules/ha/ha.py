# Home Assistant lights for TV Home (run as root via exec): the Light button
# turns on one of two scenes, the other one at the next press.
#   python3 ha.py status            {setup, url, a, b, mode}  (never the token)
#   python3 ha.py toggle            the other scene than last time; prints its entity
#   python3 ha.py scenes            [{id, name}] of Home Assistant's scenes
#   python3 ha.py set a=<scene> b=<scene>
#   python3 ha.py setup <url> -     the token on stdin (install.sh; too long to type on the TV)
# The address and a long-lived access token (Home Assistant: your profile >
# Security) live in CONF, readable by root only. Standard library only.
import json, os, re, sys, urllib.error, urllib.request

CONF = "/var/lib/webosbrew/atvhome/ha.json"
SCENE = re.compile(r"^scene\.[a-z0-9_]+$")
URL = re.compile(r"^https?://[A-Za-z0-9.-]+(:[0-9]{1,5})?/?$")
DEFAULT = {"url": "", "token": "", "a": "scene.movie", "b": "scene.relax", "mode": ""}


def conf():
    c = dict(DEFAULT)
    try:
        with open(CONF) as f:
            c.update(json.load(f))
    except Exception:
        pass
    return c


def save(c):
    old = os.umask(0o077)
    try:
        with open(CONF + ".tmp", "w") as f:
            json.dump(c, f)
        os.chmod(CONF + ".tmp", 0o600)
        os.replace(CONF + ".tmp", CONF)
    finally:
        os.umask(old)


def api(c, method, path, body=None):
    if not c["url"] or not c["token"]:
        sys.exit("not set up")
    req = urllib.request.Request(c["url"].rstrip("/") + "/api/" + path, method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Authorization": "Bearer " + c["token"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.load(r)


def main(argv):
    c = conf()
    cmd = argv[0] if argv else "status"
    if cmd == "status":
        print(json.dumps({"setup": bool(c["url"] and c["token"]), "url": c["url"], "a": c["a"], "b": c["b"], "mode": c["mode"]}))
    elif cmd == "toggle":
        scene = c["b"] if c["mode"] == c["a"] else c["a"]
        api(c, "POST", "services/scene/turn_on", {"entity_id": scene})
        c["mode"] = scene
        save(c)
        print(scene)
    elif cmd == "scenes":
        out = [{"id": s["entity_id"], "name": (s.get("attributes") or {}).get("friendly_name") or s["entity_id"]}
               for s in api(c, "GET", "states") if SCENE.match(s.get("entity_id", ""))]
        print(json.dumps(sorted(out, key=lambda s: s["name"].lower())))
    elif cmd == "set":
        for kv in argv[1:]:
            k, _, v = kv.partition("=")
            if k in ("a", "b") and SCENE.match(v):
                c[k] = v
            else:
                sys.exit("bad setting: " + kv)
        c["mode"] = ""
        save(c)
        print("ok")
    elif cmd == "setup":
        token = sys.stdin.read().strip() if argv[2:3] == ["-"] else ""
        if len(argv) < 3 or not URL.match(argv[1]) or not re.match(r"^[A-Za-z0-9._-]{20,}$", token):
            sys.exit("usage: ha.py setup http://<address> -   (the long-lived token on stdin)")
        c["url"], c["token"] = argv[1].rstrip("/"), token
        api(c, "GET", "")               # {"message": "API running."} or an error
        save(c)
        print("ok")
    else:
        sys.exit("unknown command")


if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except urllib.error.HTTPError as e:
        sys.exit("Home Assistant: HTTP %d" % e.code)
    except (urllib.error.URLError, OSError) as e:
        sys.exit("Home Assistant not reachable: %s" % getattr(e, "reason", e))
