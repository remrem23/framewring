"""Unusual sources: files without a duration in the header (browser WebM, joined TS), RGB sources (qtrle, PNG),
old audio codecs that cannot be copied into the Test clip (adpcm_ima_qt in MOV), audio with more than 8 channels.
Also guards what already worked: HDR10 / HLG tags and HDR10 metadata, full-range (yuvj) video keep their colour.
CPU mode (x265), generated clips only. The replace scenario sends its own test file to the Recycle Bin."""
import json
import os
import subprocess
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fwtest import T  # noqa: E402

t = T("media", need_bin=True)
app = t.start()
check, ff, V = t.check, t.ff, t.V


def path(name):
    return os.path.join(V, name)


def ffprobe(p, entries, sel=None):
    a = [app.FFPROBE, "-v", "error"] + (["-select_streams", sel] if sel else []) + \
        ["-show_entries", entries, "-of", "json", p]
    return json.loads(subprocess.run(a, stdout=subprocess.PIPE, universal_newlines=True).stdout)


def real_duration(p):
    d = ffprobe(p, "format=duration").get("format", {}).get("duration")
    return float(d) if d not in (None, "N/A") else 0.0


def pixel(p):
    """RGB of the centre pixel of the first frame, decoded the way a player does: by the colour tags of the file,
    and if there are none, BT.709 for HD (BT.601 below 720 lines) and limited range."""
    s = ffprobe(p, "stream=width,height,pix_fmt,color_space,color_range", "v:0")["streams"][0]
    rgb = s.get("pix_fmt", "").startswith(("rgb", "bgr", "gbr", "argb", "abgr", "pal8"))
    sc = "format=rgb24"
    if not rgb:
        cs = s.get("color_space") or ""
        cs = cs if cs in ("bt709", "bt470bg", "smpte170m", "bt2020nc") else ("bt709" if s["height"] >= 720 else "bt601")
        cs = {"bt470bg": "bt601", "smpte170m": "bt601", "bt2020nc": "bt2020"}.get(cs, cs)
        rng = "full" if s.get("color_range") == "pc" or s.get("pix_fmt", "").startswith("yuvj") else "tv"
        sc = "scale=in_color_matrix=%s:in_range=%s,format=rgb24" % (cs, rng)
    r = subprocess.run([app.FFMPEG, "-v", "error", "-i", p, "-vf",
                        "crop=4:4:(iw-4)/2:(ih-4)/2," + sc, "-frames:v", "1", "-f", "rawvideo", "-"],
                       stdout=subprocess.PIPE)
    b = r.stdout
    return (b[0], b[1], b[2]) if len(b) >= 3 else None


def close(a, b, tol=8):
    return a is not None and b is not None and all(abs(x - y) <= tol for x, y in zip(a, b))


def add(p, limit=120):
    """add_path, then wait: a file whose duration is measured stays "probing" until the pass is done."""
    app.add_path(p)
    j = app.JOBS[-1]
    t0 = time.time()
    while j["status"] == "probing" and time.time() - t0 < limit:
        time.sleep(0.1)
    return j


def compress(p, **kw):
    j = add(p)
    j["status"] = "running"
    app.do_full(j, t.settings(**kw))
    return j


def note_keys(j):
    n = j.get("note")
    n = n if isinstance(n, list) else [n]
    return [x.get("k") for x in n if isinstance(x, dict)]


def run_test(p, **kw):
    """The 'Test' button through the program's own code (add_path + do_test)."""
    j = add(p)
    j["status"] = "running"
    app.do_test(j, t.settings(testlen=2, **kw))
    return j


# ---- 1. no duration in the header ------------------------------------------------------------------------
# A browser recording (MediaRecorder) is written as a stream: WebM without a duration and without cues.
webm = path("browser_rec.webm")
with open(webm, "wb") as fh:
    subprocess.run([app.FFMPEG, "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc2=size=1280x720:rate=30:duration=10", "-f", "lavfi", "-i", "sine=duration=10",
                    "-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-b:v", "6M", "-g", "30", "-c:a", "libopus",
                    "-f", "webm", "-"], stdout=fh, check=True)
check("1a generated WebM really has no duration in the header", real_duration(webm) == 0)
info = app.probe_cached(webm, measure=True)
check("1b duration of a WebM without header duration is measured", abs(info["duration"] - 10) < 0.5,
      info["duration"])
check("1c measured duration is cached", app.PROBE_CACHE[app._norm(webm)][1]["duration"] == info["duration"])
j = run_test(webm)
x = j.get("test") or {}
check("1d Test works on it", j["status"] == "tested", (j["status"], j.get("error")))
check("1e forecast scales the clip to the whole file (10 s / clip)",
      x.get("est_size") and x["est_size"] > x["test_size"] * 1.5
      and abs(x["est_size"] / float(x["test_size"]) - 10 / x["clip_dur"]) < 0.3,
      (x.get("est_size"), x.get("test_size"), x.get("clip_dur")))

