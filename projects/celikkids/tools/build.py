#!/usr/bin/env python3
"""Generate the Celik Kids HyperFrames edit (index.html + compositions/*.html).

Edit decisions come from the Whisper transcript + frame review of the source
screen recording. Output times are seconds in the 1080x1920 film.
"""
import json, os, sys

P = sys.argv[1]
W, H = 1080, 1920
TOTAL = 56.6

# ---------------------------------------------------------------- shots
# (id, out_start, out_dur, src_in, rate, note)
SHOTS = [
    ("v-hook",    0.0, 3.0,  24.0, 4.0,   "Hook: game worlds scroll, fast"),
    ("v-home",    3.0, 2.6,  10.0, 1.0,   "Home screen, Celik Kids logo"),
    ("v-teacher", 5.6, 3.0,  18.4, 1.0,   "Teacher Celik adventure card"),
    ("v-worlds",  8.6, 7.7,  36.0, 4.675, "30 worlds montage (src 36-72)"),
    ("v-map",    16.3, 2.0,  93.4, 1.0,   "Festival Village map"),
    ("v-lionq",  18.3, 1.5, 148.0, 2.0,   "Quiz Q: lion dance (pause cut)"),
    ("v-liona",  19.8, 2.2, 152.8, 1.0,   "Correct: Chinese New Year, 'Well done'"),
    ("v-gawaiq", 22.0, 1.7, 164.5, 2.0,   "Quiz Q: Gawai"),
    ("v-gawaia", 23.7, 1.8, 167.9, 1.0,   "Correct: Gawai, 'Amazing!'"),
    ("v-result", 25.5, 2.8, 182.4, 1.0,   "Excellent! 8/10, new sticker"),
    ("v-trace1", 28.3, 2.1, 217.6, 1.5,   "Tracing: first attempt"),
    ("v-trace2", 30.4, 2.6, 222.9, 1.5,   "Tracing: try again, success"),
    ("v-trace3", 33.0, 4.4, 231.0, 1.0,   "'Cantiknya! Kamu berjaya menyurih. Bagus!'"),
    ("v-sheets", 37.4, 3.6,  74.4, 1.0,   "Worksheets library"),
    ("v-games",  41.0, 4.4,  56.0, 2.0,   "Game grid scroll"),
    ("v-cta",    45.4, 11.2,  0.5, 1.0,   "Home screen, shrinks into a phone card under the CTA"),
]

# punch / camera moves on #cam at each cut: (time, from_scale, to_scale, origin, dur, ease)
CAM = [
    (0.0,  1.0,  1.0,  "540px 960px", 0.01, "none"),
    (3.0,  1.08, 1.0,  "540px 600px", 0.5,  "expo.out"),
    (5.6,  1.08, 1.0,  "540px 700px", 0.5,  "expo.out"),
    (8.6,  1.06, 1.0,  "540px 960px", 0.4,  "expo.out"),
    (16.3, 1.08, 1.0,  "540px 900px", 0.5,  "expo.out"),
    (18.3, 1.06, 1.0,  "540px 700px", 0.4,  "expo.out"),
    (19.8, 1.0,  1.14, "760px 940px", 0.6,  "power2.inOut"),   # push to correct card
    (22.0, 1.06, 1.0,  "540px 700px", 0.4,  "expo.out"),
    (23.7, 1.0,  1.12, "700px 1250px", 0.6, "power2.inOut"),   # push to Gawai card
    (25.5, 1.1,  1.0,  "540px 700px", 0.6,  "expo.out"),
    (28.3, 1.06, 1.0,  "540px 1000px", 0.4, "expo.out"),
    (30.4, 1.0,  1.0,  "540px 1000px", 0.01, "none"),
    (33.0, 1.0,  1.1,  "540px 1050px", 0.7, "power2.inOut"),
    (37.4, 1.08, 1.0,  "540px 800px", 0.5,  "expo.out"),
    (41.0, 1.06, 1.0,  "540px 960px", 0.4,  "expo.out"),
    (45.4, 1.0,  0.42, "540px 1860px", 0.7,  "power3.inOut"),
]

