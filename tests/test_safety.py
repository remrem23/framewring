"""Data safety of results (1.0): a result is "ours" only by history with matching fingerprints (C1), finalize never
overwrites a file that appeared meanwhile (S3), recovery checks the temp file (S1), a source without a duration in its
header (S2), history write order (S4), the original changed during compression (S6), Test VMAF bound to the file it
was made on (S7), a truncated source, small fixes. CPU mode (x265). Synthetic videos only."""
import json
import os
import shutil
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fwtest import T  # noqa: E402

t = T("safety", need_bin=True)
app = t.start()
check, mk, ff, entry, keys, run_replace = t.check, t.mk, t.ff, t.entry, t.keys, t.run_replace
V = t.V
compress = t.compress
CDIR = os.path.join(V, "compressed")
os.makedirs(CDIR, exist_ok=True)
FOREIGN = b"FOREIGN VIDEO, NOT OURS " * 2000


def norm(p):
    return os.path.normcase(os.path.abspath(p))


def data(p):
    with open(p, "rb") as f:
        return f.read()


def note_keys(j):
    n = j["note"] if isinstance(j["note"], list) else [j["note"]]
    return [x["k"] for x in n if isinstance(x, dict)]


def in_history(src):
    return any(norm(h["src"]) == norm(src) for h in app.HISTORY["items"])


# ---------------------------------------------------------------- C1: whose result is it ----
# C1a. a foreign file with the same name in "compressed" (a reused camera folder) is not "already done"
a = mk("c1a.mp4")
fa = os.path.join(CDIR, "c1a.mp4")
open(fa, "wb").write(FOREIGN)
j = compress(a, skip=True)
check("C1a foreign same-name file is not taken as our result (skip on)", j["status"] == "done"
      and norm(j["out_path"]) != norm(fa) and os.path.isfile(j["out_path"]) and data(fa) == FOREIGN,
      (j["status"], j["out_path"]))

# C1b. ... and is not overwritten when "skip" is off
b = mk("c1b.mp4")
fb = os.path.join(CDIR, "c1b.mp4")
open(fb, "wb").write(FOREIGN)
j = compress(b, skip=False)
check("C1b foreign same-name file is not overwritten (skip off)", j["status"] == "done" and data(fb) == FOREIGN
      and norm(j["out_path"]) != norm(fb), (j["status"], j["out_path"]))

# C1c. the same source path with a different video (memory card reused): the old result is not "done" for it
c = mk("c1c.mp4", dur=3)
j1 = compress(c, skip=True)
out1, data1 = j1["out_path"], data(j1["out_path"])
os.remove(c)
mk("c1c.mp4", dur=5, size="640x360")
j2 = compress(c, skip=True)
check("C1c new video at the same path is compressed again, the old result is kept", j1["status"] == "done"
      and j2["status"] == "done" and norm(j2["out_path"]) != norm(out1) and data(out1) == data1,
      (j2["status"], j2["out_path"]))

# C1d. our own result (history, both fingerprints match) is still recognised: skip / overwrite in place
d = mk("c1d.mp4")
j1 = compress(d)
j2 = compress(d, skip=True)
check("C1d own result is skipped as done", j2["status"] == "skipped" and norm(j2["out_path"]) == norm(j1["out_path"]),
      (j2["status"], j2["out_path"]))
j3 = compress(d, skip=False)
check("C1e own result is re-compressed in place (no (2) copies)", j3["status"] == "done"
      and norm(j3["out_path"]) == norm(j1["out_path"]), j3["out_path"])

# C1f. our result changed after compression -> it is no longer confirmed as ours: kept, new name
with open(j3["out_path"], "ab") as f:
    f.write(b"\0" * 10)
changed = data(j3["out_path"])
j4 = compress(d, skip=True)
check("C1f changed result is not ours any more: kept, new name", j4["status"] == "done"
      and norm(j4["out_path"]) != norm(j3["out_path"]) and data(j3["out_path"]) == changed, (j4["status"], j4["out_path"]))

# ---------------------------------------------------------------- S3: a file appears during compression ----
orig_encode = app.encode


def enc_then(action):
    def enc(job, s, src, dst, *a, **kw):
        r = orig_encode(job, s, src, dst, *a, **kw)
        if str(dst).endswith(".part.mp4"):
            action(str(src), str(dst))
        return r
    return enc


