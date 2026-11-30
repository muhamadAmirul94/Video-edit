#!/usr/bin/env python3
"""Celik Kids Official Promo V1 — composition generator.

Writes index.html, compositions/*.html, CelikKids_Promo_Subtitles.srt and EDL.md
from the tables below. Edit a table, re-run, then `tools/render.sh`.

    python3 tools/build.py            # from the project folder

Every time in the tables is in seconds. VO_* times are positions inside the
supplied ElevenLabs narration; the film places the narration at OFF seconds.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
W, H = 1080, 1920
OFF = 0.2           # narration starts 0.2 s in, so frame 0 is already the hook
TOTAL = 50.6        # 47.39 s narration + end card hold (website on screen ~7 s)

# Gameplay frame (rounded card) and how the 1640x2360 iPad recording sits in it.
FX, FY, FW, FH = 100, 290, 880, 1070
SRC_W, SRC_H = 1640, 2360
CROP_TOP = 225                       # Safari status/tab bar, in source pixels
VSCALE = FW / SRC_W                  # 0.5488
VID_H = round(SRC_H * VSCALE)        # 1295
VID_TOP = -round(CROP_TOP * VSCALE)  # -123

# ------------------------------------------------------------------ shots
# id, out_start, out_dur, src_in, rate, gameplay_audio, label, note
SHOTS = [
    ("s-hook",   0.00, 4.40,  38.6, 1.0,   True,  "Lumba Huruf Celik", "Race: find J, 'Bagus!'"),
    ("s-meet",   4.40, 2.00, 219.35, 0.5,  False, "Cikgu Celik",       "Celik Kids sign + Cikgu Celik"),
    ("s-worlds", 6.40, 6.90,   0.5, 3.9,   False, "30 Dunia Pembelajaran", "Learning worlds scroll"),
    ("s-huruf", 13.30, 2.30,  43.0, 1.0,   True,  "Lumba Huruf Celik", "Race: find U"),
    ("s-kira",  15.60, 0.90, 110.3, 2.0,   False, "Jom Kira",          "Count 3 bananas -> 3"),
    ("s-ejaan", 16.50, 0.80, 167.2, 2.0,   False, "Ejaan Betul",       "Pick 'telur' -> Terbaik!"),
    ("s-subjek",17.30, 2.20, 145.1, 1.0,   False, "BM · English · Sains · Jawi", "Subject worlds grid"),
    ("s-tamat", 19.50, 1.30,  69.0, 1.0,   True,  "Lumba Huruf Celik", "Race finish: Tamat!"),
    ("s-star",  20.80, 1.80,  71.0, 1.0,   True,  "Bintang & Pelekat", "Super bintang 8/8, new sticker"),
    ("s-media", 22.60, 3.30, 216.95, 0.31, False, "Lagu · Video · Buku Cerita", "Home: Video/Lagu/Cerita tiles"),
    ("s-sheets",25.90, 3.26, 202.5, 1.0,   False, "Perpustakaan Lembaran", "Worksheet library"),
    ("s-profil",29.16, 1.74, 225.3, 1.0,   False, "Profil Anak",       "Child profile: stars, stickers"),
    ("s-trofi", 30.90, 2.02, 209.8, 1.0,   False, "Trofi & Pencapaian", "Trophy + achievements tabs"),
    ("s-price", 32.92, 7.04, 174.6, 1.0,   False, None,                "Ejaan Betul under the price card"),
    ("s-demo",  39.96, 2.70,  31.0, 1.0,   False, "Cuba Demo Percuma", "Lumba Huruf start menu"),
]
END_START = 42.66   # end card; the gameplay frame leaves

# frame-content punch-ins: (time, from, to, origin, dur, ease)
PUNCH = [
    (0.00, 1.0, 1.0, "450px 600px", 0.01, "none"),
    (2.60, 1.0, 1.12, "450px 650px", 0.8, "power2.inOut"),     # race: push toward letters
    (4.40, 1.08, 1.0, "450px 300px", 0.45, "expo.out"),
    (6.40, 1.06, 1.0, "450px 585px", 0.45, "expo.out"),
    (13.30, 1.06, 1.0, "450px 585px", 0.35, "expo.out"),
    (15.60, 1.0, 1.0, "450px 585px", 0.01, "none"),
    (17.30, 1.06, 1.0, "450px 400px", 0.35, "expo.out"),
    (19.50, 1.0, 1.0, "450px 585px", 0.01, "none"),
    (20.80, 1.08, 1.0, "450px 400px", 0.45, "expo.out"),
    (22.60, 1.0, 1.22, "450px 520px", 0.9, "power2.inOut"),    # push to the Video/Lagu/Cerita tiles
    (25.90, 1.06, 1.0, "450px 400px", 0.45, "expo.out"),
    (29.16, 1.06, 1.0, "450px 300px", 0.45, "expo.out"),
    (30.90, 1.06, 1.0, "450px 400px", 0.45, "expo.out"),
    (32.92, 1.0, 1.0, "450px 585px", 0.01, "none"),
    (39.96, 1.06, 1.0, "450px 585px", 0.45, "expo.out"),
]
WIPES = [4.40, 6.40, 13.30, 20.80, 25.90, 29.16]   # branded wipe across the frame at these cuts

# ------------------------------------------------------------------ narration
# (text, vo_start, vo_end, [highlight words], style) — word times from Whisper on the supplied MP3
CAPTIONS = [
    ("Anak suka main telefon,", 0.00, 1.32, ["telefon,"]),
    ("tapi tak tahu", 1.80, 2.90, []),
    ("nak bagi anak belajar apa?", 2.90, 4.00, ["belajar"]),
    ("Jom kenali Celik Kids!", 4.30, 5.98, ["@Celik Kids!"]),
    ("379 permainan pendidikan,", 6.86, 8.84, ["379"]),
    ("30 dunia pembelajaran,", 9.20, 10.92, ["30", "dunia"]),
    ("semuanya dalam satu platform.", 11.26, 12.92, ["satu", "platform."]),
    ("Anak-anak boleh belajar", 13.32, 14.52, []),
    ("mengenal huruf, mengira,", 14.52, 16.02, ["huruf,", "mengira,"]),
    ("membaca, bahasa Inggeris,", 16.34, 17.98, ["membaca,", "Inggeris,"]),
    ("sains dan jawi", 18.20, 19.28, ["sains", "jawi"]),
    ("sambil bermain.", 19.28, 20.30, ["bermain."]),
    ("Hei, bukan itu sahaja!", 20.60, 22.12, []),
    ("Ada juga lagu pendidikan,", 22.40, 24.06, ["lagu"]),
    ("video, buku cerita", 24.36, 25.74, ["video,", "buku", "cerita"]),
    ("dan lebih seribu lembaran kerja", 25.74, 27.86, ["seribu", "lembaran", "kerja"]),
    ("yang boleh dicetak.", 27.86, 28.96, ["dicetak."]),
    ("Ibu ayah juga boleh", 28.96, 30.42, []),
    ("memantau perkembangan", 30.42, 31.56, ["memantau"]),
    ("pembelajaran anak.", 31.56, 32.44, []),
    ("Paling best, hanya RM39.90.", 32.72, 35.74, ["RM39.90."]),
    ("Bayar sekali sahaja.", 36.26, 37.80, ["sekali"]),
    ("Tak perlu bayar setiap bulan.", 38.00, 39.52, ["setiap", "bulan."]),
    ("Jom cuba demo percuma", 39.76, 41.00, ["demo", "percuma"]),
    ("di celikkids.net.", 41.00, 42.46, ["@celikkids.net."]),
    ("Celik Kids.", 42.70, 43.46, ["@Celik Kids."]),
    ("Belajar sambil bermain.", 43.62, 45.08, ["bermain."]),
    ("Meneroka sambil bergembira.", 45.36, 47.00, ["bergembira."]),
]

# ------------------------------------------------------------------ sound
# peak offsets measured with `hyperframes audio --json` (the hit lands 1 frame after the picture)
PEAK = {"whoosh": 0.162, "whoosh-short": 0.162, "pop": 0.12, "click-soft": 0.073,
        "sparkle": 0.027, "chime": 0.418, "impact-bass-1": 0.073}
SFX_DUR = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.37,
           "sparkle": 1.8, "chime": 2.5, "impact-bass-1": 2.12}
SFX = [  # (film time of the visual event, file, volume)
    (4.40, "whoosh-short", 0.28), (6.40, "whoosh", 0.28), (7.26, "pop", 0.35), (9.60, "pop", 0.35),
    (11.66, "click-soft", 0.4), (13.30, "whoosh-short", 0.25), (20.80, "whoosh", 0.28),
    (21.10, "sparkle", 0.3), (25.90, "whoosh-short", 0.25), (26.88, "pop", 0.35),
    (29.16, "whoosh", 0.28), (32.92, "whoosh", 0.3), (34.34, "impact-bass-1", 0.4),
    (36.66, "pop", 0.35), (38.40, "pop", 0.35), (39.96, "whoosh-short", 0.28),
    (42.66, "whoosh", 0.3), (43.00, "sparkle", 0.32), (44.20, "pop", 0.32), (45.00, "pop", 0.32),
    (45.80, "click-soft", 0.4), (46.60, "pop", 0.35),
]
VO_GAIN = 1.585     # +4 dB: the supplied MP3 measures -20.1 LUFS; this lands near -16 LUFS
MUSIC_LEVEL = 0.10  # brief: background music at 8-12 %
GAMEPLAY_LEVEL = 0.12
MASTER = 0.84       # -1.5 dB on every track: the V1 mix measured -13.0 LUFS; this lands near -14.5


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# ================================================================== scenes
BASE_CSS = """
    #root { position: absolute; inset: 0; font-family: 'Nunito', sans-serif; color: #2A1450; }
    .clip { position: absolute; }
    .row { position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; }
    .pill { border-radius: 999px; font-weight: 900; white-space: nowrap; }
    .card { background: #fff; border-radius: 40px; font-weight: 900; text-align: center;
            box-shadow: 0 14px 0 rgba(91,44,160,.22), 0 22px 50px rgba(91,44,160,.18); }
    .purple { background: #7B3FE4; color: #fff; }
    .yellow { background: #FFD23F; color: #2A1450; }
    .pink { background: #E0367F; color: #fff; }
"""


def scene(sid, dur, css, body, js, extra_root=""):
    return f"""<template>
  <style>{BASE_CSS}{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-duration="{fmt(dur)}"{extra_root}>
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
    return (f'    <div id="{id_}" class="clip {cls}" data-start="{fmt(start)}" data-duration="{fmt(dur)}" '
            f'data-track-index="0" style="{style}" {extra}>{inner}</div>')


def pop_in(sel, t, d=0.4, s0=0.6, ease="back.out(1.8)"):
    return (f'    tl.fromTo("{sel}", {{ scale: {s0}, opacity: 0, filter: "blur(8px)" }}, '
            f'{{ scale: 1, opacity: 1, filter: "blur(0px)", duration: {d}, ease: "{ease}" }}, {fmt(t)});')


def rise_in(sel, t, d=0.4):
    return (f'    tl.fromTo("{sel}", {{ y: 50, opacity: 0, filter: "blur(10px)" }}, '
            f'{{ y: 0, opacity: 1, filter: "blur(0px)", duration: {d}, ease: "expo.out" }}, {fmt(t)});')


def out(sel, t, d=0.18):
    return (f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(8px)", scale: 0.96, duration: {d}, '
            f'ease: "power2.in" }}, {fmt(t)});')


def counter(sel, t, to, d=0.7, comma=False):
    f = 'Math.round(o.v).toLocaleString("en-US")' if comma else 'Math.round(o.v)'
    return (f'    (function () {{ const el = document.querySelector("{sel}"); const o = {{ v: 0 }};\n'
            f'      tl.fromTo(o, {{ v: 0 }}, {{ v: {to}, duration: {d}, ease: "power2.out", '
            f'onUpdate: () => {{ el.textContent = {f}; }} }}, {fmt(t)}); }})();')


SPARK = ('<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C22 13 27 18 40 20 '
         'C27 22 22 27 20 40 C18 27 13 22 0 20 C13 18 18 13 20 0Z" fill="{c}"/></svg>')

scenes = {}

# ---------------------------------------------------------------- labels (feature name over the frame)
lab_body, lab_js = [], []
for i, (sid, s, d, src, rate, aud, label, note) in enumerate(SHOTS):
    if not label:
        continue
    # merge consecutive shots with the same label into one pill
    if i and SHOTS[i - 1][6] == label:
        continue
    e = s + d
    j = i + 1
    while j < len(SHOTS) and SHOTS[j][6] == label:
        e = SHOTS[j][1] + SHOTS[j][2]
        j += 1
    lid = f"lb-{i}"
    cls = "yellow" if label == "Cuba Demo Percuma" else "purple"
    st = 0.0 if s == 0 else s + 0.05          # the hook's label is on screen at frame 0
    lab_body.append(clip(lid, st, e - st, f'<div class="pill {cls} lab" id="{lid}c">{label}</div>', "row", "top:300px"))
    lab_js += ([] if s == 0 else [pop_in(f"#{lid}c", st, 0.35, 0.7)]) + [out(f"#{lid}c", e - 0.2, 0.15)]
scenes["labels"] = scene("labels", END_START, """
    .lab { font-size: 44px; padding: 12px 34px; border: 5px solid #fff; box-shadow: 0 8px 20px rgba(91,44,160,.3); }
""", "\n".join(lab_body), "\n".join(lab_js))

# ---------------------------------------------------------------- wipes across the gameplay frame
wp_body, wp_js = [], []
for i, t in enumerate(WIPES):
    wid = f"wp-{i}"
    wp_body.append(clip(wid, t - 0.2, 0.4, f'<div class="wipe" id="{wid}c"></div>', "win", "", "data-layout-ignore"))
    wp_js.append(f'    tl.fromTo("#{wid}c", {{ x: -1300, skewX: -12 }}, {{ x: 1300, skewX: -12, duration: 0.4, ease: "power2.inOut" }}, {fmt(t - 0.2)});')
scenes["wipes"] = scene("wipes", END_START, f"""
    .win {{ left: {FX}px; top: {FY}px; width: {FW}px; height: {FH}px; border-radius: 48px; overflow: hidden; }}
    .wipe {{ position: absolute; top: -100px; left: -150px; width: 1200px; height: {FH + 200}px;
             background: linear-gradient(90deg, #7B3FE4 0%, #FF5FA2 50%, #FFD23F 100%); }}
""", "\n".join(wp_body), "\n".join(wp_js))

# ---------------------------------------------------------------- stats: 379 / 30 / satu platform
T = lambda v: v + OFF
scenes["stats"] = scene("stats", 6.9, f"""
    .tint {{ left: {FX}px; top: {FY}px; width: {FW}px; height: {FH}px; border-radius: 48px;
             background: linear-gradient(180deg, rgba(42,20,80,.62), rgba(123,63,228,.55)); }}
    .stat {{ position: absolute; left: 0; width: 1080px; display: flex; flex-direction: column; align-items: center; }}
    .num {{ font-size: 230px; line-height: .9; font-weight: 900; color: #FFD23F;
            -webkit-text-stroke: 12px #2A1450; paint-order: stroke fill; }}
    .lab2 {{ font-size: 52px; padding: 12px 34px; margin-top: 14px; }}
""", "\n".join([
    clip("st-tint", 0.3, 6.6, "", "tint", "", "data-layout-ignore"),
    clip("st-a", T(6.86) - 6.4, 6.4 + 6.9 - T(6.86), '<div class="stat" id="st-ac" style="top:390px"><div class="num" id="st-n1">0</div><div class="pill yellow lab2">PERMAINAN PENDIDIKAN</div></div>', "", "inset:0"),
    clip("st-b", T(9.20) - 6.4, 6.4 + 6.9 - T(9.20), '<div class="stat" id="st-bc" style="top:740px"><div class="num" id="st-n2">0</div><div class="pill pink lab2" style="font-size:44px">DUNIA PEMBELAJARAN</div></div>', "", "inset:0"),
    clip("st-c", T(11.26) - 6.4, 6.4 + 6.9 - T(11.26), '<div class="pill purple lab2" id="st-cc" style="border:5px solid #fff;font-size:38px">SEMUA DALAM SATU PLATFORM</div>', "row", "top:1150px"),
]), "\n".join([
    '    tl.fromTo("#st-tint", { opacity: 0 }, { opacity: 1, duration: 0.35, ease: "power2.out" }, 0.3);',
    pop_in("#st-ac", T(6.86) - 6.4), counter("#st-n1", T(6.86) - 6.4, 379, 0.8),
    pop_in("#st-bc", T(9.20) - 6.4), counter("#st-n2", T(9.20) - 6.4, 30, 0.6),
    pop_in("#st-cc", T(11.26) - 6.4, 0.35, 0.7),
    out("#st-ac, #st-bc, #st-cc", 6.7, 0.18),
    '    tl.to("#st-tint", { opacity: 0, duration: 0.2, ease: "power2.in" }, 6.7);',
]))

# ---------------------------------------------------------------- media chips + worksheet stat
scenes["features"] = scene("features", 29.16 - 22.6, f"""
    .chips {{ top: 1235px; gap: 14px; }}
    .chip {{ font-size: 44px; padding: 10px 26px; border: 4px solid #fff; }}
    .tint {{ left: {FX}px; top: {FY}px; width: {FW}px; height: {FH}px; border-radius: 48px;
             background: linear-gradient(180deg, rgba(42,20,80,.6), rgba(123,63,228,.5)); }}
    .stat {{ position: absolute; left: 0; width: 1080px; top: 470px; display: flex; flex-direction: column; align-items: center; }}
    .num {{ font-size: 170px; line-height: .9; font-weight: 900; color: #FFD23F; -webkit-text-stroke: 12px #2A1450; paint-order: stroke fill; }}
    .lab2 {{ font-size: 52px; padding: 12px 34px; margin-top: 14px; }}
""", "\n".join([
    clip("ft-chips", T(23.02) - 22.6, 26.4 - T(23.02),
         '<div class="pill pink chip" id="ft-c1">Lagu</div><div class="pill purple chip" id="ft-c2">Video</div>'
         '<div class="pill yellow chip" id="ft-c3">Buku cerita</div>', "row chips"),
    clip("ft-tint", T(26.48) - 22.6, 29.16 - T(26.48), "", "tint", "", "data-layout-ignore"),
    clip("ft-stat", T(26.48) - 22.6, 29.16 - T(26.48),
         '<div class="stat" id="ft-sc"><div class="num"><span id="ft-n">0</span>+</div>'
         '<div class="pill yellow lab2">LEMBARAN KERJA</div><div class="pill purple lab2" id="ft-print">BOLEH DICETAK</div></div>', "", "inset:0"),
]), "\n".join([
    pop_in("#ft-c1", T(23.02) - 22.6, 0.3, 0.5), pop_in("#ft-c2", T(24.36) - 22.6, 0.3, 0.5),
    pop_in("#ft-c3", T(25.04) - 22.6, 0.3, 0.5),
    out("#ft-c1, #ft-c2, #ft-c3", 26.4 - 22.6 - 0.17, 0.15),
    '    tl.fromTo("#ft-tint", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, ' + fmt(T(26.48) - 22.6) + ');',
    pop_in("#ft-sc", T(26.48) - 22.6), counter("#ft-n", T(26.48) - 22.6, 1000, 0.7, comma=True),
    pop_in("#ft-print", T(28.40) - 22.6, 0.3, 0.6),
    out("#ft-sc", 29.16 - 22.6 - 0.2, 0.15),
    '    tl.to("#ft-tint", { opacity: 0, duration: 0.15 }, ' + fmt(29.16 - 22.6 - 0.2) + ');',
]))

# ---------------------------------------------------------------- price (gameplay frame shrinks below)
PS = 32.92
scenes["price"] = scene("price", 39.96 - PS, """
    .best { top: 300px; }
    .best .pill { font-size: 50px; padding: 12px 36px; border: 5px solid #fff; }
    .price { top: 400px; flex-direction: column; align-items: center; }
    .rm { font-size: 150px; line-height: 1; font-weight: 900; color: #FFD23F; -webkit-text-stroke: 14px #2A1450; paint-order: stroke fill; }
    .sahaja { font-size: 64px; padding: 8px 34px; margin-top: -10px; transform-origin: 50% 50%; }
    .terms { top: 760px; flex-direction: column; align-items: center; gap: 18px; }
    .term { font-size: 54px; padding: 16px 40px; }
""", "\n".join([
    clip("pr-best", 0.05, 39.96 - PS - 0.05, '<div class="pill pink" id="pr-bc">Paling best!</div>', "row best"),
    clip("pr-price", T(33.94) - PS, 39.96 - T(33.94), '<div id="pr-pc" style="display:flex;flex-direction:column;align-items:center">'
         '<div class="rm">RM39.90</div><div class="pill purple sahaja" id="pr-sh">SAHAJA!</div></div>', "row price"),
    clip("pr-t1", T(36.26) - PS, 39.96 - T(36.26), '<div class="card term" id="pr-t1c">BAYAR SEKALI</div>', "row", "top:740px"),
    clip("pr-t2", T(38.00) - PS, 39.96 - T(38.00), '<div class="card term" id="pr-t2c" style="font-size:40px;padding:16px 28px">TIADA LANGGANAN BULANAN</div>', "row", "top:870px"),
]), "\n".join([
    rise_in("#pr-bc", 0.05, 0.35),
    pop_in("#pr-pc", T(33.94) - PS, 0.45, 0.4, "back.out(2)"),
    '    tl.fromTo("#pr-sh", { scale: 1.8, rotation: -8, opacity: 0 }, { scale: 1, rotation: -4, opacity: 1, duration: 0.3, ease: "back.out(2.4)" }, ' + fmt(T(34.82) - PS) + ');',
    pop_in("#pr-t1c", T(36.26) - PS, 0.35, 0.6),
    pop_in("#pr-t2c", T(38.00) - PS, 0.35, 0.6),
    out("#pr-bc, #pr-pc, #pr-t1c, #pr-t2c", 39.96 - PS - 0.22, 0.18),
]))

# ---------------------------------------------------------------- demo URL over the start menu
DS = 39.96
scenes["demo"] = scene("demo", END_START - DS, """
    .url { font-size: 62px; padding: 14px 40px; border: 6px solid #fff; }
""", "\n".join([
    clip("dm-url", T(41.26) - DS, END_START - T(41.26), '<div class="pill purple url" id="dm-uc">celikkids.net</div>', "row", "top:1190px"),
]), "\n".join([
    pop_in("#dm-uc", T(41.26) - DS, 0.4, 0.5, "back.out(2.2)"),
    out("#dm-uc", END_START - DS - 0.2, 0.15),
]))

# ---------------------------------------------------------------- end card
ES = END_START
ED = TOTAL - ES
spark_els = []
for i, (x, y, s, c, t) in enumerate([(150, 420, 60, "#FFD23F", 0.5), (880, 330, 46, "#FF5FA2", 0.7),
                                     (150, 760, 40, "#7B3FE4", 1.6), (900, 690, 58, "#FFD23F", 1.8),
                                     (130, 1290, 44, "#FF5FA2", 3.2), (900, 1250, 40, "#7B3FE4", 3.4)]):
    spark_els.append((f"ec-sp{i}", x, y, s, c, t))
scenes["endcard"] = scene("endcard", ED, """
    .owl { left: 420px; top: 230px; width: 240px; height: 240px; border-radius: 50%; overflow: hidden;
           border: 10px solid #fff; box-shadow: 0 16px 40px rgba(91,44,160,.3); }
    .owl img { width: 100%; height: 100%; object-fit: cover; }
    .logo { top: 500px; }
    .logo img { width: 620px; border-radius: 34px; box-shadow: 0 16px 36px rgba(91,44,160,.28); }
    .rm { top: 700px; font-size: 78px; font-weight: 900; color: #FFD23F; -webkit-text-stroke: 10px #2A1450; paint-order: stroke fill; }
    .terms { top: 815px; flex-direction: column; align-items: center; gap: 4px; }
    .terms div { font-size: 46px; font-weight: 900; color: #2A1450; }
    .terms .t2 { font-size: 38px; color: #7B3FE4; }
    .demo { top: 975px; }
    .demo .pill { font-size: 48px; padding: 14px 36px; border: 6px solid #fff; box-shadow: 0 10px 0 #D9A400; }
    .url { top: 1115px; }
    .url .pill { font-size: 66px; padding: 16px 44px; border: 7px solid #fff; box-shadow: 0 12px 0 #4B1FA0, 0 24px 50px rgba(91,44,160,.35); }
    .sp { width: 60px; height: 60px; }
""", "\n".join([
    clip("ec-owl", 0.1, ED - 0.1, '<img id="ec-owli" src="assets/img/cikgu-celik.png" alt="Cikgu Celik" style="display:block">', "owl"),
    clip("ec-logo", 0.25, ED - 0.25, '<img id="ec-logoi" src="assets/img/logo-app.png" alt="Celik Kids">', "row logo"),
    clip("ec-rm", T(43.42) - ES, ED - (T(43.42) - ES), '<div id="ec-rmc">RM39.90 SAHAJA!</div>', "row rm"),
    clip("ec-terms", T(44.2) - ES, ED - (T(44.2) - ES), '<div id="ec-tc" style="display:flex;flex-direction:column;align-items:center">'
         '<div>BAYAR SEKALI</div><div class="t2">TIADA LANGGANAN BULANAN</div></div>', "row terms"),
    clip("ec-demo", T(45.0) - ES, ED - (T(45.0) - ES), '<div class="pill yellow" id="ec-dc">CUBA DEMO PERCUMA</div>', "row demo"),
    clip("ec-url", T(45.6) - ES, ED - (T(45.6) - ES), '<div class="pill purple" id="ec-uc">celikkids.net</div>', "row url"),
    *[clip(i, t, ED - t, SPARK.format(c=c), "sp", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
      for i, x, y, s, c, t in spark_els],
]), "\n".join([
    pop_in("#ec-owli", 0.1, 0.5, 0.4, "back.out(1.6)"),
    pop_in("#ec-logoi", 0.25, 0.5, 0.5, "back.out(1.8)"),
    pop_in("#ec-rmc", T(43.42) - ES, 0.4, 0.5, "back.out(2)"),
    rise_in("#ec-tc", T(44.2) - ES, 0.4),
    pop_in("#ec-dc", T(45.0) - ES, 0.35, 0.6),
    '    tl.fromTo("#ec-uc", { scale: 1.6, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.4, ease: "back.out(2.2)" }, ' + fmt(T(45.6) - ES) + ');',
    *[(f'    tl.fromTo("#{i}", {{ scale: 0, rotation: -40, opacity: 0 }}, {{ scale: 1, rotation: 0, opacity: 1, '
       f'duration: 0.35, ease: "back.out(2)" }}, {fmt(t)});\n'
       f'    tl.to("#{i}", {{ scale: 0.55, opacity: 0.55, duration: 0.25, ease: "power2.in" }}, {fmt(t + 0.6)});')
      for i, x, y, s, c, t in spark_els],
]))

# ---------------------------------------------------------------- captions
def cap_html(text, hl):
    """Wrap highlighted words. '@Phrase' marks a brand phrase drawn on a purple chip."""
    brand = [h[1:] for h in hl if h.startswith("@")]
    words = [h for h in hl if not h.startswith("@")]
    if brand:
        b = brand[0]
        pre, post = text.split(b, 1)
        return (pre + f'<span class="brand">{b}</span>' + post).strip()
    out_ = []
    for w in text.split(" "):
        out_.append(f'<span class="hl">{w}</span>' if w in words else w)
    return " ".join(out_)


groups = []
for i, (text, s, e, hl) in enumerate(CAPTIONS):
    start = 0.0 if i == 0 else s + OFF - 0.05
    nxt = CAPTIONS[i + 1][1] + OFF - 0.05 if i + 1 < len(CAPTIONS) else TOTAL
    end = min(e + OFF + 0.3, nxt)
    groups.append((f"cp-{i:02d}", text, round(start, 3), round(end, 3), hl))

scenes["captions"] = scene("captions", TOTAL, """
    .cap { position: absolute; left: 60px; width: 960px; top: 1398px; display: flex; justify-content: center;
           text-align: center; }
    .cap > div { font-size: 66px; line-height: 1.12; font-weight: 900; color: #fff;
                 -webkit-text-stroke: 11px #2A1450; paint-order: stroke fill;
                 text-shadow: 0 6px 0 rgba(42,20,80,.45); }
    .hl { color: #FFD23F; }
    .brand { color: #fff; background: #7B3FE4; border-radius: 18px; padding: 0 16px; -webkit-text-stroke: 0;
             text-shadow: none; box-shadow: 0 6px 0 #4B1FA0; }
""", "\n".join(clip(g, s, e - s, f'<div id="{g}t">{cap_html(t, hl)}</div>', "cap") for g, t, s, e, hl in groups),
    "\n".join(
        # the first line is already on screen at frame 0 (thumbnail + hook), the rest pop in on their word
        ('' if s == 0 else
         f'    tl.fromTo("#{g}t", {{ scale: 0.88, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.16, ease: "back.out(2)" }}, {fmt(s)});\n')
        + f'    tl.to("#{g}t", {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, {fmt(e - 0.08)});'
        for g, t, s, e, hl in groups))

# ================================================================== index.html
SCENE_HOSTS = [  # id, start, dur, z, kind
    ("wipes", 0, END_START, 12, "graphics"), ("labels", 0, END_START, 14, "graphics"),
    ("stats", 6.4, 6.9, 13, "graphics"), ("features", 22.6, 29.16 - 22.6, 13, "graphics"),
    ("price", 32.92, 39.96 - 32.92, 13, "graphics"), ("demo", 39.96, END_START - 39.96, 13, "graphics"),
    ("endcard", END_START, TOTAL - END_START, 13, "graphics"), ("captions", 0, TOTAL, 20, "captions"),
]

videos = []
for sid, s, d, src, rate, aud, label, note in SHOTS:
    r = f' data-playback-rate="{rate}"' if rate != 1.0 else ""
    a = "muted"
    videos.append(f'          <!-- {note} | src {src:.2f}-{src + d * rate:.2f} -->\n'
                  f'          <video id="{sid}" class="clip" src="assets/footage/gameplay.mp4" {a} playsinline '
                  f'data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{r} data-track-index="0"></video>')

music_lane = {"version": 1, "lanes": [{"target": "volume", "points": [
    {"t": 0, "v": MUSIC_LEVEL}, {"t": 47.3, "v": MUSIC_LEVEL}, {"t": 47.9, "v": 0.26},
    {"t": 49.4, "v": 0.26}, {"t": TOTAL, "v": 0.0}]}]}
music_vol = MASTER
audio = [
    f'      <!-- Official narration (supplied ElevenLabs MP3), untouched apart from +4 dB gain -->\n'
    f'      <audio id="vo" src="assets/audio/voiceover.mp3" data-start="{OFF}" data-duration="47.386" '
    f'data-volume="{round(VO_GAIN * MASTER, 3)}" data-track-index="1"></audio>',
    f'      <!-- Celik Kids theme song (from the app) as the music bed at ~10 % -->\n'
    f'      <audio id="music" src="assets/audio/theme-song.m4a" data-start="0" data-duration="{TOTAL}" '
    f'data-media-start="16.4" data-volume="{music_vol}" data-fade-in="0.3" data-track-index="2" '
    f'data-automation="{json.dumps(music_lane).replace(chr(34), "&quot;")}"></audio>',
]
for sid, s, d, src, rate, aud, label, note in SHOTS:
    if aud:
        r = f' data-playback-rate="{rate}"' if rate != 1.0 else ""
        audio.append(f'      <audio id="ga-{sid[2:]}" src="assets/audio/gameplay-audio.m4a" data-start="{fmt(s)}" '
                     f'data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{r} data-volume="{round(GAMEPLAY_LEVEL * MASTER, 3)}" '
                     f'data-fade-in="0.08" data-fade-out="0.12" data-track-index="5"></audio>')
lane = {}
for i, (t, f, vol) in enumerate(SFX):
    st = max(0.0, t + 0.033 - PEAK[f])
    # second lane only where two effects overlap
    tr = 3
    if lane.get(3, -1) > st:
        tr = 4
    lane[tr] = st + SFX_DUR[f]
    audio.append(f'      <audio id="sfx-{i + 1:02d}" src="assets/sfx/{f}.mp3" data-start="{fmt(st)}" '
                 f'data-duration="{fmt(SFX_DUR[f])}" data-volume="{round(vol * MASTER, 3)}" data-track-index="{tr}"></audio>')

hosts = [f'      <div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" '
         f'data-start="{fmt(s)}" data-duration="{fmt(d)}" data-track-index="{6 if kind == "graphics" else 7}" '
         f'data-track-kind="{kind}" data-width="{W}" data-height="{H}" style="z-index:{z}"></div>'
         for sid, s, d, z, kind in SCENE_HOSTS]

punch_js = []
for t, a, b, o, d, e in PUNCH:
    if e == "none":
        punch_js.append(f'      tl.set("#gp", {{ scale: {b}, transformOrigin: "{o}" }}, {fmt(t)});')
    else:
        punch_js.append(f'      tl.fromTo("#gp", {{ scale: {a}, transformOrigin: "{o}" }}, {{ scale: {b}, duration: {d}, '
                        f'ease: "{e}", immediateRender: false }}, {fmt(t)});')

bg_sparks = [(70, 120, 34, "#FFD23F", 0.0), (980, 170, 28, "#FF5FA2", 0.0), (40, 1180, 30, "#7B3FE4", 0.0),
             (1010, 960, 36, "#FFD23F", 0.0), (60, 1720, 30, "#FF5FA2", 0.0), (1000, 1760, 34, "#7B3FE4", 0.0)]
bg_spark_html = "\n".join(
    f'      <div class="bgsp" id="bgsp{i}" style="left:{x}px;top:{y}px;width:{s}px;height:{s}px">{SPARK.format(c=c)}</div>'
    for i, (x, y, s, c, t) in enumerate(bg_sparks))
# a gentle twinkle on the background sparkles at each section change (not a loop)
twinkle_js = "\n".join(
    f'      tl.fromTo("#bgsp{i}", {{ scale: 0.6, opacity: 0.5 }}, {{ scale: 1, opacity: 1, duration: 0.5, ease: "back.out(2)", immediateRender: false }}, {fmt(t + 0.05 * i)});'
    for t in [0.0, 6.4, 13.3, 20.8, 29.16, 32.92, 39.96] for i in range(len(bg_sparks)))

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- Celik Kids Official Promo V1. Generated by tools/build.py: edit the tables there and re-run. -->
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #F6ECFF; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #bg {{ position: absolute; inset: 0; z-index: 0; overflow: hidden;
             background: linear-gradient(165deg, #FDE4F2 0%, #EEE3FF 42%, #E9E6FF 58%, #FFF2C4 100%); }}
      #bg .blob {{ position: absolute; border-radius: 50%; }}
      #bg .dots {{ position: absolute; inset: 0; opacity: .35;
                   background-image: radial-gradient(#C9B2F5 2.5px, transparent 2.6px); background-size: 44px 44px; }}
      .bgsp {{ position: absolute; }}
      #brand {{ position: absolute; left: 0; width: {W}px; top: 96px; display: flex; justify-content: center; z-index: 11; }}
      #brand img {{ height: 118px; border-radius: 26px; box-shadow: 0 10px 24px rgba(91,44,160,.25); }}
      #frame {{ position: absolute; left: {FX}px; top: {FY}px; width: {FW}px; height: {FH}px; z-index: 10;
                border-radius: 54px; padding: 0; overflow: hidden; background: #fff;
                box-shadow: 0 0 0 10px #fff, 0 0 0 16px #7B3FE4, 0 30px 70px rgba(91,44,160,.35); }}
      #gp {{ position: absolute; inset: 0; }}
      #gp video {{ position: absolute; left: 0; top: {VID_TOP}px; width: {FW}px; height: {VID_H}px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}"
         data-width="{W}" data-height="{H}">
      <div id="bg" data-layout-ignore>
        <div class="blob" style="left:-220px;top:-160px;width:640px;height:640px;background:radial-gradient(circle,#FFB8DD 0%,rgba(255,184,221,0) 70%)"></div>
        <div class="blob" style="left:560px;top:520px;width:760px;height:760px;background:radial-gradient(circle,#CDB4FF 0%,rgba(205,180,255,0) 70%)"></div>
        <div class="blob" style="left:-200px;top:1300px;width:820px;height:820px;background:radial-gradient(circle,#FFE38A 0%,rgba(255,227,138,0) 70%)"></div>
        <div class="dots"></div>
{bg_spark_html}
      </div>
      <div id="brand"><img id="brand-logo" src="assets/img/logo-app.png" alt="Celik Kids" /></div>
      <div id="frame" data-layout-allow-overflow>
        <div id="gp">
{chr(10).join(videos)}
        </div>
      </div>
{chr(10).join(audio)}
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      // intro: brand + frame land
{chr(10).join(punch_js)}
      // price: the gameplay frame steps back so the offer can lead, then returns for the demo
      tl.to("#frame", {{ scale: 0.38, y: 362, rotation: -4, duration: 0.7, ease: "power3.inOut" }}, 32.92);
      tl.to("#frame", {{ scale: 1, y: 0, rotation: 0, duration: 0.6, ease: "power3.inOut" }}, 39.76);
      // end card: frame and top logo leave, end card takes the stage
      tl.to("#frame", {{ scale: 0.35, y: 700, opacity: 0, duration: 0.5, ease: "power3.in" }}, {fmt(END_START - 0.15)});
      tl.to("#brand-logo", {{ y: -40, opacity: 0, duration: 0.35, ease: "power3.in" }}, {fmt(END_START - 0.15)});
{twinkle_js}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

os.makedirs(os.path.join(P, "compositions"), exist_ok=True)
open(os.path.join(P, "index.html"), "w").write(index)
for sid, html in scenes.items():
    open(os.path.join(P, "compositions", f"{sid}.html"), "w").write(html)

# ================================================================== SRT + EDL
def ts(x):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


with open(os.path.join(P, "CelikKids_Promo_Subtitles.srt"), "w") as f:
    for n, (g, t, s, e, hl) in enumerate(groups, 1):
        f.write(f"{n}\n{ts(s)} --> {ts(e)}\n{t}\n\n")

with open(os.path.join(P, "EDL.md"), "w") as f:
    f.write("| Film (s) | Dur | Source (s) | Speed | Label | Shot |\n|---|---|---|---|---|---|\n")
    for sid, s, d, src, rate, aud, label, note in SHOTS:
        f.write(f"| {s:.2f} | {d:.2f} | {src:.2f}–{src + d * rate:.2f} | {rate}x | {label or '—'} | {note} |\n")
    f.write(f"| {END_START:.2f} | {TOTAL - END_START:.2f} | — | — | End card | Logo, RM39.90, demo, celikkids.net |\n")

print(f"built {len(SHOTS)} shots, {len(groups)} caption groups, {len(SFX)} sfx, {len(scenes)} scenes; total {TOTAL}s")