# ---------------------------------------------------------------- audio
SONG_A_DUCK = [  # t local to the clip (starts at 0)
    (0, 1), (19.75, 1), (19.95, 0.3), (21.95, 0.3), (22.25, 1),
    (32.85, 1), (33.05, 0.25), (37.4, 0.25), (37.7, 1), (45.4, 1)]

# peak offsets measured with `hyperframes audio --json`
PEAK = {"whoosh": 0.162, "whoosh-short": 0.162, "pop": 0.12, "click-soft": 0.073,
        "sparkle": 0.027, "chime": 0.418, "impact-bass-1": 0.073}
DUR = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.37,
       "sparkle": 1.8, "chime": 2.5, "impact-bass-1": 2.12}
# (event time, file, volume, lane)
SFX = [
    (1.5,  "pop", 0.5, 3),
    (3.0,  "whoosh", 0.35, 3),
    (5.6,  "whoosh-short", 0.3, 3),
    (8.6,  "whoosh", 0.35, 3),
    (9.2,  "pop", 0.45, 3),
    (11.5, "pop", 0.45, 3),
    (13.6, "click-soft", 0.5, 3),
    (16.3, "whoosh-short", 0.35, 3),
    (24.2, "sparkle", 0.35, 3),
    (25.6, "chime", 0.4, 4),
    (28.3, "whoosh", 0.35, 3),
    (30.4, "pop", 0.45, 3),
    (37.4, "whoosh-short", 0.35, 3),
    (37.7, "pop", 0.45, 4),
    (41.2, "click-soft", 0.5, 3),
    (42.5, "click-soft", 0.5, 3),
    (43.8, "click-soft", 0.5, 3),
    (45.4, "whoosh", 0.35, 3),
    (50.36, "pop", 0.45, 3),
    (51.18, "pop", 0.45, 4),
    (51.64, "pop", 0.45, 3),
    (52.6, "impact-bass-1", 0.5, 4),
]

# ---------------------------------------------------------------- scenes
SCENES = [  # id, start, dur
    ("hook", 0.0, 3.0), ("intro", 3.0, 5.6), ("worlds", 8.6, 7.7),
    ("quiz", 16.3, 12.0), ("trace", 28.3, 9.1), ("sheets", 37.4, 3.6),
    ("perks", 41.0, 4.4), ("cta", 45.4, 11.2),
]

BASE_CSS = """
    #root { position: absolute; inset: 0; font-family: 'Nunito', sans-serif; color: #3A2210; }
    .clip { position: absolute; }
    .card { background: #FFF4DC; border: 6px solid #3A2210; border-radius: 36px;
            box-shadow: 0 12px 0 #3A2210; padding: 18px 34px; font-weight: 900;
            text-align: center; line-height: 1.05; }
    .pill { border-radius: 999px; padding: 16px 38px; font-size: 50px; }
    .yellow { background: #FFC93C; }
    .purple { background: #7B4DFF; color: #fff; }
    .teal { background: #0E8FA0; color: #fff; }
    .pink { background: #E8336F; color: #fff; }
    .stroke { color: #fff; -webkit-text-stroke: 12px #3A2210; paint-order: stroke fill; font-weight: 900; }
    .row { position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; }
    .row.low { left: 120px; width: 660px; }
    .low .pill { font-size: 44px; padding: 14px 32px; }
    .scrim { position: absolute; inset: 0; background: rgba(28,14,2,0.62); }
"""

def scene_file(sid, dur, css, body, js):
    return f"""<template>
  <style>{BASE_CSS}{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-duration="{dur}">
{body}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
{js}
    window.__timelines["{sid}"] = tl;
  </script>
</template>
"""

