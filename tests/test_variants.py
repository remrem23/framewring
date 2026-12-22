"""Several results of one file (FW-035): other settings -> a new file next to the first one, the same settings -> skipped
(or only that variant is made anew), foreign files with a variant's name stay, "Compress again", adding a file once more,
"Replace originals" with several variants, history without "audio", restart. CPU modes. Synthetic videos only."""
import json
import os
import shutil
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fwtest import T  # noqa: E402

t = T("variants", need_bin=True)
app = t.start()
check, V, entry, keys = t.check, t.V, t.entry, t.keys
FOREIGN = b"FOREIGN VIDEO, NOT OURS " * 2000
route = lambda p, b=None: app.H.route(app.H.__new__(app.H), p, b or {})  # noqa: E731
_mk = t.mk
SAMPLE = _mk("sample.mp4", dur=2, size="320x180", bitrate="4M")
SAMPLE_MKV = _mk("sample.mkv", dur=2, size="320x180", bitrate="4M")


def src_in(folder, name="clip.mp4"):
    """A copy of the sample in a folder of its own."""
    d = os.path.join(V, folder)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name)
    shutil.copy2(SAMPLE_MKV if name.endswith(".mkv") else SAMPLE, p)
    return p


def data(p):
    with open(p, "rb") as f:
        return f.read()


def outs(src):
    d = os.path.join(os.path.dirname(src), "compressed")
    return sorted(os.listdir(d)) if os.path.isdir(d) else []


def compress(path, **kw):
    """One more row of this file, compressed at once (like fwtest.compress, but never an existing row)."""
    app.JOBS[:] = [j for j in app.JOBS if j["status"] not in ("ready", "tested", "cancelled", "error")]
    kw.setdefault("skip", True)
    return t.compress(path, **kw)


def name(j):
    return os.path.basename(j["out_path"])


def refused(path, body):
    try:
        route(path, body)
    except app.UserError as e:
        return e.k
    return None


def wait(cond, limit=120):
    t0 = time.time()
    while not cond() and time.time() - t0 < limit:
        time.sleep(0.05)
    return cond()


# ---------------------------------------------------------------- 1. names, skipping, making anew ----
a = src_in("a")
j1 = compress(a)
check("1a the first result keeps its usual name", j1["status"] == "done" and outs(a) == ["clip.mp4"], outs(a))
d1 = data(j1["out_path"])
j2 = compress(a, quality="compact")
check("1b another quality: a second file, the first one is untouched", j2["status"] == "done"
      and outs(a) == ["clip.mp4", "clip_x265_compact_fast.mp4"] and data(j1["out_path"]) == d1, outs(a))
j3 = compress(a, preset="av1", speed="normal")
check("1c another mode: a third file named after the mode", name(j3) == "clip_av1_balanced.mp4"
      and app.probe(j3["out_path"])["vcodec"] == "av1" and data(j1["out_path"]) == d1, outs(a))
three = outs(a)
got = [compress(a), compress(a, quality="compact"), compress(a, preset="av1", speed="normal")]
check("1d the same settings: skipped, each finds its own result", [j["status"] for j in got] == ["skipped"] * 3
      and [name(j) for j in got] == [name(j) for j in (j1, j2, j3)] and outs(a) == three, [name(j) for j in got])
check("1e rows say what they were compressed with", (got[2]["opts"]["preset"], got[2]["opts"]["quality"]) == ("av1", "balanced")
      and j2["opts"] == {"preset": "x265", "quality": "compact", "speed": "fast", "audio": "auto"}, j2["opts"])
j = compress(a, speed="normal")
check("1f only the speed differs: a new file", j["status"] == "done" and name(j) == "clip_x265_balanced.mp4", name(j))
j = compress(a, audio="aac")
check("1g only the audio differs: a new file, the history remembers the audio", j["status"] == "done"
      and name(j) == "clip_x265_balanced_fast_aac.mp4" and entry(a)["audio"] == "aac", name(j))
before = {n: data(os.path.join(V, "a", "compressed", n)) for n in outs(a)}
orig_encode = app.encode


