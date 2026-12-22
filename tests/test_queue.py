"""Queue checks: "Compress" on one row (/api/start_one) touches only that file, files run in the order they were
queued, a file queued during work goes behind the current one, wrong ids and statuses are refused, "Compress all",
"Test" and "Retry" work as before. Also what the page is told after files are added or dropped onto the window."""
import json
import os
import shutil
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fwtest import T  # noqa: E402

t = T("queue")
app = t.start()
check, V = t.check, t.V
route = lambda p, b=None: app.H.route(app.H.__new__(app.H), p, b or {})  # noqa: E731
route("/api/settings", {"preset": "x265", "quality": "balanced", "speed": "fast", "skip": False, "outdir": ""})


def refused(path, body):
    """The error key of a refused request, None if it was accepted."""
    try:
        route(path, body)
    except app.UserError as e:
        return e.k
    return None


def wait(cond, limit=60):
    t0 = time.time()
    while not cond() and time.time() - t0 < limit:
        time.sleep(0.02)
    return cond()


src = t.mk("a.mp4", dur=2, size="320x180", bitrate="4M")
files = [src] + [os.path.join(V, n + ".mp4") for n in "bcdef"]
for f in files[1:]:
    shutil.copy2(src, f)

# ---- adding: the summary for the page
r = route("/api/add", {"paths": files})
check("1 add: all files are counted", (r["added"], r["dup"], r["bad"], r["errors"]) == (6, 0, 0, []), r)
A, B, C, D, E, F = jobs = list(app.JOBS)
r = route("/api/add", {"paths": [files[1]]})
check("1 add: a file already in the list is reported with its row", r["added"] == 0 and r["dup_ids"] == [B["id"]]
      and len(app.JOBS) == 6, r)
empty, sub = os.path.join(V, "empty"), os.path.join(V, "mixed")
os.makedirs(empty), os.makedirs(sub)
shutil.copy2(src, os.path.join(sub, "new.mp4"))
notes, part = os.path.join(sub, "notes.txt"), os.path.join(sub, "x.part.mp4")
open(notes, "w").write("not a video")
shutil.copy2(src, part)
r = route("/api/add", {"paths": [empty, os.path.join(V, "missing.mp4"), part, notes, sub]})
check("1 add: folder without videos, missing file, temporary file, not a video: each has an answer, the rest is added",
      [x["k"] for x in r["errors"]] == ["add.no_video", "err.not_found_path", "add.service"]
      and r["bad"] == 1 and r["added"] == 1, r)

# ---- dropping: pywebview gives the paths to Python, the page reads the result from /api/status
check("2 drop: nothing to report before the first drop", app.snapshot()["drops"] == [])
app.dropped([{"name": "a.mp4", "pywebviewFullPath": files[0]}, {"name": "b.mp4", "pywebviewFullPath": files[1]}])
app.dropped([{"name": "odd.mp4"}])  # pywebview could not match the name to a path
d = json.loads(json.dumps(app.snapshot()["drops"]))
check("2 drop: both results are kept for the page, in order", [x["seq"] for x in d] == [1, 2] and d[0]["dup"] == 2, d)
check("2 drop: a file without a path is reported, not lost", [x["k"] for x in d[1]["errors"]] == ["add.no_path"], d[1])
for _ in range(20):
    app.dropped([{"name": "odd.mp4"}])
d = app.snapshot()["drops"]
check("2 drop: only the last results are kept", len(d) == 10 and d[-1]["seq"] == 22, (len(d), d[-1]["seq"]))
app.JOBS[:] = jobs

# ---- one file. No worker yet: the state right after the request
before = [dict(j) for j in jobs]
route("/api/start_one", {"id": C["id"]})
check("3 one file: only it is queued, in full mode with the current settings",
      C["status"] == "queued" and C["mode"] == "full" and C["settings"] == app.SETTINGS)
check("3 one file: other rows are not changed", all(dict(j) == b for j, b in zip(jobs, before) if j is not C))
check("3 one file: a second request for the same file is refused", refused("/api/start_one", {"id": C["id"]}) == "api.cant_start")
for bad in (999999, None, str(A["id"]), [A["id"]]):
    k = refused("/api/start_one", {"id": bad})
    check("4 wrong id %r is refused" % (bad,), k == "api.cant_start", k)
check("4 no id at all is refused and starts nothing", refused("/api/start_one", {}) == "api.cant_start"
      and [j["status"] for j in jobs].count("queued") == 1)
for st in ("probing", "queued", "running", "done", "skipped"):
    A["status"] = st
    k = refused("/api/start_one", {"id": A["id"]})
    check("4 status %s is refused and stays" % st, k == "api.cant_start" and A["status"] == st, k)
A["status"], info, A["info"] = "error", A["info"], None
check("4 a file without video details is refused", refused("/api/start_one", {"id": A["id"]}) == "api.unreadable"
      and A["status"] == "error")