def clip(id_, start, dur, inner, cls="", style="", extra=""):
    return (f'    <div id="{id_}" class="clip {cls}" data-start="{start}" data-duration="{dur}" '
            f'data-track-index="0" style="{style}" {extra}>{inner}</div>')

# reusable motion snippets ---------------------------------------------------
def pop_in(sel, t, d=0.45, from_scale=0.6):
    return (f'    tl.fromTo("{sel}", {{ scale: {from_scale}, opacity: 0, filter: "blur(8px)" }}, '
            f'{{ scale: 1, opacity: 1, filter: "blur(0px)", duration: {d}, ease: "back.out(1.7)" }}, {t});')

def rise_in(sel, t, d=0.4):
    return (f'    tl.fromTo("{sel}", {{ y: 60, opacity: 0, filter: "blur(10px)" }}, '
            f'{{ y: 0, opacity: 1, filter: "blur(0px)", duration: {d}, ease: "expo.out" }}, {t});')

def blur_out(sel, t, d=0.2):
    return (f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(10px)", scale: 0.96, duration: {d}, '
            f'ease: "power2.in" }}, {t});')

def counter(sel, t, to, d=0.6, fmt=False):
    f = 'Math.round(o.v).toLocaleString("en-US")' if fmt else 'Math.round(o.v)'
    return (f'    (function(){{ const el = document.querySelector("{sel}"); const o = {{ v: 0 }};\n'
            f'      tl.fromTo(o, {{ v: 0 }}, {{ v: {to}, duration: {d}, ease: "power2.out", '
            f'onUpdate: () => {{ el.textContent = {f}; }} }}, {t}); }})();')

scenes = {}

# HOOK ----------------------------------------------------------------------
scenes["hook"] = scene_file("hook", 3.0, """
    #hk-l1 { top: 560px; }
    #hk-l1 .card { font-size: 92px; padding: 26px 44px; }
    #hk-l2 { top: 520px; }
    #hk-l2 .pill { font-size: 58px; }
    #hk-l3 { top: 660px; }
    #hk-l3 .card { font-size: 132px; padding: 18px 48px; transform-origin: 50% 50%; }
""", "\n".join([
    clip("hk-scrim", 0, 3.0, "", "scrim", "", 'data-layout-ignore'),
    clip("hk-l1", 0, 1.5, '<div class="card yellow" id="hk-l1c">Anak asyik<br>main telefon?</div>', "row"),
    clip("hk-l2", 1.5, 1.5, '<div class="card pill purple" id="hk-l2c">Jadikan masa</div>', "row"),
    clip("hk-l3", 1.5, 1.5, '<div class="card yellow" id="hk-l3c">BELAJAR!</div>', "row"),
]), "\n".join([
    # frame 0 already shows the hook line; a tiny settle so it is not dead
    '    tl.fromTo("#hk-l1c", { scale: 1.04 }, { scale: 1, duration: 0.5, ease: "expo.out" }, 0);',
    blur_out("#hk-l1c", 1.32, 0.16),
    rise_in("#hk-l2c", 1.5, 0.3),
    '    tl.fromTo("#hk-l3c", { scale: 1.7, rotation: -10, opacity: 0 }, { scale: 1, rotation: -4, opacity: 1, duration: 0.35, ease: "back.out(2)" }, 1.55);',
    blur_out("#hk-l2c, #hk-l3c", 2.82, 0.15),
]))

# INTRO ---------------------------------------------------------------------
scenes["intro"] = scene_file("intro", 5.6, """
    #in-a, #in-b { top: 1100px; }
""", "\n".join([
    clip("in-a", 0.1, 2.5, '<div class="card pill teal" id="in-ac">Belajar sambil bermain</div>', "row low"),
    clip("in-b", 2.6, 3.0, '<div class="card pill pink" id="in-bc">Untuk anak 4&ndash;6 tahun</div>', "row low"),
]), "\n".join([
    rise_in("#in-ac", 0.1), blur_out("#in-ac", 2.35, 0.2),
    rise_in("#in-bc", 2.65), blur_out("#in-bc", 5.35, 0.2),
]))