def enc_mark(job, s, src, dst, *x, **kw):  # the new result differs from the old one, otherwise a rewrite is not visible
    r = orig_encode(job, s, src, dst, *x, **kw)
    if str(dst).endswith(".part.mp4"):
        with open(dst, "ab") as f:
            f.write(b"\0\0\0\x08free")
    return r


app.encode = enc_mark
try:
    j = compress(a, quality="compact", skip=False)
finally:
    app.encode = orig_encode
after = {n: data(os.path.join(V, "a", "compressed", n)) for n in outs(a)}
check("1h skip off: only the variant with these settings is made anew", j["status"] == "done" and name(j) == name(j2)
      and [n for n in after if after[n] != before.get(n)] == [name(j2)] and set(after) == set(before), sorted(after))
check("1i skip off: the older row of the same file shows its new size", j2["out_size"] == j["out_size"] == len(after[name(j2)]))

# the first result is gone, another variant is there: the new one is named after its settings, nothing is mixed up
os.remove(j1["out_path"])
j = compress(a, quality="high")
check("1j the first result was deleted: names stay clear", name(j) == "clip_x265_high_fast.mp4" and "clip.mp4" not in outs(a), outs(a))

# next to the originals
b = src_in("b")
x1, x2 = compress(b, outdir=os.path.dirname(b)), compress(b, outdir=os.path.dirname(b), quality="high")
check("1k saving next to the original: both variants get a suffix, the original is untouched",
      (name(x1), name(x2)) == ("clip_compressed.mp4", "clip_compressed_x265_high_fast.mp4") and data(b) == data(SAMPLE),
      (name(x1), name(x2)))

# a tag is unique for every set of settings, and the Mac mode has no speeds
tags = {app.variant_tag({"preset": p, "quality": q, "speed": s, "audio": u}) for p in app.PRESETS
        for q in ("high", "balanced", "compact") for s in ("slow", "normal", "fast") for u in ("auto", "aac", "dolby")}
check("1l every set of settings has its own name", len(tags) == len(app.PRESETS) * 27, len(tags))
mac = [app.opts_of({"preset": "vt_hevc", "quality": "high", "speed": s}) for s in ("slow", "fast")]
check("1m the Mac mode ignores the speed: the same variant", mac[0] == mac[1], mac)

# ---------------------------------------------------------------- 2. files of other people ----
c = src_in("c")
compress(c)
f2 = os.path.join(V, "c", "compressed", "clip_x265_high_fast.mp4")
open(f2, "wb").write(FOREIGN)
j = compress(c, quality="high", skip=False)
check("2a a foreign file with the variant's name is not overwritten (skip off)", j["status"] == "done"
      and data(f2) == FOREIGN and name(j) == "clip_x265_high_fast (2).mp4", name(j))
j = compress(c, quality="high")
check("2b ... and is not taken for our result; ours is found under its name", j["status"] == "skipped"
      and name(j) == "clip_x265_high_fast (2).mp4" and data(f2) == FOREIGN, name(j))
d = src_in("d")
os.makedirs(os.path.join(V, "d", "compressed"))
f3 = os.path.join(V, "d", "compressed", "clip.mp4")
open(f3, "wb").write(FOREIGN)
j1, j2 = compress(d), compress(d, quality="high")
check("2c a foreign file has the name of the first result: as before (2), then the variant", data(f3) == FOREIGN
      and (name(j1), name(j2)) == ("clip (2).mp4", "clip_x265_high_fast.mp4"), (name(j1), name(j2)))

# another variant of ours comes back to the target name during compression (the person moved it away and back)
e = src_in("e")
j1 = compress(e)
moved = j1["out_path"] + ".away"
keep = data(j1["out_path"])
os.rename(j1["out_path"], moved)


def enc_back(job, s, src, dst, *x, **kw):
    r = orig_encode(job, s, src, dst, *x, **kw)
    if os.path.exists(moved):
        os.rename(moved, j1["out_path"])
    return r


app.encode = enc_back
try:
    j = compress(e, quality="high")
