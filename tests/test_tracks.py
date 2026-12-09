"""Audio and subtitle tracks (FW-031). Each audio track is decided on its own: what MP4 can hold (AAC, AC3, FLAC...)
is copied byte for byte, only DTS / TrueHD / PCM and the like are re-encoded to AAC, with a note saying which and why.
Audio "AAC" in the settings re-encodes everything, as before. Audio "For home theater (Dolby)" (FW-033) re-encodes the
same tracks, but multichannel ones to AC3 640k (more than 6 channels mixed down to 5.1), mono / stereo to AAC. Track names (title) of audio and subtitles reach the MP4
as the handler name that players show; languages and the default / forced flags stay as they were.
CPU mode (x265), generated clips only. The replace scenario sends its own test file to the Recycle Bin."""
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fwtest import T  # noqa: E402

t = T("tracks", need_bin=True)
app = t.start()
check, ff, V = t.check, t.ff, t.V


def path(name):
    return os.path.join(V, name)


def streams(p, sel):
    a = [app.FFPROBE, "-v", "error", "-select_streams", sel, "-show_entries",
         "stream=codec_name,channels,channel_layout,bit_rate:stream_tags:stream_disposition=default,forced", "-of", "json", p]
    r = subprocess.run(a, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return json.loads(r.stdout.decode("utf-8") or "{}").get("streams") or []


def tag(s, k):
    return {x.lower(): v for x, v in (s.get("tags") or {}).items()}.get(k)


def flags(ss):
    return [((s.get("disposition") or {}).get("default"), (s.get("disposition") or {}).get("forced")) for s in ss]


def amd5(p, i):
    """md5 of the packets of audio track i (no decoding): equal only for a byte-exact copy."""
    r = subprocess.run([app.FFMPEG, "-v", "error", "-i", p, "-map", "0:a:%d" % i, "-c", "copy", "-f", "md5", "-"],
                       stdout=subprocess.PIPE, universal_newlines=True)
    return r.stdout.strip()


def add(p, limit=120):
    app.add_path(p)
    j = app.JOBS[-1]
    t0 = time.time()
    while j["status"] == "probing" and time.time() - t0 < limit:
        time.sleep(0.1)
    return j


def compress(p, **kw):
    j = add(p)
    j["status"], j["error"], j["note"] = "running", "", ""  # as the app starts a job (a tested one is reused)
    app.do_full(j, t.settings(**kw))
    return j


def notes(j, key):
    n = j.get("note")
    n = n if isinstance(n, list) else [n]
    return [x.get("p") for x in n if isinstance(x, dict) and x.get("k") == key]


srt, ass = path("en.srt"), path("ru.ass")
with open(srt, "w", encoding="utf-8") as f:
    f.write("1\n00:00:00,500 --> 00:00:01,500\nHello\n\n2\n00:00:02,000 --> 00:00:02,800\nSecond line\n")
with open(ass, "w", encoding="utf-8") as f:
    f.write("[Script Info]\nScriptType: v4.00+\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, Bold\n"
            "Style: Default,Arial,40,&H0000FFFF,1\n\n[Events]\nFormat: Layer, Start, End, Style, Text\n"
            "Dialogue: 0,0:00:00.50,0:00:02.00,Default,Привет\n")
VID = ["-f", "lavfi", "-i", "testsrc2=size=640x360:rate=30:duration=3"]
X264 = ["-c:v", "libx264", "-preset", "ultrafast", "-b:v", "8M"]

# ---- 1. AAC 2.0 + AC3 5.1, SRT + ASS (forced), all with names: both audio tracks copied, names visible --------
c1 = path("aac_ac3.mkv")
ff(*VID, "-f", "lavfi", "-i", "sine=f=440:d=3", "-f", "lavfi", "-i", "sine=f=660:d=3", "-i", srt, "-i", ass,
   "-map", "0", "-map", "1", "-map", "2", "-map", "3", "-map", "4", *X264,
   "-c:a:0", "aac", "-ac:a:0", "2", "-c:a:1", "ac3", "-ac:a:1", "6", "-c:s:0", "srt", "-c:s:1", "ass",
   "-metadata:s:a:0", "language=eng", "-metadata:s:a:0", "title=Main",
   "-metadata:s:a:1", "language=rus", "-metadata:s:a:1", "title=Русский 5.1",
   "-metadata:s:s:0", "language=eng", "-metadata:s:s:0", "title=Full",
   "-metadata:s:s:1", "language=rus", "-metadata:s:s:1", "title=Надписи", "-disposition:s:1", "forced", c1)
j = compress(c1)
out = j.get("out_path") or ""
check("1a AAC + AC3 source compressed", j["status"] == "done", (j["status"], j.get("error")))
sa, oa = streams(c1, "a"), streams(out, "a")
ss, os_ = streams(c1, "s"), streams(out, "s")
check("1b both audio tracks kept as AAC + AC3", [s.get("codec_name") for s in oa] == ["aac", "ac3"], oa)
check("1c both audio tracks are byte-exact copies", all(amd5(c1, i) == amd5(out, i) for i in (0, 1)))
check("1d audio names visible (handler_name)", [tag(s, "handler_name") for s in oa] == ["Main", "Русский 5.1"],
      [s.get("tags") for s in oa])
check("1e subtitle names visible (handler_name)", [tag(s, "handler_name") for s in os_] == ["Full", "Надписи"],
      [s.get("tags") for s in os_])
check("1f languages kept (audio eng/rus, subtitles eng/rus)",
      [tag(s, "language") for s in oa] == ["eng", "rus"] and [tag(s, "language") for s in os_] == ["eng", "rus"])
# as in 1.0.0: MP4 marks the first track of each kind as default; forced comes from the source
check("1g default / forced flags as before (forced kept)", flags(ss)[1][1] == 1 and
      flags(oa) == [(1, 0), (0, 0)] and flags(os_) == [(1, 0), (0, 1)], (flags(sa), flags(oa), flags(ss), flags(os_)))
check("1h no re-encode note when everything is copied", not notes(j, "note.audio_aac"), j.get("note"))
# an MP4 compressed again (names now come from its own MP4 tags) keeps them
j = compress(out)
oa2 = streams(j.get("out_path") or "", "a")
check("1i MP4 again: audio names kept", j["status"] == "done" and
      [tag(s, "handler_name") for s in oa2] == ["Main", "Русский 5.1"], [s.get("tags") for s in oa2])
# Audio "AAC" chosen in the settings: everything re-encoded, as before, without the note
j = compress(c1, audio="aac")
oa = streams(j.get("out_path") or "", "a")
check("1j audio 'AAC' setting: both tracks re-encoded to AAC", j["status"] == "done" and
      [s.get("codec_name") for s in oa] == ["aac", "aac"] and amd5(c1, 1) != amd5(j["out_path"], 1), oa)
check("1k ...with names kept and no re-encode note", [tag(s, "handler_name") for s in oa] == ["Main", "Русский 5.1"]
      and not notes(j, "note.audio_aac"), (j.get("note"), [s.get("tags") for s in oa]))

# ---- 2. DTS 5.1 + FLAC: only DTS goes to AAC, FLAC copied byte for byte ---------------------------------------
c2 = path("dts_flac.mkv")
ff(*VID, "-f", "lavfi", "-i", "sine=f=440:d=3", "-f", "lavfi", "-i", "sine=f=550:d=3", "-i", srt,
   "-map", "0", "-map", "1", "-map", "2", "-map", "3", *X264,
   "-c:a:0", "dca", "-strict", "-2", "-ac:a:0", "6", "-c:a:1", "flac", "-c:s", "srt",
   "-metadata:s:a:0", "language=eng", "-metadata:s:a:0", "title=DTS 5.1",
   "-metadata:s:a:1", "language=jpn", "-metadata:s:a:1", "title=Lossless", c2)
check("2a source is DTS + FLAC", [s.get("codec_name") for s in streams(c2, "a")] == ["dts", "flac"])
j = compress(c2)
out = j.get("out_path") or ""
oa = streams(out, "a")
check("2b DTS + FLAC compressed", j["status"] == "done", (j["status"], j.get("error")))
check("2c DTS -> AAC 5.1, FLAC stays FLAC", [(s.get("codec_name"), s.get("channels")) for s in oa]
      == [("aac", 6), ("flac", 1)], oa)
check("2d FLAC is a byte-exact copy", amd5(c2, 1) == amd5(out, 1))
check("2e names and languages kept", [(tag(s, "handler_name"), tag(s, "language")) for s in oa]
      == [("DTS 5.1", "eng"), ("Lossless", "jpn")], [s.get("tags") for s in oa])
check("2f note: track 1 (dts) re-encoded, track 2 not", notes(j, "note.audio_aac") == [{"n": 1, "codec": "dts"}],
      j.get("note"))
x = app._check_entry(t.entry(c2))
w = t.keys(x["warn"])
check("2g Replace check: no downmix / lost-track warnings", not [k for k in w if k == "rep.w.downmix" or
                                                                 k.startswith("rep.w.lost")], w)
# the Test cuts a piece and compresses it the same way
j = add(c2)
j["status"] = "running"
app.do_test(j, t.settings(testlen=2))
tp = (j.get("test") or {}).get("test_path") or ""
check("2h Test of DTS + FLAC: AAC + FLAC with the note", j["status"] == "tested" and
      [s.get("codec_name") for s in streams(tp, "a")] == ["aac", "flac"] and notes(j, "note.audio_aac"),
      (j["status"], j.get("error"), j.get("note")))
r = t.run_replace(c2)
check("2i Replace of DTS + FLAC passes the full check", r["state"] == "done", r)

# ---- 3. PCM 24-bit -> AAC with the note ----------------------------------------------------------------------
c3 = path("pcm.mkv")
ff(*VID, "-f", "lavfi", "-i", "sine=f=440:d=3", "-map", "0", "-map", "1", *X264, "-c:a", "pcm_s24le", c3)
j = compress(c3)
oa = streams(j.get("out_path") or "", "a")
check("3a PCM -> AAC", j["status"] == "done" and [s.get("codec_name") for s in oa] == ["aac"],
      (j["status"], j.get("error"), oa))
check("3b note names the PCM track", notes(j, "note.audio_aac") == [{"n": 1, "codec": "pcm_s24le"}], j.get("note"))


# ---- 4. the arguments themselves ------------------------------------------------------------------------------
def job_of(*tracks):
    return {"info": {"audio": [{"codec": c, "channels": ch} for c, ch in tracks]}}


aa = app.audio_args(job_of(("aac", 2), ("ac3", 6), ("flac", 2)), {"audio": "auto"})
check("4a all copyable: one plain copy", aa == ["-c:a", "copy"], aa)
aa = app.audio_args(job_of(("aac", 2), ("dts", 6)), {"audio": "auto"})
check("4b AAC + DTS: copy track 0, AAC 384k for track 1",
      aa == ["-c:a:0", "copy", "-c:a:1", "aac", "-b:a:1", "384k"], aa)
aa = app.audio_args(job_of(("aac", 2), ("dts", 6)), {"audio": "aac"})
check("4c 'AAC' setting: every track to AAC", aa == ["-c:a:0", "aac", "-b:a:0", "192k", "-c:a:1", "aac", "-b:a:1", "384k"],
      aa)
d = app.downmixed(job_of(("opus", 12), ("pcm_s16le", 10)), {"audio": "auto"})
check("4d downmix only for tracks that are re-encoded", d == [(2, 10)], d)
d = app.downmixed(job_of(("opus", 12), ("pcm_s16le", 10)), {"audio": "aac"})
check("4e 'AAC' setting: downmix for every track above 8 channels", d == [(1, 12), (2, 10)], d)
info = {"audio": [{"title": "Main"}, {"title": ""}], "subs": ["subrip", "hdmv_pgs_subtitle", "ass"],
        "sub_titles": ["Full", "Image", "Signs"]}
ta = app.title_args(info, True)
check("4f titles: image subtitles skipped in the numbering",
      ta == ["-metadata:s:a:0", "handler_name=Main", "-metadata:s:s:0", "handler_name=Full",
             "-metadata:s:s:1", "handler_name=Signs"], ta)
check("4g titles: no subtitle names when subtitles are not carried (Test)",
      app.title_args(info, False) == ["-metadata:s:a:0", "handler_name=Main"])
aa = app.audio_args(job_of(("aac", 6), ("dts", 6), ("truehd", 8), ("pcm_s16le", 2), ("dts", 3), ("eac3", 8)),
                    {"audio": "dolby"})
check("4h 'Dolby': copyable copied, DTS 5.1 -> AC3 640k, TrueHD 7.1 -> AC3 5.1 640k, PCM stereo -> AAC 192k, DTS 3.0 "
      "-> AC3 640k", aa == ["-c:a:0", "copy", "-c:a:1", "ac3", "-b:a:1", "640k", "-c:a:2", "ac3", "-ac:a:2", "6",
                            "-b:a:2", "640k", "-c:a:3", "aac", "-b:a:3", "192k", "-c:a:4", "ac3", "-b:a:4", "640k",
                            "-c:a:5", "copy"], aa)
aa = app.audio_args(job_of(("ac3", 6), ("flac", 8)), {"audio": "dolby"})
check("4i 'Dolby' with nothing to re-encode: one plain copy", aa == ["-c:a", "copy"], aa)
d = app.downmixed(job_of(("truehd", 8), ("pcm_s16le", 12), ("dts", 6), ("opus", 12)), {"audio": "dolby"})
check("4j 'Dolby': downmix for re-encoded tracks above 6 channels", d == [(1, 8), (2, 12)], d)
cs = app.clean_settings({"audio": "dolby"}), app.clean_settings({"audio": "dts"}), app.clean_settings({"audio": "aac"})
check("4k settings: 'dolby' is kept, unknown values dropped, old ones still read", cs == ({"audio": "dolby"}, {},
                                                                                       {"audio": "aac"}), cs)

# ---- 5. "For home theater (Dolby)": DTS 5.1, PCM 7.1, TrueHD 5.1, PCM stereo + AC3 / FLAC / AAC that are copied --
c5 = path("dolby.mkv")
ff(*VID, *[x for f in (440, 470, 500, 530, 560, 590, 620) for x in ("-f", "lavfi", "-i", "sine=f=%d:d=3" % f)],
   "-map", "0", *[x for k in range(1, 8) for x in ("-map", str(k))], *X264, "-strict", "-2",
   "-c:a:0", "dca", "-ac:a:0", "6", "-c:a:1", "pcm_s24le", "-ac:a:1", "8", "-c:a:2", "truehd", "-ac:a:2", "6",
   "-c:a:3", "pcm_s16le", "-ac:a:3", "2", "-c:a:4", "ac3", "-ac:a:4", "6", "-c:a:5", "flac", "-ac:a:5", "2",
   "-c:a:6", "aac", "-ac:a:6", "2",
   "-metadata:s:a:0", "language=eng", "-metadata:s:a:0", "title=DTS 5.1",
   "-metadata:s:a:1", "language=rus", "-metadata:s:a:1", "title=Русский 7.1",
   "-metadata:s:a:2", "language=jpn", "-metadata:s:a:2", "title=TrueHD",
   "-metadata:s:a:3", "language=ger", "-metadata:s:a:3", "title=Stereo",
   "-metadata:s:a:4", "language=fre", "-metadata:s:a:5", "language=spa", "-metadata:s:a:6", "language=ita", c5)
sa = streams(c5, "a")
check("5a source: DTS 5.1, PCM 7.1, TrueHD 5.1, PCM 2.0, AC3 5.1, FLAC, AAC",
      [(s.get("codec_name"), s.get("channels")) for s in sa] == [("dts", 6), ("pcm_s24le", 8), ("truehd", 6),
                                                                  ("pcm_s16le", 2), ("ac3", 6), ("flac", 2), ("aac", 2)],
      [(s.get("codec_name"), s.get("channels")) for s in sa])
j = compress(c5, audio="dolby")
out = j.get("out_path") or ""
oa = streams(out, "a")
check("5b compressed in 'Dolby' mode, the MP4 opens in ffprobe", j["status"] == "done" and len(oa) == 7,
      (j["status"], j.get("error"), len(oa)))
check("5c DTS 5.1 -> AC3 5.1, PCM 7.1 -> AC3 5.1, TrueHD 5.1 -> AC3 5.1, PCM 2.0 -> AAC 2.0, the rest as they were",
      [(s.get("codec_name"), s.get("channels")) for s in oa] == [("ac3", 6), ("ac3", 6), ("ac3", 6), ("aac", 2),
                                                                  ("ac3", 6), ("flac", 2), ("aac", 2)],
      [(s.get("codec_name"), s.get("channels")) for s in oa])
check("5d AC3 at 640 kbit/s with a 5.1 layout", all(s.get("bit_rate") == "640000" and
                                                    (s.get("channel_layout") or "").startswith("5.1") for s in oa[:3]),
      [(s.get("bit_rate"), s.get("channel_layout")) for s in oa[:3]])
check("5e AC3 / FLAC / AAC that MP4 plays are byte-exact copies", all(amd5(c5, i) == amd5(out, i) for i in (4, 5, 6)))
check("5f names and languages kept", [(tag(s, "handler_name"), tag(s, "language")) for s in oa[:4]] ==
      [("DTS 5.1", "eng"), ("Русский 7.1", "rus"), ("TrueHD", "jpn"), ("Stereo", "ger")] and
      [tag(s, "language") for s in oa[4:]] == ["fre", "spa", "ita"], [s.get("tags") for s in oa])
check("5g notes name the target format for each re-encoded track", notes(j, "note.audio_dolby") == [
    {"n": 1, "codec": "dts", "fmt": "AC3 5.1"}, {"n": 2, "codec": "pcm_s24le", "fmt": "AC3 5.1"},
    {"n": 3, "codec": "truehd", "fmt": "AC3 5.1"}, {"n": 4, "codec": "pcm_s16le", "fmt": "AAC"}]
      and not notes(j, "note.audio_aac"), j.get("note"))
check("5h 7.1 -> 5.1 has its own downmix note", notes(j, "note.downmix_51") == [{"n": 2, "ch": 8}]
      and not notes(j, "note.downmix"), j.get("note"))
x = app._check_entry(t.entry(c5))
w = [m for m in x["warn"] if m["k"] == "rep.w.downmix"]
check("5i Replace check warns that track 2 went from 8 to 6 channels",
      [m.get("p") for m in w] == [{"n": 2, "a": 8, "b": 6}], x["warn"])
# the Test compresses its piece the same way
j = add(c5)
j["status"] = "running"
app.do_test(j, t.settings(testlen=2, audio="dolby"))
tp = (j.get("test") or {}).get("test_path") or ""
check("5j Test in 'Dolby' mode: same formats and notes", j["status"] == "tested" and
      [s.get("codec_name") for s in streams(tp, "a")] == ["ac3", "ac3", "ac3", "aac", "ac3", "flac", "aac"] and
      len(notes(j, "note.audio_dolby")) == 4, (j["status"], j.get("error"), j.get("note")))
# the same file in the default mode: AAC as before, with the reworded note
j = compress(c5)
oa = streams(j.get("out_path") or "", "a")
check("5k default ('Copy') mode unchanged: re-encoded tracks go to AAC", j["status"] == "done" and
      [(s.get("codec_name"), s.get("channels")) for s in oa[:4]] == [("aac", 6), ("aac", 8), ("aac", 6), ("aac", 2)]
      and len(notes(j, "note.audio_aac")) == 4 and not notes(j, "note.audio_dolby"), (j.get("note"), oa))

t.finish()