# WORLDS --------------------------------------------------------------------
scenes["worlds"] = scene_file("worlds", 7.7, """
    #wd-scrim { background: radial-gradient(ellipse at 50% 42%, rgba(28,14,2,0.8) 0%, rgba(28,14,2,0.5) 75%); }
    .num { font-size: 250px; line-height: 0.9; color: #FFC93C; -webkit-text-stroke: 14px #3A2210; paint-order: stroke fill; font-weight: 900; text-align: center; }
    .lab { font-size: 70px; margin-top: 18px; }
    .stat { position: absolute; left: 0; width: 1080px; top: 420px; display: flex; flex-direction: column; align-items: center; }
    #wd-tags { top: 900px; left: 120px; width: 660px; flex-wrap: wrap; gap: 16px; }
    #wd-tags .pill { font-size: 44px; padding: 12px 28px; }
""", "\n".join([
    clip("wd-scrim", 0.4, 7.3, "", "scrim", "", 'data-layout-ignore'),
    clip("wd-s1", 0.6, 2.3, '<div id="wd-s1c" class="stat"><div class="num" id="wd-n1">0</div><div class="card pill yellow lab">DUNIA</div></div>', "", "inset:0"),
    clip("wd-s2", 2.9, 4.8, '<div id="wd-s2c" class="stat"><div class="num" id="wd-n2">0</div><div class="card pill yellow lab">PERMAINAN</div></div>', "", "inset:0"),
    clip("wd-tags", 5.0, 2.7, "".join(
        f'<div class="card pill {c}" id="wd-t{i}">{t}</div>' for i, (t, c) in enumerate(
            [("BM", "teal"), ("English", "purple"), ("Jawi", "pink"), ("Nombor", "teal"), ("Sains", "purple")])),
        "row"),
]), "\n".join([
    '    tl.fromTo("#wd-scrim", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0.4);',
    pop_in("#wd-s1c", 0.6), counter("#wd-n1", 0.6, 30, 0.5),
    blur_out("#wd-s1c", 2.7, 0.18),
    pop_in("#wd-s2c", 2.9), counter("#wd-n2", 2.9, 379, 0.8),
    '    tl.to("#wd-s2c", { y: -100, scale: 0.82, duration: 0.5, ease: "power3.inOut" }, 4.6);',
    *[pop_in(f"#wd-t{i}", 5.0 + i * 0.09, 0.35, 0.5) for i in range(5)],
    blur_out("#wd-s2c, #wd-tags .pill", 7.45, 0.2),
]))

# QUIZ ----------------------------------------------------------------------
scenes["quiz"] = scene_file("quiz", 12.0, """
    #qz-a { top: 1110px; }
    #qz-b { top: 1165px; }
""", "\n".join([
    clip("qz-a", 0.1, 3.4, '<div class="card pill yellow" id="qz-ac">Kuiz Perayaan Malaysia</div>', "row low"),
    clip("qz-b", 9.4, 2.6, '<div class="card pill purple" id="qz-bc">Kumpul bintang &amp; sticker!</div>', "row low"),
]), "\n".join([
    rise_in("#qz-ac", 0.1), blur_out("#qz-ac", 3.25, 0.2),
    pop_in("#qz-bc", 9.45), blur_out("#qz-bc", 11.75, 0.2),
]))

# TRACE ---------------------------------------------------------------------
CAP = [("tr-c1", "Cantiknya!", 33.15, 34.4), ("tr-c2", "Kamu berjaya menyurih!", 34.5, 36.45),
       ("tr-c3", "Bagus!", 36.55, 37.4)]