finally:
    app.encode = orig_encode
check("2d another variant that came back during compression is not overwritten", j["status"] == "done"
      and data(j1["out_path"]) == keep and name(j) != "clip.mp4", (name(j), outs(e)))

# two sources whose names meet: "clip" + variant and a file that is really called that
g, g2 = src_in("g"), src_in("g", "clip_x265_high_fast.mp4")
r1, r2, r3 = compress(g2), compress(g), compress(g, quality="high")
check("2e a variant's name taken by the result of another file: both are kept",
      len({name(r1), name(r2), name(r3)}) == 3 and all(x["status"] == "done" for x in (r1, r2, r3))
      and app._own_result(g2, r1["out_path"]) and app._own_result(g, r3["out_path"]), [name(x) for x in (r1, r2, r3)])

# ---------------------------------------------------------------- 3. old history ----
h1 = src_in("h")
j1 = compress(h1)
entry(h1).pop("audio")
app.HISTORY["ver"] += 1
check("3a an entry without audio means audio auto: skipped", compress(h1)["status"] == "skipped")
j = compress(h1, audio="aac")
check("3b ... and is not taken for another audio setting", j["status"] == "done" and len(outs(h1)) == 2, outs(h1))
h2 = src_in("h2")
j1 = compress(h2)
for k in ("preset", "quality", "speed", "audio"):
    entry(h2).pop(k)
app.HISTORY["ver"] += 1
keep = data(j1["out_path"])
j = compress(h2, skip=False)
check("3c an entry that does not say the settings: its file is kept, the new one goes next to it", j["status"] == "done"
      and name(j) == "clip_x265_balanced_fast.mp4" and data(j1["out_path"]) == keep, name(j))

# the disk search: "compressed copy exists" with any settings
app.SCAN["results"], app.SCAN["cancel"] = [], False
route("/api/settings", {"preset": "av1", "quality": "high", "speed": "slow", "outdir": "", "skip": True})
app._scan_one((h1, 1))
app._scan_one((src_in("h3"), 1))
check("3d search: a file compressed with other settings is marked, a new one is not",
      [r["has_out"] for r in app.SCAN["results"]] == [True, False], [r["has_out"] for r in app.SCAN["results"]])

# ---------------------------------------------------------------- 4. adding the same file again ----
app.JOBS[:] = []
k = src_in("k")
add = lambda p=k: route("/api/add", {"paths": [p]})  # noqa: E731
add()
A = app.JOBS[0]
for st, dup in (("ready", 1), ("probing", 1), ("tested", 1), ("cancelled", 1), ("error", 1),
                ("queued", 0), ("running", 0), ("done", 0), ("skipped", 0), ("kept", 0)):
    A["status"] = st
    r = add()
    check("4 added again, the row is %s: %s" % (st, "this row is shown" if dup else "a new row"),
          (r["dup"], r["added"]) == ((1, 0) if dup else (0, 1)) and (not dup or r["dup_ids"] == [A["id"]]), r)
    del app.JOBS[1:]
A["status"] = "running"
add()
r = add()
check("4 the new row still waits: a third time shows that one", r["dup_ids"] == [app.JOBS[1]["id"]] and len(app.JOBS) == 2, r)

# ---------------------------------------------------------------- 5. "Compress again" ----
app.JOBS[:] = []
SET = {"preset": "x265", "quality": "balanced", "speed": "fast", "audio": "auto", "skip": True, "outdir": ""}
route("/api/settings", SET)
m, other = src_in("m"), src_in("m2", "other.mp4")
route("/api/add", {"paths": [m, other]})
A, O = app.JOBS
for st in ("probing", "ready", "tested", "cancelled", "error", "kept"):
    A["status"] = st
    check("5a refused for a row that is %s" % st, refused("/api/start_again", {"id": A["id"]}) == "api.cant_start")
for bad in (None, 999999, str(A["id"]), [1]):
    check("5a wrong id %r is refused" % (bad,), refused("/api/start_again", {"id": bad}) == "api.cant_start")