# Joined TS (copy /b a.ts + b.ts): timestamps restart, the header says 5 s for a 15 s file
seg = path("seg.ts")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=5", "-f", "lavfi", "-i", "sine=duration=5",
   "-c:v", "libx264", "-preset", "ultrafast", "-b:v", "8M", "-c:a", "aac", seg)
joined = path("joined.ts")
with open(joined, "wb") as out:
    for _ in range(3):
        with open(seg, "rb") as f:
            out.write(f.read())
check("1f0 an ordinary TS is not read whole when added, a joined one is",
      app.probe(seg)["dur_check"] is False and app.probe(joined)["dur_check"] is True)
# continuous VBR TS: 20 s of noise and then a 60 s still scene take very different bytes per second
vbr = path("vbr_still.ts")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=20", "-f", "lavfi", "-i",
   "color=gray:size=640x360:rate=30:duration=60", "-filter_complex",
   "[0:v]noise=alls=40:allf=t+u,format=yuv420p[a];[1:v]format=yuv420p[b];[a][b]concat=n=2:v=1[v]",
   "-map", "[v]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18", vbr)
check("1f1 continuous VBR TS with a long still scene: no measuring pass", app.probe(vbr)["dur_check"] is False)
mp4, mkv = t.mk("plain.mp4", dur=2), t.mk("plain.mkv", dur=2)
check("1f2 ordinary mp4 / mkv: no measuring pass",
      app.probe(mp4)["dur_check"] is False and app.probe(mkv)["dur_check"] is False)

# the measuring pass runs in the background: /api/add (add_path) does not wait for it
real_measure = app.measure_duration
app.measure_duration = lambda pth, timeout=900: (time.sleep(3), real_measure(pth, timeout))[1]
app.PROBE_CACHE.pop(app._norm(joined), None)
t0 = time.time()
app.add_path(joined)
took, j = time.time() - t0, app.JOBS[-1]
check("1f3 add_path returns before the measuring pass ends", took < 2 and j["status"] == "probing", (took, j["status"]))
while j["status"] == "probing" and time.time() - t0 < 60:
    time.sleep(0.1)
check("1f4 ...and the job becomes ready with the measured duration",
      j["status"] == "ready" and abs(j["info"]["duration"] - 15) < 0.7, (j["status"], j["info"] and j["info"]["duration"]))
# a failed measurement is not remembered as done
app.measure_duration = lambda pth, timeout=900: 0.0
app.PROBE_CACHE.pop(app._norm(joined), None)
i0 = app.probe_cached(joined, measure=True)
app.measure_duration = real_measure
i1 = app.probe_cached(joined, measure=True)
check("1f5 failed measurement is retried next time", i0["dur_check"] is True and abs(i1["duration"] - 15) < 0.7,
      (i0.get("dur_check"), i1["duration"]))
info = app.probe_cached(joined, measure=True)
check("1f joined TS: real duration is measured (15 s, header says ~5)", abs(info["duration"] - 15) < 0.7,
      (info["duration"], real_duration(joined)))
j = compress(joined)
check("1g joined TS is compressed whole", j["status"] == "done" and abs(real_duration(j["out_path"]) - 15) < 1,
      (j["status"], j.get("error"), j.get("out_path") and real_duration(j["out_path"])))
# Replace: the source duration for the check is the measured one even if the cache lost it (header: 5 s)
app.PROBE_CACHE.clear()
r = t.run_replace(joined)
check("1g2 joined TS: replace check uses the measured duration", r["state"] == "done", r)

# Measurement impossible (simulated): no forecast as if it were exact, progress still moves
nod = path("unknown_dur.webm")
with open(nod, "wb") as fh:
    subprocess.run([app.FFMPEG, "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                    "testsrc2=size=1280x720:rate=30:duration=12", "-c:v", "libvpx-vp9", "-deadline", "realtime",
                    "-cpu-used", "8", "-b:v", "8M", "-f", "webm", "-"], stdout=fh, check=True)
j = add(nod)
j["info"] = dict(j["info"], duration=0)  # as if the measuring pass had failed
j["status"] = "running"
app.do_test(j, t.settings(testlen=2))
x = j.get("test") or {}
check("1h unknown duration: Test works", j["status"] == "tested", (j["status"], j.get("error")))
check("1i unknown duration: no size/time forecast is given", x.get("est_size") is None and x.get("est_time") is None
      and x.get("est_unknown") is True, (x.get("est_size"), x.get("est_time")))