scenes["trace"] = scene_file("trace", 9.1, """
    #tr-a { top: 330px; }
    #tr-b { top: 300px; }
    #tr-b .card { font-size: 76px; padding: 20px 40px; }
    .cap { position: absolute; left: 0; width: 1080px; top: 320px; display: flex; justify-content: center; }
    .cap div { background: #3A2210; color: #fff; border-radius: 30px; padding: 14px 30px; font-size: 60px;
               font-weight: 900; box-shadow: 0 10px 0 rgba(0,0,0,.25); }
""", "\n".join([
    clip("tr-a", 0.1, 2.0, '<div class="card pill teal" id="tr-ac">Latih jari menulis</div>', "row"),
    clip("tr-b", 2.1, 2.6, '<div class="card yellow" id="tr-bc">Salah? Cuba lagi!</div>', "row"),
    *[clip(i, round(s - 28.3, 2), round(e - s, 2), f'<div id="{i}t">{t}</div>', "cap")
      for i, t, s, e in CAP],
]), "\n".join([
    rise_in("#tr-ac", 0.1), blur_out("#tr-ac", 1.9, 0.18),
    '    tl.fromTo("#tr-bc", { scale: 1.5, rotation: 6, opacity: 0 }, { scale: 1, rotation: -3, opacity: 1, duration: 0.35, ease: "back.out(2)" }, 2.1);',
    blur_out("#tr-bc", 4.5, 0.18),
    *[pop_in(f"#{i}t", round(s - 28.3, 2), 0.3, 0.7) for i, t, s, e in CAP],
    *[blur_out(f"#{i}t", round(e - 28.3 - 0.14, 2), 0.12) for i, t, s, e in CAP],
]))

# SHEETS --------------------------------------------------------------------
scenes["sheets"] = scene_file("sheets", 3.6, """
    .num { font-size: 200px; line-height: 0.9; color: #FFC93C; -webkit-text-stroke: 14px #3A2210; paint-order: stroke fill; font-weight: 900; }
    .stat { position: absolute; left: 0; width: 1080px; top: 470px; display: flex; flex-direction: column; align-items: center; }
    .lab { font-size: 58px; margin-top: 18px; padding: 18px 36px; }
""", "\n".join([
    clip("sh-scrim", 0.1, 3.5, "", "scrim", "", 'data-layout-ignore'),
    clip("sh-s", 0.3, 3.3, '<div id="sh-sc" class="stat"><div class="num"><span id="sh-n">0</span>+</div><div class="card lab">lembaran kerja<br>boleh cetak</div></div>', "", "inset:0"),
]), "\n".join([
    '    tl.fromTo("#sh-scrim", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0.1);',
    pop_in("#sh-sc", 0.3), counter("#sh-n", 0.3, 1000, 0.7, fmt=True),
    blur_out("#sh-sc", 3.35, 0.2),
]))