A["status"] = "ready"
route("/api/start_one", {"id": A["id"]})
check("5b queued with the same settings: refused, nothing is added", refused("/api/start_again", {"id": A["id"]})
      == "api.same_settings" and len(app.JOBS) == 2)
route("/api/settings", {"quality": "high"})
r = route("/api/start_again", {"id": A["id"]})
B = app.JOBS[1]
check("5c other settings: a new row right under this file, queued with them", r["id"] == B["id"] and app.JOBS == [A, B, O]
      and B["status"] == "queued" and B["settings"]["quality"] == "high" and A["settings"]["quality"] == "balanced"
      and A["status"] == "queued" and B["info"] and O["status"] == "ready")
check("5d a double click adds nothing", refused("/api/start_again", {"id": A["id"]}) == "api.same_settings" and len(app.JOBS) == 3)
route("/api/settings", {"preset": "av1", "speed": "fast"})
route("/api/start_again", {"id": A["id"]})
C = app.JOBS[2]
add(m)  # a fourth row, waiting; "Compress all" with settings that are already in the queue leaves it waiting
W = app.JOBS[-1]
r = route("/api/start", {"mode": "full"})
check("5e Compress all: a file already queued with these settings keeps waiting", r == {"queued": 1, "same": 1}
      and W["status"] == "ready" and O["status"] == "queued", r)
check("5e ... and Compress on its row says why", refused("/api/start_one", {"id": W["id"]}) == "api.same_settings")
route("/api/remove", {"id": W["id"]})
threading.Thread(target=app.worker, daemon=True).start()
app.WAKE.set()
check("5f three variants in one queue: three files", wait(lambda: all(j["status"] == "done" for j in (A, B, C, O)))
      and outs(m) == ["clip.mp4", "clip_av1_high_fast.mp4", "clip_x265_high_fast.mp4"]
      and len({j["out_path"] for j in (A, B, C)}) == 3, ([j["status"] for j in app.JOBS], outs(m)))
check("5g a finished row with the same settings: refused, no useless row", refused("/api/start_again", {"id": A["id"]})
      == "api.same_settings" and len(app.JOBS) == 4)
os.remove(C["out_path"])
r = route("/api/start_again", {"id": C["id"]})
D = next(j for j in app.JOBS if j["id"] == r["id"])
check("5h ... but allowed if that result is no longer there", wait(lambda: D["status"] == "done") and D["out_path"] == C["out_path"])
check("5i the page gets the settings of each row", [j["opts"]["preset"] for j in app.snapshot()["jobs"]]
      == ["x265", "x265", "av1", "av1", "av1"], [j["opts"] for j in app.snapshot()["jobs"]])
_mk(os.path.join("m2", "other.mp4"), dur=3, size="426x240", bitrate="6M")  # another video at the path of a finished row
r = route("/api/start_again", {"id": O["id"]})
N = next(j for j in app.JOBS if j["id"] == r["id"])
check("5j the file was changed since: it is read again", N["info"]["width"] == 426 and N["size"] == os.path.getsize(other),
      N["info"]["width"])
check("5j ... and the old result is kept", wait(lambda: N["status"] == "done") and os.path.isfile(O["out_path"])
      and N["out_path"] != O["out_path"], N["out_path"])
os.remove(other)
check("5k the file is gone: refused", refused("/api/start_again", {"id": N["id"]}) == "api.open_missing")

# ---------------------------------------------------------------- 6. restart ----


def restart():
    """What a new start of the program does with the files on disk."""
    app.save_queue()
    app.JOBS[:] = []
    app.OUT_OWNERS.clear()
    app.HISTORY["items"] = []
    app.load_history()
    app.replace_recover()
    app.load_queue()


shown = [(j["path"], j["status"], j["out_path"], j["opts"]) for j in app.JOBS]
restart()
check("6a restart: rows, results and their settings are the same", [(j["path"], j["status"], j["out_path"], j["opts"])
      for j in app.JOBS] == shown, len(app.JOBS))