fields = dict(app.share_fields(x, j["info"], j["size"]) or [])
check("1j 'Share result' says the forecast is unknown", "unknown" in fields.get("result", ""), fields.get("result"))
j = add(nod)
j["info"] = dict(j["info"], duration=0)
j["status"] = "running"
seen = []
th = threading.Thread(target=app.do_full, args=(j, t.settings(speed="slow")))
th.start()
while th.is_alive():
    if j["status"] == "running" and j.get("phase") and 0 < j["pct"] < 100:
        seen.append(j["pct"])
    time.sleep(0.1)
check("1k unknown duration: progress moves (by bytes read)", j["status"] == "done" and len(set(seen)) > 1,
      (j["status"], j.get("error"), sorted(set(round(v) for v in seen))))

# ---- 2. RGB sources: BT.709 conversion and colour tags ---------------------------------------------------
COL = (0xC0, 0x20, 0x40)
for name, codec, pixfmt, preset in (("qtrle.mov", "qtrle", "rgb24", "x265"), ("png.mov", "png", "rgb24", "x265"),
                                    ("utvideo_rgb.avi", "utvideo", "gbrp", "x265"),
                                    ("ffv1_rgb.mkv", "ffv1", "bgr0", "av1")):
    src = path(name)
    ff("-f", "lavfi", "-i", "color=0xC02040:size=1280x720:rate=30:duration=2", "-c:v", codec, "-pix_fmt", pixfmt, src)
    check("2a %s source pixel is the colour" % codec, close(pixel(src), COL, 3), pixel(src))
    j = compress(src, preset=preset)
    out = j.get("out_path") or ""
    tags = ffprobe(out, "stream=color_space,color_primaries,color_transfer,color_range", "v:0")["streams"][0] \
        if j["status"] == "done" else {}
    check("2b %s: compressed" % codec, j["status"] == "done", (j["status"], j["path"], str(j.get("error"))[-250:]))
    check("2c %s: result is tagged BT.709 limited" % codec,
          (tags.get("color_space"), tags.get("color_primaries"), tags.get("color_transfer"), tags.get("color_range"))
          == ("bt709", "bt709", "bt709", "tv"), tags)
    check("2d %s: colour stays ~(192,32,64)" % codec, close(pixel(out), pixel(src), 6), (pixel(src), pixel(out)))

# The Test of an RGB source runs too (VMAF reference gets the same conversion)
j = run_test(path("qtrle.mov"))
vm = (j.get("test") or {}).get("vmaf")
check("2e Test of an RGB source (VMAF, if measured, is high)", j["status"] == "tested" and (vm is None or vm > 90),
      (j["status"], j.get("error"), vm))

# What already worked must stay as it was: HDR10 / HLG tags, full range
for name, trc in (("hdr10.mkv", "smpte2084"), ("hlg.mkv", "arib-std-b67")):
    src = path(name)
    ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=2",
       "-vf", "setparams=color_primaries=bt2020:color_trc=%s:colorspace=bt2020nc,format=yuv420p10le" % trc,
       "-c:v", "libx265", "-preset", "ultrafast", "-x265-params", "log-level=error", "-b:v", "8M", src)
    j = compress(src)
    tags = ffprobe(j.get("out_path") or "", "stream=color_space,color_primaries,color_transfer", "v:0")["streams"]
    tags = tags[0] if tags else {}
    check("2f %s: tags kept (bt2020 / %s)" % (name, trc), j["status"] == "done" and
          (tags.get("color_space"), tags.get("color_primaries"), tags.get("color_transfer")) == ("bt2020nc", "bt2020", trc),
          (j["status"], tags))
src = path("fullrange.mov")
ff("-f", "lavfi", "-i", "color=0xC02040:size=1280x720:rate=30:duration=2", "-c:v", "mjpeg", "-pix_fmt", "yuvj420p",
   "-q:v", "2", src)
j = compress(src)
# HDR10 static metadata (mastering display, MaxCLL) stays
src = path("hdr10_meta.mkv")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=2",
   "-vf", "setparams=color_primaries=bt2020:color_trc=smpte2084:colorspace=bt2020nc,format=yuv420p10le",
   "-c:v", "libx265", "-preset", "ultrafast", "-b:v", "8M", "-x265-params",
   "log-level=error:hdr10=1:master-display=G(13250,34500)B(7500,3000)R(34000,16000)WP(15635,16450)L(10000000,1):"
   "max-cll=1000,400", src)


def side_data(p):
    a = [app.FFPROBE, "-v", "error", "-select_streams", "v:0", "-read_intervals", "%+#1", "-show_frames",
         "-show_entries", "frame=side_data_list", "-of", "json", p]
    fr = json.loads(subprocess.run(a, stdout=subprocess.PIPE, universal_newlines=True).stdout).get("frames") or [{}]
    return {d.get("side_data_type"): d for d in fr[0].get("side_data_list") or []}