s3 = mk("s3.mp4")
t3 = os.path.join(CDIR, "s3.mp4")
app.encode = enc_then(lambda src, dst: open(dst[:-len(".part.mp4")] + ".mp4", "wb").write(FOREIGN))
try:
    j = compress(s3)
finally:
    app.encode = orig_encode
check("S3 a file that appeared at the target during compression is not overwritten", j["status"] == "done"
      and data(t3) == FOREIGN and norm(j["out_path"]) != norm(t3) and os.path.isfile(j["out_path"]),
      (j["status"], j["out_path"]))

# ---------------------------------------------------------------- S6: the original changed during compression ----
s6 = mk("s6.mp4")


def grow(src, dst):
    with open(src, "ab") as f:
        f.write(b"\0" * 100)


app.encode = enc_then(grow)
try:
    j = compress(s6)
finally:
    app.encode = orig_encode
err = j["error"]["k"] if isinstance(j.get("error"), dict) else j.get("error")
check("S6 original changed during compression -> error, no result, no history", j["status"] == "error"
      and err == "err.src_changed" and not in_history(s6) and not os.path.exists(os.path.join(CDIR, "s6.mp4"))
      and not os.path.exists(os.path.join(CDIR, "s6.part.mp4")), (j["status"], err))

# ---------------------------------------------------------------- truncated / damaged source ----
tr = os.path.join(V, "trunc.mkv")
ff("-f", "lavfi", "-i", "testsrc2=size=854x480:rate=30:duration=8", "-c:v", "libx264", "-preset", "ultrafast",
   "-b:v", "12M", tr)
