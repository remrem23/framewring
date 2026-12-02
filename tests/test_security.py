"""Security and launch (1.0): history import checks field types and never touches the file system for imported
entries (UNC paths); add_path makes paths absolute; the release tag is checked; "Install update" runs once;
another Windows user's copy is not taken for ours; Explorer is started by its full path; the update timer
does not keep the process alive. No compression, no Recycle Bin."""
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fwtest import T  # noqa: E402

t = T("security")
app = t.start()
check = t.check
V = t.V
route = lambda p, b: app.H.route(app.H.__new__(app.H), p, b)  # noqa: E731

# 1. import: wrong field types are dropped (no crash), unknown fields are dropped
f1 = os.path.join(V, "types.json")
json.dump([{"t": [1], "src": "C:/x/a.mp4", "out": "C:/x/c/a.mp4", "name": {"x": 1}, "size": "big", "out_size": 5,
            "vmaf": "97", "evil": "<img>", "replaced": "yes"},
           {"t": 7, "src": "C:/x/b.mp4", "out": "C:/x/c/b.mp4", "name": "b", "size": 10, "out_size": 4, "vmaf": 95.5}],
          open(f1, "w"))
try:
    r = route("/api/hist_import", {"path": f1})
    err = None
except Exception as e:
    r, err = None, e
imp = [h for h in app.HISTORY["items"] if h.get("imported")]
bad = next((h for h in imp if h["src"] == "C:/x/a.mp4"), {})
good = next((h for h in imp if h["src"] == "C:/x/b.mp4"), {})
check("1a import with wrong field types does not fail", err is None and r and r["added"] == 2, (err, r))
check("1b wrong-typed and unknown fields are dropped", not any(k in bad for k in ("t", "name", "size", "vmaf", "evil", "replaced"))
      and bad.get("out_size") == 5, sorted(bad))
check("1c well-typed fields are kept", good.get("t") == 7 and good.get("vmaf") == 95.5 and good.get("name") == "b", sorted(good))

# 2. imported entries: the replace window does not touch the file system for them (UNC -> NTLM hash leak)
unc = "\\\\192.0.2.1\\share\\clip.mp4"
f2 = os.path.join(V, "unc.json")
json.dump([{"t": 9, "src": unc, "out": "\\\\192.0.2.1\\share\\compressed\\clip.mp4", "name": "clip", "size": 10,
            "out_size": 4}], open(f2, "w"))
route("/api/hist_import", {"path": f2})
touched = []
_isfile, _stat, _exists = os.path.isfile, os.stat, os.path.exists


def spy(fn):
    def w(p, *a, **kw):
        if str(p).startswith("\\\\192.0.2.1"):
            touched.append(str(p))
            raise OSError("blocked by the test")
        return fn(p, *a, **kw)
    return w


os.path.isfile, os.stat, os.path.exists = spy(_isfile), spy(_stat), spy(_exists)
try:
    cs = app.replace_candidates()
finally:
    os.path.isfile, os.stat, os.path.exists = _isfile, _stat, _exists
cu = next((c for c in cs if c["src"] == unc), None)
check("2 imported UNC entry: blocked as imported, the file system is not touched",
      cu and t.keys(cu["block"]) == ["rep.b.imported"] and not touched, (cu and t.keys(cu["block"]), touched[:3]))

# 3. add_path makes a relative path absolute
rel = t.mk("rel.mp4", dur=1)
os.chdir(V)
app.add_path("rel.mp4")
check("3 add_path stores an absolute path", os.path.isabs(app.JOBS[-1]["path"])
      and os.path.normcase(app.JOBS[-1]["path"]) == os.path.normcase(rel), app.JOBS[-1]["path"])
os.chdir(t.work)


# 4. the release tag from GitHub is checked before it reaches the page
class Resp:
    def __init__(self, body):
        self.body = json.dumps(body).encode()

    def read(self, *a):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


orig_get = app._http_get
app.SETTINGS["update_check"] = True
for tag, want in (("v9.9.9');alert(1);//", ""), ("v9.9.9", "9.9.9")):
    app.UPDATE.update(latest="", setup=None, sums=None)
    app._http_get = lambda url, timeout=15, tag=tag: Resp({"tag_name": tag, "assets": [], "html_url": ""})
    app.check_update()
    check("4 release tag %r -> latest %r" % (tag[:12], want), app.UPDATE["latest"] == want, app.UPDATE["latest"])
app._http_get = orig_get
check("4b the 'Later' button does not put the tag into inline JS", "fw_upd_skip','${" not in app.HTML)

# 5. a double click on "Install update" starts one download. The checks before the download are made slow on purpose
#    (as on a busy PC): the second click arrives while the first one has not started downloading yet.
calls = []


def slow_get(url, timeout=15):
    calls.append(url)
    time.sleep(0.8)
    raise OSError("no network in the test")


def slow_kind():
    time.sleep(0.5)
    return "installer"


orig_kind = app.install_kind
app.install_kind = slow_kind
app._http_get = slow_get
app.UPDATE.update(state="", setup="https://github.com/remrem23/framewring/releases/download/v9/F-setup.exe",
                  sums="https://github.com/remrem23/framewring/releases/download/v9/SHA256SUMS.txt")
route("/api/update_install", {})
route("/api/update_install", {})
time.sleep(2)
app._http_get, app.install_kind = orig_get, orig_kind
check("5 double 'Install update' -> one download", len(calls) == 1 and app.UPDATE["state"] == "error", (len(calls), app.UPDATE["state"]))
app.UPDATE.update(state="", err=None, latest="", setup=None, sums=None)

# 6. another Windows user's copy on the same PC (shared ports) is not taken for ours
srv = app.Server(("127.0.0.1", 0), app.H)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
try:
    other = app.zhmyh_at(port, uid="someone-else")
except TypeError as e:
    other = "TypeError: %s" % e
check("6a our own copy answers the ping", app.zhmyh_at(port) is True)
check("6b a copy of another user is not ours", other is False, other)

# 7. Explorer: full path, the selected file in quotes (commas in names)
popen = []
orig_popen = app.subprocess.Popen
app.subprocess.Popen = lambda *a, **kw: popen.append(a[0])
try:
    fc = os.path.join(V, "a, b.mp4")
    open(fc, "wb").write(b"x")
    app.open_folder(fc)
finally:
    app.subprocess.Popen = orig_popen
cmd = popen[0] if popen else None
want_exe = os.path.join(os.environ.get("SystemRoot") or "C:\\Windows", "explorer.exe")
check("7 Explorer by its full path, file in quotes", isinstance(cmd, str) and cmd.lower().startswith('"%s"' % want_exe.lower())
      and cmd.endswith('/select,"%s"' % fc), cmd)

# 8. the update check timer does not keep the process alive after the window is closed
tm = app._later(60, lambda: None)
check("8 update timer is a daemon thread", tm.daemon, tm.daemon)
tm.cancel()
t.finish()