sd_src = side_data(src)
j = compress(src)
sd_out = side_data(j.get("out_path") or src) if j["status"] == "done" else {}
md, cl = "Mastering display metadata", "Content light level metadata"
check("2h source has HDR10 metadata", md in sd_src and cl in sd_src, list(sd_src))
check("2i HDR10 mastering display and MaxCLL kept", j["status"] == "done" and md in sd_out and cl in sd_out
      and sd_out[cl].get("max_content") == 1000 and sd_out[cl].get("max_average") == 400
      and sd_out[md].get("max_luminance") == sd_src[md].get("max_luminance"), (j["status"], sd_out))
# ordinary YUV sources: no colour arguments and no colour filters (as before 1.0)
yuv = [dict(pix_fmt="yuv420p"), dict(pix_fmt="yuv420p10le", color_trc="smpte2084"),
       dict(pix_fmt="yuv420p10le", color_trc="arib-std-b67"), dict(pix_fmt="yuvj420p"), dict(pix_fmt="nv12"),
       dict(pix_fmt="yuv422p10le"), dict(pix_fmt=""), dict(pix_fmt="gbrp10le", color_trc="smpte2084")]
bad = [x for x in yuv if app.color_args(dict(x, width=1920, height=1080)) or app.vfilters(dict(x, width=1920, height=1080))]
check("2j YUV/HDR/yuvj sources: color_args and vfilters are empty", not bad, bad)
check("2k odd size / interlaced YUV: filters as before",
      app.vfilters(dict(pix_fmt="yuv420p", width=1366, height=767)) == ["crop=trunc(iw/2)*2:trunc(ih/2)*2"]
      and app.vfilters(dict(pix_fmt="yuv420p", width=1920, height=1080, interlaced=True)) == ["bwdif=mode=send_field"])

check("2g full-range (yuvj) source keeps its colour", j["status"] == "done" and close(pixel(j["out_path"]), pixel(src)),
      (j["status"], pixel(src), j.get("out_path") and pixel(j["out_path"])))

# ---- 3. old audio in MOV: the Test clip cannot copy it into MKV -------------------------------------------
src = path("old_adpcm.mov")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=6", "-f", "lavfi", "-i", "sine=duration=6",
   "-c:v", "libx264", "-preset", "ultrafast", "-b:v", "8M", "-c:a", "adpcm_ima_qt", src)
j = run_test(src)
check("3a Test of a MOV with adpcm_ima_qt audio", j["status"] == "tested", (j["status"], j.get("error")))
tp = (j.get("test") or {}).get("test_path") or ""
check("3b Test result has audio", j["status"] == "tested" and
      len(ffprobe(tp, "stream=codec_type", "a")["streams"]) == 1)
j = compress(src)
check("3c full compression of it", j["status"] == "done", (j["status"], j.get("error")))

# ---- 4. more than 8 audio channels -------------------------------------------------------------------------
src = path("ch10.mkv")
ff("-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=3", "-f", "lavfi", "-i",
   "aevalsrc=" + "|".join("sin(%d*2*PI*t)" % (300 + 50 * i) for i in range(10)) + ":d=3:s=48000",
   "-c:v", "libx264", "-preset", "ultrafast", "-b:v", "8M", "-c:a", "pcm_s16le", src)
check("4a source has 10 channels", ffprobe(src, "stream=channels", "a:0")["streams"][0]["channels"] == 10)
j = compress(src)
a = ffprobe(j.get("out_path") or "", "stream=codec_name,channels,bit_rate", "a:0")["streams"] \
    if j["status"] == "done" else []
check("4b 10-channel audio: compressed", j["status"] == "done", (j["status"], j.get("error")))
check("4c downmixed to 8 channels AAC", a and a[0].get("channels") == 8 and a[0].get("codec_name") == "aac", a)
check("4c2 the job has a downmix note", "note.downmix" in note_keys(j), j.get("note"))
w = t.keys(app._check_entry(t.entry(src))["warn"])
check("4c3 the Replace check warns about the downmix", "rep.w.downmix" in w, w)
j = run_test(src)
check("4d Test of it (with the downmix note)", j["status"] == "tested" and "note.downmix" in note_keys(j),
      (j["status"], j.get("error"), j.get("note")))


def args_of(chs, mode="auto", codec="pcm_s16le"):
    return app.audio_args({"info": {"audio": [{"codec": codec, "channels": c} for c in chs]}}, {"audio": mode})


aa = args_of([2])
check("4e stereo keeps 192k", "192k" in aa and "-ac:a:0" not in aa, aa)
aa = args_of([2, 6, 12])
check("4f bitrate by channels: 6 ch 384k, 12 ch -> 8 ch 512k",
      aa[aa.index("-b:a:1") + 1] == "384k" and aa[aa.index("-b:a:2") + 1] == "512k"
      and aa[aa.index("-ac:a:2") + 1] == "8" and "-ac:a:1" not in aa, aa)

t.finish()