check("6b restart: the same settings are still skipped, new ones still go next to it",
      compress(m, quality="high")["status"] == "skipped" and name(compress(m, quality="compact")) == "clip_x265_compact_fast.mp4")
q = json.load(open(app.QUEUE_FILE, encoding="utf-8"))
for x in q:
    x.pop("opts")
    x.pop("src_replaced")
app.JOBS[:] = []
open(app.QUEUE_FILE, "w", encoding="utf-8").write(json.dumps(q))
app.load_queue()
check("6c the list of an older version: the settings are taken from the history",
      [j["opts"] for j in app.JOBS if j["path"] == m] == [s[3] for s in shown if s[0] == m], [j["opts"] for j in app.JOBS])

# ---------------------------------------------------------------- 7. "Replace originals" with several variants ----


def cands(src):
    return [c for c in app.replace_candidates() if os.path.normcase(c["src"]) == os.path.normcase(src)]


def key(src, j):
    return next(c["key"] for c in cands(src) if os.path.normcase(c["out"]) == os.path.normcase(j["out_path"]))


def replace(k):
    app.replace_run([k])
    t.wait_replace()
    return app.REPLACE["items"][k]


for ext in ("mp4", "mkv"):
    app.JOBS[:] = []
    p = src_in("rep_" + ext, "clip." + ext)
    original, st = data(p), os.stat(p)
    v1, v2, v3 = compress(p), compress(p, quality="high"), compress(p, quality="compact")
    route("/api/add", {"paths": [p]})  # and a row that still waits
    w = app.JOBS[-1]
    cs = cands(p)
    check("7a %s: every variant has a row and says what it is" % ext, [c["opts"]["quality"] for c in cs]
          == ["compact", "high", "balanced"] and not any(c["block"] for c in cs), [keys(c["block"]) for c in cs])
    k1, k2, k3 = (key(p, v) for v in (v1, v2, v3))
    check("7b %s: two variants at once are refused, nothing starts" % ext, refused("/api/replace", {"keys": [k1, k2]})
          == "rep.err.two_variants" and not app.REPLACE["running"] and data(p) == original)
    d1, d2, d3 = (data(v["out_path"]) for v in (v1, v2, v3))
    r = replace(k2)
    tgt = p[:-3] + "mp4"
    check("7c %s: the chosen variant took the original's place" % ext, r["state"] == "done" and data(tgt) == d2
          and data(v1["out_path"]) == d1 and data(v3["out_path"]) == d3, r)
    cs = {c["key"]: c for c in cands(p)}
    check("7d %s: the others are marked and not offered" % ext, len(cs) == 3 and keys(cs[k2]["block"]) == ["rep.b.replaced"]
          and [keys(cs[x]["block"]) for x in (k1, k3)] == [["rep.b.replaced_other"]] * 2, [keys(c["block"]) for c in cs.values()])
    r = replace(k1)
    check("7e %s: replacing with a second variant fails, all files stay" % ext, r["state"] == "error"
          and r["err"]["k"] == "rep.b.replaced_other" and data(tgt) == d2 and data(v1["out_path"]) == d1, r["err"])
    check("7f %s: rows: this one is replaced, the others keep their own results" % ext, v2.get("replaced")
          and v2["out_path"] == tgt and all(v.get("src_replaced") and not v.get("replaced") for v in (v1, v3))
          and os.path.isfile(v1["out_path"]) and w.get("replaced") and w["status"] == "done", (v1["out_path"], w["status"]))
    check("7g %s: neither can be compressed again from its row" % ext,
          [refused("/api/start_again", {"id": v["id"]}) for v in (v1, v2)] == ["api.cant_start"] * 2)
    sizes = [j["size"] for j in app.JOBS]
    restart()
    check("7h %s: the marks survive a restart" % ext, [(bool(j["replaced"]), bool(j["src_replaced"])) for j in app.JOBS]
          == [(False, True), (True, False), (False, True), (True, False)] and [j["size"] for j in app.JOBS] == sizes,
          [(j["replaced"], j["src_replaced"]) for j in app.JOBS])
    # the person puts the original back: it can be replaced with another variant
    os.remove(tgt)
    open(p, "wb").write(original)
    os.utime(p, (st.st_atime, st.st_mtime))
    cs = {c["key"]: c for c in cands(p)}
    check("7i %s: the original is back: other variants are offered again" % ext, cs[k1]["block"] == [], keys(cs[k1]["block"]))
    r = replace(k1)
    check("7j %s: ... and work" % ext, r["state"] == "done" and data(tgt) == d1, r)