A["info"] = info
ok_presets = app.CAPS["presets"]
app.CAPS["presets"] = dict(ok_presets, x265={"ok": False})
A["status"] = "ready"
check("4 an unavailable mode is refused", refused("/api/start_one", {"id": A["id"]}) == "api.mode_unavailable"
      and A["status"] == "ready")
app.CAPS["presets"] = ok_presets

# a stopped Test: "Retry" repeats the Test, "Compress" compresses
for st in ("cancelled", "error", "tested", "kept"):
    A["status"], A["mode"] = st, "test"
    route("/api/start_one", {"id": A["id"]})
    check("5 %s after a Test: Compress runs a full compression" % st, (A["status"], A["mode"]) == ("queued", "full"))
A["status"], A["mode"] = "cancelled", "test"
route("/api/retry", {"id": A["id"]})
check("5 Retry still repeats the Test", (A["status"], A["mode"]) == ("queued", "test"))
A["status"], A["mode"], A["test"] = "tested", "test", {"vmaf": 97.0}
route("/api/start_one", {"id": A["id"]})
check("5 the Test result is kept for the compression (its VMAF is used)", A["test"] == {"vmaf": 97.0})

# ---- order of work. The encoder is replaced by a stub that waits, so the order does not depend on the speed of the PC
route("/api/cancel")
check("6 Stop clears the queue", all(j["status"] == "ready" for j in jobs), [j["status"] for j in jobs])
ran, gate = [], threading.Semaphore(0)
real_full, real_test = app.do_full, app.do_test


def stub(mode, status):
    def run(job, s):
        ran.append((job["name"][0], mode))
        gate.acquire()
        job["status"] = status
    return run


app.do_full, app.do_test = stub("full", "done"), stub("test", "tested")
idle = lambda: not any(j["status"] in ("queued", "running") for j in jobs)  # noqa: E731


def finish(n=6):
    """Let everything queued run to the end; returns what ran, in order."""
    for _ in range(n):
        gate.release()
    check("  the queue is finished", wait(idle), [j["status"] for j in jobs])
    while gate.acquire(blocking=False):
        pass
    out = list(ran)
    del ran[:]
    return out


for j in (E, B, D):
    route("/api/start_one", {"id": j["id"]})
threading.Thread(target=app.worker, daemon=True).start()
check("6 the first one pressed starts first", wait(lambda: ran == [("e", "full")]), ran)
route("/api/start_one", {"id": A["id"]})
check("6 during work a file waits behind the current one", A["status"] == "queued" and E["status"] == "running")
check("6 the running file is refused", refused("/api/start_one", {"id": E["id"]}) == "api.cant_start")
out = finish()
check("6 files run in the order they were pressed", out == [(x, "full") for x in "ebda"], out)
check("6 files that were not pressed did not run", C["status"] == F["status"] == "ready", (C["status"], F["status"]))

for j in jobs:
    j["status"] = "ready"
r = route("/api/start", {"mode": "full"})
out = finish()
check("7 Compress all: every file, in list order", r == {"queued": 6} and out == [(x, "full") for x in "abcdef"], out)
for j in jobs:
    j["status"] = "ready"
F["status"] = "done"
r = route("/api/start", {"mode": "test"})
out = finish()
check("7 Test: every unfinished file, in list order", r == {"queued": 5} and out == [(x, "test") for x in "abcde"], out)
for j in jobs:
    j["status"] = "ready"
route("/api/start_one", {"id": D["id"]})
wait(lambda: ran)
r = route("/api/start", {"mode": "full"})
out = finish()
check("7 Compress all after one file: the rest follows in list order", r == {"queued": 5}
      and out == [(x, "full") for x in "dabcef"], out)

# ---- restart: queued files wait again, in the same list order
for j in jobs:
    j["status"] = "ready"
with app.LOCK:
    for j in (F, A):
        app.enqueue(j, "full")
    app.WAKE.clear()
payload = [{k: j.get(k) for k in app.KEEP} for j in jobs]
app.JOBS.clear()
app.save_queue(payload)
app.load_queue()
check("8 after a restart the list order is the same and queued files wait", [j["name"][0] for j in app.JOBS] == list("abcdef")
      and all(j["status"] == "ready" for j in app.JOBS), [(j["name"], j["status"]) for j in app.JOBS])
jobs = list(app.JOBS)
r = route("/api/start", {"mode": "full"})
out = finish()
check("8 Compress all after a restart: list order", out == [(x, "full") for x in "abcdef"], out)

# ---- and for real: one file is compressed, the others have no result
app.do_full, app.do_test = real_full, real_test
for j in jobs:
    j["status"], j["out_path"] = "ready", ""
route("/api/start_one", {"id": jobs[2]["id"]})
wait(idle, 300)
done = os.listdir(os.path.join(V, "compressed")) if os.path.isdir(os.path.join(V, "compressed")) else []
check("9 real compression of one file: one result, the rest is waiting", jobs[2]["status"] == "done" and done == ["c.mp4"]
      and all(j["status"] == "ready" for j in jobs if j is not jobs[2]), (jobs[2]["status"], jobs[2]["error"], done))
t.finish()