with open(tr, "r+b") as f:
    f.truncate(os.path.getsize(tr) // 2)
j = compress(tr)
check("T1 truncated source: result is shorter -> a note", j["status"] == "done" and "note.result_shorter" in note_keys(j),
      (j["status"], note_keys(j)))

# ---------------------------------------------------------------- S2: no duration in the header, no audio ----


def nodur(name, dur):
    p = os.path.join(V, name)
    with open(p, "wb") as f:  # matroska written to a pipe has no duration in its header
        subprocess.run(["ffmpeg", "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                        "testsrc2=size=854x480:rate=30:duration=%d" % dur, "-c:v", "libx264", "-preset", "ultrafast",
                        "-b:v", "12M", "-f", "matroska", "-"], stdout=f, check=True)
    return p


nd = nodur("nodur.mkv", 6)
print("   (nodur.mkv duration from probe: %s)" % app.probe(nd)["duration"])
j = compress(nd)
out = j["out_path"]
bad = out + ".bad.mp4"
ff("-i", out, "-t", "2", "-c", "copy", bad)
os.replace(bad, out)
e = entry(nd)
e["out_sig"], e["out_hash"] = app.src_sig(out), app.file_sha256(out)
r = run_replace(nd)
check("S2a no duration + no audio: a truncated result does not pass verification", r["state"] == "error"
      and r["err"]["k"] in ("verify.short", "verify.duration", "verify.no_duration") and os.path.exists(nd), r)
nd2 = nodur("nodur2.mkv", 4)
compress(nd2)
r = run_replace(nd2)
check("S2b no duration + no audio: a whole result is replaced", r["state"] == "done", r)

# ---------------------------------------------------------------- S1: recovery checks the temp file ----
g = mk("s1.mp4")
compress(g)
hg = entry(g)
out_g = hg["out"]
good = data(out_g)
tmp = app._tmp_for(g)
open(str(tmp), "wb").write(good[:len(good) // 2])  # a copy to another drive interrupted half-way
hg["replace_tmp"], hg["replace_copy"] = str(tmp), True
os.rename(g, g + ".gone")  # the original is not there any more
app.replace_recover()
check("S1a interrupted copy is not put in place of the original, the compressed file is kept",
      os.path.isfile(out_g) and data(out_g) == good and not (os.path.exists(g) and data(g) != good)
      and not entry(g).get("replaced") and not entry(g).get("replace_tmp"),
      (os.path.exists(out_g), os.path.exists(g), entry(g).get("replaced")))
check("S1b the broken temp copy is removed", not tmp.exists())
# a complete copy: recovery finishes the replace and only then removes the compressed file
if os.path.isfile(out_g) and not os.path.exists(g):
    shutil.copyfile(out_g, str(tmp))
    entry(g)["replace_tmp"], entry(g)["replace_copy"] = str(tmp), True
    app.replace_recover()
    check("S1c complete copy: recovery finishes (new file in place, then compressed file removed)",
          os.path.isfile(g) and data(g) == good and not os.path.exists(out_g) and entry(g).get("replaced"),
          (os.path.exists(g), os.path.exists(out_g), entry(g).get("replaced")))
else:
    check("S1c complete copy: recovery finishes", False, "skipped: S1a already lost the compressed file")
os.remove(g + ".gone")

# ---------------------------------------------------------------- S4: history write order ----
x = mk("s4.mp4")
compress(x)
k = app._hkey(entry(x))
orig_wj = app.write_json


def slow_wj(path, text, *a, **kw):
    if threading.current_thread().name == "slow-writer":
        time.sleep(1.0)
    return orig_wj(path, text, *a, **kw)


app.write_json = slow_wj
try:
    tb = threading.Thread(target=lambda: app.add_history({"t": 123456, "src": os.path.join(V, "s4other.mp4"),
                                                          "out": os.path.join(CDIR, "s4other.mp4"), "name": "s4other"}),
                          name="slow-writer")
    tb.start()
    time.sleep(0.3)
    app._set_hist(k, replace_tmp="MARK")
    tb.join()
finally:
    app.write_json = orig_wj
disk = json.load(open(app.HISTORY_FILE, encoding="utf-8"))
dx = next((h for h in disk if norm(h["src"]) == norm(x)), {})
check("S4 a slower history write does not overwrite a newer one", dx.get("replace_tmp") == "MARK"
      and any(h.get("name") == "s4other" for h in disk), (dx.get("replace_tmp"), len(disk)))
app._set_hist(k, replace_tmp=None)

# ---------------------------------------------------------------- S7: Test VMAF belongs to its file ----
v7 = mk("s7.mp4")
app.add_path(v7)
j7 = app.JOBS[-1]
threading.Thread(target=app.worker, daemon=True).start()
with app.LOCK:
    j7["settings"], j7["mode"], j7["status"] = t.settings(testlen=10), "test", "queued"
app.WAKE.set()
t0 = time.time()
while j7["status"] in ("queued", "running") and time.time() - t0 < 300:
    time.sleep(0.3)
check("S7a a Test result records the fingerprint of the tested file", j7["status"] == "tested" and j7["test"]
      and j7["test"].get("src_sig") == app.src_sig(v7), (j7["status"], (j7["test"] or {}).get("src_sig")))
print("   (Test VMAF: %s)" % (j7["test"] or {}).get("vmaf"))
os.remove(v7)
mk("s7.mp4", dur=5, size="640x360")  # another video under the same name between the Test and the compression
j7["status"] = "running"
app.do_full(j7, t.settings())
check("S7b VMAF of a Test made on another file is not used", j7["status"] == "done" and entry(v7).get("vmaf") is None,
      (j7["status"], entry(v7).get("vmaf")))
for tag, sig, want in (("c", [1, 2], None), ("d", "same", 97.0)):
    p = mk("s7%s.mp4" % tag)
    app.add_path(p)
    jj = app.JOBS[-1]
    jj["test"] = {"vmaf": 97.0, "preset": "x265", "quality": "balanced", "src_sig": app.src_sig(p) if sig == "same" else sig}
    jj["status"] = "running"
    app.do_full(jj, t.settings())
    check("S7%s Test VMAF is used only with the same fingerprint (%s)" % (tag, "same" if want else "other"),
          entry(p).get("vmaf") == want, entry(p).get("vmaf"))

# ---------------------------------------------------------------- small fixes ----
M1 = os.path.join(V, "m1")
os.makedirs(M1)
shutil.copy2(mk("m1src.mp4", dur=2), os.path.join(M1, "a.mp4"))
shutil.copy2(os.path.join(M1, "a.mp4"), os.path.join(M1, "a.framewring-new.mp4"))
before = len(app.JOBS)
app.add_path(M1)
added = [jb["name"] for jb in app.JOBS[before:]]
check("M1 a replace temp file (*.framewring-new.mp4) is not added as a source", added == ["a.mp4"], added)

M2 = os.path.join(V, "m2")
os.makedirs(M2)
m2 = os.path.join(M2, "m2.mp4")
shutil.copy2(mk("m2src.mp4", dur=3), m2)
my_out = os.path.join(V, "mine", "compressed")  # chosen in "Save to", happens to be called "compressed"
compress(m2, outdir=my_out)
r = run_replace(m2)
check("M2 an output folder chosen by the user is kept even if it is called 'compressed'", r["state"] == "done"
      and os.path.isdir(my_out), r)

# ---------------------------------------------------------------- R2: history entries of 0.9.2 and older ----
# They have no fingerprints: a result is ours if the paths and both sizes (size, out_size) match.
for tag, tamper in (("a", False), ("b", True)):
    p = mk("r2%s.mp4" % tag)
    j1 = compress(p)
    h = entry(p)
    for k in ("src_sig", "out_sig", "out_hash"):
        h.pop(k, None)
    app.HISTORY["ver"] += 1
    if tamper:
        with open(j1["out_path"], "ab") as f:
            f.write(b"\0" * 10)
    j2 = compress(p, skip=True)
    if not tamper:
        check("R2a old entry without fingerprints, sizes match -> our result (skipped)", j2["status"] == "skipped"
              and norm(j2["out_path"]) == norm(j1["out_path"]), (j2["status"], j2["out_path"]))
    else:
        check("R2b old entry without fingerprints, result size differs -> not ours", j2["status"] == "done"
              and norm(j2["out_path"]) != norm(j1["out_path"]), (j2["status"], j2["out_path"]))

# ---------------------------------------------------------------- R3: FAT32 + daylight saving time ----
# Windows shows FAT times shifted by exactly one hour after a DST change: both fingerprints move together.
for tag, ds, do, want in (("a", 3600, 3600, True), ("b", -3600, -3600, True), ("c", 3600, 0, False),
                          ("d", 3600, 7200, False)):
    p = mk("r3%s.mp4" % tag)
    j1 = compress(p)
    for f, dt in ((p, ds), (j1["out_path"], do)):
        st = os.stat(f)
        os.utime(f, (st.st_atime, st.st_mtime + dt))
    j2 = compress(p, skip=True)
    ours = j2["status"] == "skipped" and norm(j2["out_path"]) == norm(j1["out_path"])
    check("R3%s times shifted by source %+d s, result %+d s -> %s" % (tag, ds, do, "ours" if want else "not ours"),
          ours == want, (j2["status"], j2["out_path"]))

# ---------------------------------------------------------------- R1: rename without overwrite on POSIX ----
# vfat/exFAT/SMB/FUSE refuse hard links: _move_new must fall back to a plain rename when the target is free.
import errno  # noqa: E402

R1 = os.path.join(V, "r1")
os.makedirs(R1)
ra, rb = os.path.join(R1, "a.part.mp4"), os.path.join(R1, "a.mp4")
orig_link, orig_win = os.link, app.IS_WIN


def no_link(*a, **kw):
    raise OSError(errno.EPERM, "Operation not permitted")


app.IS_WIN = False
try:
    os.link = no_link
    open(ra, "wb").write(b"NEW")
    app._move_new(ra, rb)
    check("R1a no hard links, target free -> renamed", not os.path.exists(ra) and data(rb) == b"NEW")
    open(ra, "wb").write(b"NEW2")
    try:
        app._move_new(ra, rb)
        res = "moved"
    except FileExistsError:
        res = "FileExistsError"
    check("R1b no hard links, target exists -> FileExistsError, nothing overwritten", res == "FileExistsError"
          and data(rb) == b"NEW" and data(ra) == b"NEW2", res)
    os.link = lambda *a, **kw: (_ for _ in ()).throw(OSError(errno.EIO, "I/O error"))
    try:
        app._move_new(ra, os.path.join(R1, "c.mp4"))
        res = "moved"
    except OSError as e:
        res = e.errno
    check("R1c another error is not hidden", res == errno.EIO and data(ra) == b"NEW2", res)
    os.link = orig_link
    app._move_new(ra, os.path.join(R1, "d.mp4"))
    check("R1d with hard links: moved", not os.path.exists(ra) and data(os.path.join(R1, "d.mp4")) == b"NEW2")
finally:
    os.link, app.IS_WIN = orig_link, orig_win
t.finish()