# a variant deleted by the person is not in the way; an older video at the same path is not offered
app.JOBS[:] = []
p = src_in("rep2")
v1, v2 = compress(p), compress(p, quality="high")
os.remove(v2["out_path"])
cs = cands(p)
check("7k the newest variant was deleted: the other one is offered", [c["out"] for c in cs] == [v1["out_path"]]
      and not cs[0]["block"], [c["out"] for c in cs])
os.remove(v1["out_path"])
check("7l no results are left: one row says so", [keys(c["block"]) for c in cands(p)] == [["rep.b.out_missing"]])
p = src_in("rep3")
v1 = compress(p)
_mk(os.path.join("rep3", "clip.mp4"), dur=3, size="426x240", bitrate="6M")
v2 = compress(p, quality="high")
check("7m another video at the same path: only its own result is offered", [c["out"] for c in cands(p)] == [v2["out_path"]]
      and v1["out_path"] != v2["out_path"], [c["out"] for c in cands(p)])

# an interrupted replace with several variants: the right one is finished or rolled back
for stage in ("rolled back", "finished"):
    app.JOBS[:] = []
    p = src_in("rec_" + stage[:3], "clip.mkv")
    v1, v2 = compress(p), compress(p, quality="high")
    d1, d2, k1 = data(v1["out_path"]), data(v2["out_path"]), key(p, v1)
    tmp = str(app._tmp_for(p))
    app._set_hist(k1, replace_tmp=tmp, replace_copy=False)
    os.rename(v1["out_path"], tmp)
    if stage == "finished":  # the original had already gone to the Recycle Bin
        os.rename(p, p + ".was")
    restart()
    r1, r2 = app.JOBS
    if stage == "finished":
        good = data(p[:-3] + "mp4") == d1 and r1["replaced"] and r2["src_replaced"] and not r2["replaced"] \
            and r1["out_path"] == p[:-3] + "mp4" and sorted(keys(c["block"])[0] for c in cands(p)) \
            == ["rep.b.replaced", "rep.b.replaced_other"]
    else:
        good = data(v1["out_path"]) == d1 and os.path.isfile(p) and not r1["replaced"] and not r2["src_replaced"] \
            and [c["block"] for c in cands(p)] == [[], []]
    check("7n interrupted replace is %s with the right variant, the other one is untouched" % stage,
          good and data(v2["out_path"]) == d2 and not os.path.exists(tmp), [keys(c["block"]) for c in cands(p)])

# ---------------------------------------------------------------- 8. imported history proves nothing ----
p = src_in("imp")
v1, v2 = compress(p), compress(p, quality="high")
exp = os.path.join(V, "export.json")
json.dump([h for h in app.HISTORY["items"] if h["src"] == p], open(exp, "w", encoding="utf-8"))
app.HISTORY["items"][:] = [h for h in app.HISTORY["items"] if h["src"] != p]
app.HISTORY["ver"] += 1
r = route("/api/hist_import", {"path": exp})
imp = [h for h in app.HISTORY["items"] if h["src"] == p]
check("8a export and import keep the settings, audio too", r["added"] == 2 and [app.opts_of(h) for h in imp]
      == [v1["opts"], v2["opts"]] and all(h["audio"] == "auto" for h in imp), imp[:1])
d1, d2 = data(v1["out_path"]), data(v2["out_path"])
j = compress(p, quality="high", skip=False)
check("8b imported entries do not make files ours: both stay", j["status"] == "done" and data(v1["out_path"]) == d1
      and data(v2["out_path"]) == d2 and name(j) == "clip (2).mp4", name(j))
t.finish()