# PERKS ---------------------------------------------------------------------
CHECK = ('<svg width="64" height="64" viewBox="0 0 64 64"><circle cx="32" cy="32" r="29" fill="#2BB673" '
         'stroke="#3A2210" stroke-width="5"/><path d="M18 33 l9 9 l19 -20" fill="none" stroke="#fff" '
         'stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
PERKS = [("Tiada iklan", 0.2), ("Main tanpa internet", 1.5), ("3 peranti sekeluarga", 2.8)]
scenes["perks"] = scene_file("perks", 4.4, """
    .perk { display: flex; align-items: center; gap: 18px; font-size: 46px; padding: 14px 30px 14px 18px; }
""", "\n".join([
    clip("pk-scrim", 0.0, 4.4, "", "scrim", "", 'data-layout-ignore'),
    *[clip(f"pk-{i}", t, round(4.4 - t, 2), f'<div class="card perk" id="pk-{i}c">{CHECK}<span>{s}</span></div>',
           "row low", f"top:{470 + i * 160}px") for i, (s, t) in enumerate(PERKS)],
]), "\n".join([
    '    tl.fromTo("#pk-scrim", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0);',
    *[(f'    tl.fromTo("#pk-{i}c", {{ x: -120, opacity: 0, filter: "blur(10px)" }}, '
       f'{{ x: 0, opacity: 1, filter: "blur(0px)", duration: 0.45, ease: "expo.out" }}, {t});')
      for i, (s, t) in enumerate(PERKS)],
    blur_out("#pk-0c, #pk-1c, #pk-2c", 4.18, 0.18),
]))

# CTA -----------------------------------------------------------------------
BADGES = [("1", "379 permainan", 4.96), ("2", "1,000+ lembaran kerja", 5.78), ("3", "Sekali bayar RM39.90", 6.24)]
scenes["cta"] = scene_file("cta", 11.2, """
    #ct-logo { top: 300px; font-size: 132px; font-weight: 900; letter-spacing: -2px; }
    #ct-logo .c { color: #33C6D6; -webkit-text-stroke: 14px #3A2210; paint-order: stroke fill; }
    #ct-logo .k { color: #FF8A1F; -webkit-text-stroke: 14px #3A2210; paint-order: stroke fill; }
    #ct-q { top: 490px; font-size: 76px; font-weight: 900; color: #3A2210; }
    .badge { display: flex; align-items: center; gap: 18px; font-size: 44px; padding: 12px 28px 12px 14px; }
    .badge b { display: inline-flex; width: 66px; height: 66px; border-radius: 50%; background: #FFC93C;
               border: 5px solid #3A2210; align-items: center; justify-content: center; font-size: 46px; }
    #ct-btn { top: 950px; }
    #ct-btn .card { font-size: 72px; padding: 20px 48px; }
""", "\n".join([
    clip("ct-logo", 0.15, 11.05, '<div id="ct-logoc"><span class="c">Celik</span> <span class="k">Kids</span></div>', "row"),
    clip("ct-q", 2.8, 8.4, '<div id="ct-qc">Dah bersedia?</div>', "row"),
    *[clip(f"ct-b{n}", t, round(11.2 - t, 2), f'<div class="card badge" id="ct-b{n}c"><b>{n}</b><span>{s}</span></div>',
           "row low", f"top:{610 + i * 112}px") for i, (n, s, t) in enumerate(BADGES)],
    clip("ct-btn", 7.2, 4.0, '<div class="card purple" id="ct-btnc">celikkids.net</div>', "row low"),
]), "\n".join([
    pop_in("#ct-logoc", 0.15, 0.55, 0.5),
    rise_in("#ct-qc", 2.8, 0.35),
    *[pop_in(f"#ct-b{n}c", t, 0.35, 0.5) for n, s, t in BADGES],
    '    tl.fromTo("#ct-btnc", { scale: 1.8, opacity: 0, rotation: -6 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.4, ease: "back.out(2.2)" }, 7.2);',
]))

# ---------------------------------------------------------------- index.html
def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")

videos = []
for i, (vid, s, d, src, rate, note) in enumerate(SHOTS):
    rate_attr = f' data-playback-rate="{rate}"' if rate != 1.0 else ""
    videos.append(
        f'        <!-- {note} -->\n'
        f'        <video id="{vid}" class="clip" src="assets/footage/app.mp4" muted playsinline '
        f'data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{rate_attr} '
        f'data-track-index="0"></video>')

duck = json.dumps({"version": 1, "lanes": [{"target": "volume", "points": [{"t": t, "v": v} for t, v in SONG_A_DUCK]}]})
audio = [
    f'      <!-- Theme song (from the app) chorus onward: the film\'s clock -->\n'
    f'      <audio id="song-a" src="assets/audio/app-audio.m4a" data-start="0" data-duration="45.4" '
    f'data-media-start="47.55" data-volume="1" data-fade-out="0.25" data-track-index="1" '
    f'data-automation="{duck.replace(chr(34), "&quot;")}"></audio>',
    f'      <!-- "Hai kawan-kawan, dah bersedia? Satu, dua, tiga, jom kita mulai!" under the CTA -->\n'
    f'      <audio id="song-b" src="assets/audio/app-audio.m4a" data-start="45.4" data-duration="11.2" '
    f'data-media-start="3.55" data-volume="1" data-fade-in="0.08" data-fade-out="1.2" data-track-index="1"></audio>',
    f'      <!-- App voice: "Right, well done" -->\n'
    f'      <audio id="vo-lion" src="assets/audio/app-audio.m4a" data-start="20" data-duration="2" '
    f'data-media-start="153" data-volume="1" data-fade-in="0.06" data-fade-out="0.12" data-track-index="2"></audio>',
    f'      <!-- App voice: "Cantiknya! Kamu berjaya menyurih. Bagus!" -->\n'
    f'      <audio id="vo-trace" src="assets/audio/app-audio.m4a" data-start="33.05" data-duration="4.35" '
    f'data-media-start="231.05" data-volume="1" data-fade-in="0.06" data-fade-out="0.12" data-track-index="2"></audio>',
]
for i, (t, f, vol, lane) in enumerate(SFX):
    st = max(0.0, t + 0.033 - PEAK[f])
    audio.append(f'      <audio id="sfx-{i+1:02d}" src="assets/sfx/{f}.mp3" data-start="{fmt(st)}" '
                 f'data-duration="{fmt(DUR[f])}" data-volume="{vol}" data-track-index="{lane}"></audio>')

hosts = []
for sid, s, d in SCENES:
    hosts.append(
        f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
        f'data-start="{fmt(s)}" data-duration="{fmt(d)}" data-track-index="5" data-track-kind="graphics" '
        f'data-width="{W}" data-height="{H}" style="z-index: 10"></div>')

cam_js = []
for t, a, b, origin, d, ease in CAM:
    if ease == "none":
        cam_js.append(f'      tl.set("#cam", {{ scale: {b}, transformOrigin: "{origin}" }}, {t});')
    else:
        cam_js.append(f'      tl.fromTo("#cam", {{ scale: {a}, transformOrigin: "{origin}" }}, '
                      f'{{ scale: {b}, duration: {d}, ease: "{ease}", immediateRender: false }}, {t});')

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- Celik Kids promo, cut from a 6-min screen recording. Built from scratchpad build.py -->
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #FFF4DC; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #cam {{ position: absolute; inset: 0; overflow: hidden; z-index: 1; }}
      #cta-bg {{ position: absolute; inset: 0; z-index: 0;
                background: radial-gradient(circle at 50% 30%, #FFE08A 0%, #FFB547 55%, #FF8A1F 100%); }}
      #cam video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{TOTAL}"
         data-width="{W}" data-height="{H}">
      <div id="cta-bg" class="clip" data-start="45.4" data-duration="11.2" data-track-index="4" data-layout-ignore></div>
      <div id="cam" data-layout-allow-overflow>
{chr(10).join(videos)}
      </div>
{chr(10).join(audio)}
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(cam_js)}
      tl.fromTo("#cam", {{ borderRadius: 0, rotation: 0, boxShadow: "0 0 0 0 rgba(58,34,16,0)" }},
        {{ borderRadius: 90, rotation: -3, boxShadow: "0 0 0 14px #3A2210", duration: 0.7, ease: "power3.inOut", immediateRender: false }}, 45.4);
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

os.makedirs(os.path.join(P, "compositions"), exist_ok=True)
open(os.path.join(P, "index.html"), "w").write(index)
for sid, html in scenes.items():
    open(os.path.join(P, "compositions", f"{sid}.html"), "w").write(html)

# edit decision list for humans
with open(os.path.join(P, "EDL.md"), "w") as f:
    f.write("| Out (s) | Dur | Source in (s) | Speed | Shot |\n|---|---|---|---|---|\n")
    for vid, s, d, src, rate, note in SHOTS:
        f.write(f"| {s:.1f} | {d:.1f} | {src:.1f}–{src + d * rate:.1f} | {rate}x | {note} |\n")
print("built", len(SHOTS), "shots,", len(SFX), "sfx,", len(scenes), "scenes")
