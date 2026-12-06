#!/usr/bin/env python3
"""Celik Kids — Premium School Holiday Promo 2026 — composition generator.

Writes index.html, compositions/*.html and the MARKETING text deliverables
(voice-over script with timings, subtitles .srt) from the tables below.

    python3 tools/build.py        then   tools/render.sh export

No narration audio was supplied for this script, so the captions carry the
narration on screen and MARKETING/CelikKids_SchoolHoliday_Voiceover.txt holds the
script with the timings a recorded voice-over should follow.
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
MK = os.path.join(P, "MARKETING")
W, H = 1080, 1920
TOTAL = 49.0

SRC_W, SRC_H = 1640, 2360
TOP_CUT, BOT_CUT = 100, 300        # status bar + URL bar / AssistiveTouch, in source px
FG = "assets/footage/game.mp4"
BLUR = "assets/footage/game-blur.mp4"

# brand palette (pastel, from the brief)
GOLD, SKY, LAV, MINT, PINK, INK = "#FFC83D", "#5EC8FF", "#B79CFF", "#5EE0B0", "#FF7EB6", "#2B1660"


def frame(k=1080 / SRC_W, fy=TOP_CUT, cy=330, cx=820):
    """Footage placement on the canvas: k = canvas px per source px; source (cx, fy) lands at (540, cy)."""
    return {"k": k, "left": round(540 - cx * k, 1), "top": round(cy - fy * k, 1), "w": round(SRC_W * k, 1),
            "h": round(SRC_H * k, 1), "ct": round(TOP_CUT * k, 1), "cb": round(BOT_CUT * k, 1)}


WIDE = frame()
HOOKF = frame(cy=470)

# ------------------------------------------------------------------ fullscreen shots
# id, start, dur, src_in, rate, framing, note
SHOTS = [
    ("f-h1",    0.0, 1.0, 236.40, 1.0, HOOKF, "Hook: football Correct!"),
    ("f-h2",    1.0, 1.0, 142.20, 1.0, HOOKF, "Hook: Word Search Super!"),
    ("f-h3",    2.0, 1.0,  39.40, 1.0, HOOKF, "Hook: Living or Not, Well done!"),
    ("f-h4",    3.0, 1.0, 342.00, 1.0, HOOKF, "Hook: Order to 100, Correct!"),
    ("f-live", 10.0, 2.3,  38.60, 1.0, WIDE,  "Science: Living or Not -> Well done!"),
    ("f-recy", 12.3, 2.3,  66.20, 1.0, WIDE,  "Recycling: which bin -> Awesome!"),
    ("f-word", 14.6, 2.4, 123.90, 1.0, WIDE,  "Word Search -> Well done!"),
    ("f-line", 17.0, 2.4, 180.60, 1.0, WIDE,  "Number Line -> Amazing"),
    ("f-ball", 19.4, 5.2, 234.80, 1.0, WIDE,  "Kick the Answer: Correct! Goal! Champion!"),
    ("f-count",24.6, 1.3, 269.40, 1.0, WIDE,  "Count by colour -> Correct"),
    ("f-sub",  25.9, 1.1, 284.60, 1.0, WIDE,  "Let's Subtract -> Well done!"),
]
# celebration bursts at the app's own success moments (film time)
CELEBRATE = [(0.25, 540, 820), (1.2, 540, 820), (2.2, 540, 820), (3.2, 540, 820),
             (11.0, 540, 760), (13.55, 540, 760), (15.7, 540, 700), (18.9, 540, 760),
             (21.4, 540, 900), (24.75, 540, 760), (26.3, 540, 760)]
PUNCH = [  # camera on the foreground: (time, from, to, origin, dur, ease)
    (0.0, 1.08, 1.0, "540px 900px", 0.45, "expo.out"), (1.0, 1.08, 1.0, "540px 900px", 0.45, "expo.out"),
    (2.0, 1.08, 1.0, "540px 900px", 0.45, "expo.out"), (3.0, 1.08, 1.0, "540px 900px", 0.45, "expo.out"),
    (10.0, 1.08, 1.0, "540px 700px", 0.5, "expo.out"), (12.3, 1.08, 1.0, "540px 700px", 0.5, "expo.out"),
    (14.6, 1.08, 1.0, "540px 800px", 0.5, "expo.out"), (15.6, 1.0, 1.06, "540px 800px", 0.4, "power2.out"),
    (17.0, 1.08, 1.0, "540px 700px", 0.5, "expo.out"),
    (19.4, 1.0, 1.0, "540px 880px", 0.01, "none"),
    (19.6, 1.0, 1.16, "540px 900px", 1.2, "power2.inOut"),     # football: move in on the goals
    (23.6, 1.16, 1.0, "540px 900px", 0.8, "power2.inOut"),
    (24.6, 1.08, 1.0, "540px 700px", 0.4, "expo.out"), (25.9, 1.08, 1.0, "540px 700px", 0.4, "expo.out"),
]
SWIPES = [4.0, 10.0, 17.0, 27.0, 34.0, 40.0]

HEADLINES = [  # text, start, end, highlight words
    ("Terokai dunia ilmu!", 10.12, 13.7, ["ilmu!"]),
    ("Belajar sambil bermain", 13.85, 16.9, ["bermain"]),
    ("Matematik jadi lebih menyeronokkan!", 17.12, 26.88, ["menyeronokkan!"]),
]

# narration script shown as captions (no voice-over supplied)
CAPTIONS = [
    ("Cuti sekolah dah bermula!", 0.0, 1.95, ["bermula!"]),
    ("Jom jadikan masa lapang anak", 2.0, 3.4, []),
    ("lebih bermanfaat bersama Celik Kids!", 3.4, 5.2, ["@Celik Kids!"]),
    ("Dengan 379 permainan pendidikan interaktif,", 5.2, 7.0, ["379"]),
    ("30 dunia pembelajaran", 7.0, 8.4, ["30"]),
    ("dan lebih seribu lembaran kerja,", 8.4, 10.0, ["seribu"]),
    ("anak boleh belajar sambil bermain", 10.05, 12.6, ["bermain"]),
    ("dengan cara yang menyeronokkan.", 12.6, 15.0, ["menyeronokkan."]),
    ("Daripada bahasa, matematik", 17.2, 21.0, ["bahasa,", "matematik"]),
    ("sehinggalah sains,", 21.0, 24.0, ["sains,"]),
    ("semuanya boleh diterokai", 27.2, 30.4, ["diterokai"]),
    ("dalam satu platform.", 30.4, 33.8, ["satu", "platform."]),
    ("Mak ayah juga boleh menyertai", 34.2, 35.8, []),
    ("program affiliate secara percuma", 35.8, 37.4, ["percuma"]),
    ("dan berpeluang menerima komisen", 37.4, 38.7, ["komisen"]),
    ("daripada jualan yang layak.", 38.7, 40.0, []),
    ("Semuanya hanya", 40.2, 41.0, []),
    ("tiga puluh sembilan ringgit sembilan puluh sen.", 41.0, 43.2, ["RM39.90"]),
    ("Bayar sekali sahaja,", 43.2, 44.6, ["sekali"]),
    ("tanpa langganan bulanan.", 44.6, 46.0, ["bulanan."]),
    ("Jom cuba demo percuma sekarang", 46.0, 47.5, ["demo", "percuma"]),
    ("di celikkids.net!", 47.5, 49.0, ["@celikkids.net!"]),
]
SCRIPT = """Cuti sekolah dah bermula! Jom jadikan masa lapang anak lebih bermanfaat bersama Celik Kids!

Dengan 379 permainan pendidikan interaktif, 30 dunia pembelajaran dan lebih seribu lembaran kerja, anak boleh belajar sambil bermain dengan cara yang menyeronokkan.

Daripada bahasa, matematik sehinggalah sains, semuanya boleh diterokai dalam satu platform.

Mak ayah juga boleh menyertai program affiliate secara percuma dan berpeluang menerima komisen daripada jualan yang layak.

Semuanya hanya tiga puluh sembilan ringgit sembilan puluh sen. Bayar sekali sahaja, tanpa langganan bulanan.

Jom cuba demo percuma sekarang di celikkids.net!"""

# ------------------------------------------------------------------ sound
PEAK = {"whoosh": 0.162, "whoosh-short": 0.162, "pop": 0.12, "click-soft": 0.073, "sparkle": 0.027,
        "chime": 0.418, "impact-bass-1": 0.073}
SFX_DUR = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.37, "sparkle": 1.8,
           "chime": 2.5, "impact-bass-1": 2.12}
SFX = [(1.0, "whoosh-short", 0.22), (2.0, "whoosh-short", 0.22), (3.0, "whoosh-short", 0.22),
       (4.0, "whoosh", 0.3), (4.5, "pop", 0.3), (6.95, "pop", 0.3),
       (10.0, "whoosh", 0.28), (11.0, "sparkle", 0.22), (13.55, "sparkle", 0.22), (15.7, "sparkle", 0.22),
       (17.0, "whoosh", 0.28), (21.4, "sparkle", 0.3), (27.0, "whoosh", 0.28),
       (27.7, "pop", 0.26), (29.2, "pop", 0.26), (30.7, "pop", 0.26), (32.2, "pop", 0.26),
       (34.0, "whoosh", 0.3), (35.3, "pop", 0.3), (36.9, "click-soft", 0.35),
       (40.0, "whoosh", 0.3), (40.75, "impact-bass-1", 0.36), (44.15, "chime", 0.34), (44.2, "sparkle", 0.26)]
MUSIC_SRC = 44.75     # Celik Kids theme song (Malay), from "kita semua anak bestari" into the chorus
MUSIC_LEVEL = 0.55
GAME_VOICE = [  # app's own praise voice, lightly: (film start, src start, dur, level)
    (17.25, 180.85, 2.15, 0.55),      # "Right! Amazing!"
    (21.05, 236.75, 3.5, 0.6),        # "Correct! Goal! Goal! Goal! Champion!"
]


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


# ================================================================== shared CSS / helpers
BASE_CSS = f"""
    #root {{ position: absolute; inset: 0; font-family: 'Nunito', sans-serif; color: {INK}; }}
    .clip {{ position: absolute; }}
    .row {{ position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; text-align: center; }}
    .w {{ display: inline-block; }}
    .pill {{ border-radius: 999px; font-weight: 900; white-space: nowrap; }}
    .gloss {{ position: relative; overflow: hidden; }}
    .gloss::after {{ content: ""; position: absolute; left: 8%; right: 8%; top: 6%; height: 38%; border-radius: 999px;
                    background: linear-gradient(180deg, rgba(255,255,255,.55), rgba(255,255,255,0)); }}
    .g-gold {{ background: linear-gradient(180deg, #FFE27A, {GOLD} 60%, #F2A900); color: {INK}; box-shadow: 0 8px 0 #C77F00, 0 16px 34px rgba(43,22,96,.28); }}
    .g-sky {{ background: linear-gradient(180deg, #4CB8F5, #1E8FD8 60%, #1673B5); color: #fff; text-shadow: 0 2px 0 rgba(10,40,90,.35); box-shadow: 0 8px 0 #1E78B5, 0 16px 34px rgba(43,22,96,.28); }}
    .g-lav {{ background: linear-gradient(180deg, #9C7DFF, #7A52EE 55%, #5E33D6); color: #fff; text-shadow: 0 2px 0 rgba(30,10,80,.35); box-shadow: 0 8px 0 #6040C8, 0 16px 34px rgba(43,22,96,.28); }}
    .g-mint {{ background: linear-gradient(180deg, #A6F3D6, {MINT} 60%, #22B985); color: {INK}; box-shadow: 0 8px 0 #12906A, 0 16px 34px rgba(43,22,96,.28); }}
    .g-pink {{ background: linear-gradient(180deg, #FF6FAE, #E83E8C 60%, #C42A72); color: #fff; text-shadow: 0 2px 0 rgba(90,10,50,.35); box-shadow: 0 8px 0 #B82C6C, 0 16px 34px rgba(43,22,96,.28); }}
    .t3d {{ font-weight: 900; color: #fff; -webkit-text-stroke: 12px {INK}; paint-order: stroke fill;
            text-shadow: 0 4px 0 {INK}, 0 8px 0 {INK}, 0 12px 0 {INK}, 0 18px 24px rgba(43,22,96,.45); }}
    .t3d.gold {{ color: {GOLD}; }}
    .device {{ position: absolute; background: #1A1233; box-shadow: 0 0 0 4px #3A2D66, 0 40px 90px rgba(30,10,70,.45), 0 0 70px rgba(255,200,61,.25); }}
    .device .screen {{ position: absolute; overflow: hidden; background: #fff; }}
    .device .screen video {{ position: absolute; }}
    .device .cam {{ position: absolute; background: #0B0716; border-radius: 99px; }}
"""

SPARK = ('<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C22 13 27 18 40 20 '
         'C27 22 22 27 20 40 C18 27 13 22 0 20 C13 18 18 13 20 0Z" fill="{c}"/></svg>')
STAR = ('<svg viewBox="0 0 100 100" width="100%" height="100%"><defs><linearGradient id="sg{i}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#FFF3A8"/><stop offset=".6" stop-color="#FFC83D"/><stop offset="1" stop-color="#F09A00"/></linearGradient></defs>'
        '<path d="M50 4 L62 36 L96 37 L69 58 L79 92 L50 72 L21 92 L31 58 L4 37 L38 36Z" fill="url(#sg{i})" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>'
        '<ellipse cx="42" cy="36" rx="9" ry="5" fill="rgba(255,255,255,.7)"/></svg>')
COIN = ('<svg viewBox="0 0 100 100" width="100%" height="100%"><defs><radialGradient id="cg{i}" cx=".35" cy=".3" r=".8">'
        '<stop offset="0" stop-color="#FFF6C2"/><stop offset=".55" stop-color="#FFC83D"/><stop offset="1" stop-color="#D98A00"/></radialGradient></defs>'
        '<circle cx="50" cy="50" r="44" fill="url(#cg{i})" stroke="#fff" stroke-width="5"/><circle cx="50" cy="50" r="31" fill="none" stroke="#F2A900" stroke-width="4"/>'
        '<text x="50" y="62" text-anchor="middle" font-family="Nunito" font-weight="900" font-size="34" fill="#9A5B00">RM</text></svg>')


def scene(sid, dur, css, body, js):
    return f"""<template>
  <style>{BASE_CSS}{css}
  </style>
  <div id="root" data-composition-id="{sid}" data-width="{W}" data-height="{H}" data-duration="{fmt(dur)}">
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


def pop_in(sel, t, d=0.4, s0=0.5, ease="back.out(1.9)"):
    return (f'    tl.fromTo("{sel}", {{ scale: {s0}, opacity: 0, filter: "blur(8px)" }}, '
            f'{{ scale: 1, opacity: 1, filter: "blur(0px)", duration: {d}, ease: "{ease}" }}, {fmt(t)});')


def out(sel, t, d=0.18):
    return f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(8px)", scale: 0.95, duration: {d}, ease: "power2.in" }}, {fmt(t)});'


def words(prefix, text, hl=()):
    return " ".join(f'<span class="w{" hl" if w in hl else ""}" id="{prefix}{j}">{w}</span>' for j, w in enumerate(text.split(" ")))


def words_in(prefix, t, n, gap=0.08):
    return "\n".join(f'    tl.fromTo("#{prefix}{j}", {{ y: 46, opacity: 0, rotation: -6, scale: 0.8 }}, '
                     f'{{ y: 0, opacity: 1, rotation: 0, scale: 1, duration: 0.42, ease: "back.out(2.2)" }}, {fmt(t + j * gap)});'
                     for j in range(n))


def counter(sel, t, to, d=0.9, dec=0, prefix=""):
    f = f'"{prefix}" + o.v.toFixed({dec})' if dec else f'"{prefix}" + Math.round(o.v).toLocaleString("en-US")'
    return (f'    (function () {{ const el = document.querySelector("{sel}"); const o = {{ v: 0 }};\n'
            f'      tl.fromTo(o, {{ v: 0 }}, {{ v: {to}, duration: {d}, ease: "power2.out", onUpdate: () => {{ el.textContent = {f}; }} }}, {fmt(t)}); }})();')


def device_video(vid, start, dur, media_start, rate, sw, sh, cx_frac=0.5, cy_frac=None):
    """<video> cover-filling a device screen, Safari/status bar and bottom strip cropped."""
    DEV_TOP = 160                      # browser chrome is taller on the library pages
    vis_h = SRC_H - DEV_TOP - BOT_CUT
    k = max(sw / SRC_W, sh / vis_h)
    vw, vh = SRC_W * k, SRC_H * k
    left = sw / 2 - cx_frac * vw
    top = -DEV_TOP * k if cy_frac is None else sh / 2 - cy_frac * vh
    r = f' data-playback-rate="{rate}"' if rate != 1 else ""
    return (f'<video id="{vid}" class="clip" src="{FG}" muted playsinline data-start="{fmt(start)}" data-duration="{fmt(dur)}" '
            f'data-media-start="{fmt(media_start)}"{r} data-track-index="1" '
            f'style="left:{left:.1f}px;top:{top:.1f}px;width:{vw:.1f}px;height:{vh:.1f}px"></video>')


def tablet(id_, x, y, sw, sh, inner):
    b = 22
    return (f'<div class="device" id="{id_}" style="left:{x}px;top:{y}px;width:{sw + 2 * b}px;height:{sh + 2 * b}px;border-radius:48px">'
            f'<div class="cam" style="left:{(sw + 2 * b) / 2 - 5}px;top:8px;width:10px;height:10px"></div>'
            f'<div class="screen" style="left:{b}px;top:{b}px;width:{sw}px;height:{sh}px;border-radius:28px">{inner}</div></div>')


def phone(id_, x, y, sw, sh, inner):
    b = 15
    return (f'<div class="device" id="{id_}" style="left:{x}px;top:{y}px;width:{sw + 2 * b}px;height:{sh + 2 * b}px;border-radius:60px">'
            f'<div class="screen" style="left:{b}px;top:{b}px;width:{sw}px;height:{sh}px;border-radius:46px">{inner}</div>'
            f'<div class="cam" style="left:{(sw + 2 * b) / 2 - 50}px;top:{b + 12}px;width:100px;height:28px"></div></div>')


def confetti(prefix, t, n, cx, cy, spread=800, seed=1):
    rnd = random.Random(seed)
    cols = [GOLD, SKY, LAV, MINT, PINK, "#FFFFFF"]
    els, js = [], []
    for i in range(n):
        pid = f"{prefix}{i}"
        w, h = rnd.choice([(16, 9), (11, 11), (18, 7)])
        els.append(f'<div id="{pid}" style="position:absolute;left:{cx}px;top:{cy}px;width:{w}px;height:{h}px;'
                   f'border-radius:{"50%" if w == h else "3px"};background:{rnd.choice(cols)}"></div>')
        dx, up, fall, rot = rnd.uniform(-spread / 2, spread / 2), rnd.uniform(180, 420), rnd.uniform(280, 560), rnd.uniform(-560, 560)
        d1, d2 = rnd.uniform(0.3, 0.42), rnd.uniform(0.85, 1.2)
        js.append(f'    tl.fromTo("#{pid}", {{ x: 0, y: 0, rotation: 0, opacity: 1 }}, {{ keyframes: ['
                  f'{{ x: {dx * .6:.0f}, y: {-up:.0f}, rotation: {rot * .4:.0f}, opacity: 1, duration: {d1:.2f}, ease: "power2.out" }}, '
                  f'{{ x: {dx:.0f}, y: {fall - up:.0f}, rotation: {rot:.0f}, opacity: 0, duration: {d2:.2f}, ease: "power1.in" }}] }}, {fmt(t)});')
    return "".join(els), "\n".join(js)


scenes = {}

# ================================================================== HOOK text (0-4)
scenes["hook"] = scene("hook", 4.0, f"""
    #hk-scr {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(94,200,255,.15) 0%, rgba(183,156,255,.55) 40%, rgba(255,126,182,.55) 70%, rgba(255,200,61,.3) 100%); }}
    .l1 {{ top: 650px; font-size: 118px; line-height: 1; }}
    .l2 {{ top: 790px; font-size: 118px; line-height: 1; }}
    #hk-q {{ top: 960px; }}
    #hk-q .pill {{ font-size: 54px; padding: 18px 44px; }}
    .sp {{ position: absolute; }}
""", "\n".join([
    clip("hk-s", 0, 4.0, '<div id="hk-scr"></div>', "", "inset:0", "data-layout-ignore"),
    clip("hk-a", 0, 3.82, f'<div class="t3d" id="hk-l1">{words("ha", "CUTI SEKOLAH")}</div>', "row l1"),
    clip("hk-b", 0, 3.82, f'<div class="t3d gold" id="hk-l2">{words("hb", "DAH BERMULA!")}</div>', "row l2"),
    clip("hk-q", 1.55, 2.27, '<div class="pill g-pink gloss" id="hk-qc">Anak dah ada aktiviti?</div>', "row"),
    *[clip(f"hk-st{i}", 0, 4.0, STAR.format(i=i), "sp", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
      for i, (x, y, s) in enumerate([(90, 560, 110), (880, 600, 90), (150, 1100, 80), (860, 1120, 100)])],
]), "\n".join([
    # frame 0 already shows the hook line; each word then bounces once
    *[f'    tl.fromTo("#ha{j}", {{ y: 0, scale: 1 }}, {{ keyframes: [{{ y: -24, scale: 1.1, duration: 0.14, ease: "power2.out" }}, '
      f'{{ y: 0, scale: 1, duration: 0.26, ease: "back.out(3)" }}], immediateRender: false }}, {0.1 + j * 0.12:.2f});' for j in range(2)],
    *[f'    tl.fromTo("#hb{j}", {{ y: 0, scale: 1 }}, {{ keyframes: [{{ y: -24, scale: 1.1, duration: 0.14, ease: "power2.out" }}, '
      f'{{ y: 0, scale: 1, duration: 0.26, ease: "back.out(3)" }}], immediateRender: false }}, {0.4 + j * 0.12:.2f});' for j in range(2)],
    '    tl.fromTo("#hk-qc", { scale: 0.3, opacity: 0, rotation: -8 }, { scale: 1, opacity: 1, rotation: -2, duration: 0.45, ease: "back.out(2.2)" }, 1.55);',
    *[f'    tl.fromTo("#hk-st{i}", {{ scale: 0.7, rotation: -20 }}, {{ scale: 1.08, rotation: 12, duration: 3.8, ease: "sine.inOut" }}, 0);' for i in range(4)],
    out("#hk-l1, #hk-l2, #hk-qc", 3.82, 0.16),
]))

# ================================================================== LIBRARY (4-10): tablet + counters
LS, LD = 4.0, 6.0
lw, lh = 640, 820
lib_vid = device_video("lb-v", 0, LD, 26.8, 1.0, lw, lh)
scenes["library"] = scene("library", LD, f"""
    #lb-bg {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 30%, #FFF6D0 0%, #FFE0F0 35%, #E4DAFF 65%, #C8E9FF 100%); }}
    #lb-ray {{ position: absolute; left: 540px; top: 1100px; width: 2000px; height: 2000px; margin: -1000px 0 0 -1000px; border-radius: 50%;
               background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.35) 0deg 7deg, rgba(255,255,255,0) 7deg 18deg); }}
    .cnt {{ position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; align-items: center; gap: 22px; }}
    .num {{ font-size: 132px; line-height: 1; }}
    .lab {{ font-size: 40px; padding: 14px 30px; }}
""", "\n".join([
    clip("lb-b", 0, LD, '<div id="lb-bg"></div><div id="lb-ray"></div>', "", "inset:0", "data-layout-ignore"),
    '    <div id="lb-dev" style="position:absolute;inset:0" data-layout-allow-overflow>' + tablet("lb-tab", (W - lw - 44) / 2, 610, lw, lh, lib_vid) + '</div>',
    clip("lb-c1", 0.45, LD - 0.45, '<div class="cnt" id="lb-c1c" style="top:300px"><div class="t3d gold num" id="lb-n1">0</div>'
         '<div class="pill g-sky gloss lab">PERMAINAN PENDIDIKAN</div></div>', "", "inset:0"),
    clip("lb-c2", 2.9, LD - 2.9, '<div class="cnt" id="lb-c2c" style="top:450px"><div class="t3d gold num" id="lb-n2">0</div>'
         '<div class="pill g-pink gloss lab">DUNIA PEMBELAJARAN</div></div>', "", "inset:0"),
]), "\n".join([
    '    tl.fromTo("#lb-ray", { rotation: 0 }, { rotation: 30, duration: 6, ease: "none" }, 0);',
    '    tl.fromTo("#lb-tab", { y: 900, rotationX: 30, transformPerspective: 2000 }, { y: 0, rotationX: 0, duration: 0.8, ease: "power3.out" }, 0);',
    '    tl.fromTo("#lb-tab", { rotationY: 0, transformPerspective: 2000 }, { rotationY: -8, duration: 5.0, ease: "sine.inOut", immediateRender: false }, 0.9);',
    pop_in("#lb-c1c", 0.45, 0.45), counter("#lb-n1", 0.45, 379, 1.0),
    pop_in("#lb-c2c", 2.9, 0.45), counter("#lb-n2", 2.9, 30, 0.7),
    '    tl.to("#lb-tab", { scale: 1.6, y: -200, opacity: 0, duration: 0.35, ease: "power3.in" }, 5.65);',
    out("#lb-c1c, #lb-c2c", 5.7, 0.2),
]))

# ================================================================== LANGUAGE + FEATURES (27-34): phone + chips
FS, FD = 27.0, 7.0
pw, ph = 390, 800
lang_vid = device_video("fe-v", 0, FD, 152.0, 1.0, pw, ph, cx_frac=0.5)
FEATS = [("Bahasa Melayu & English", "g-sky", 0.7), ("1,000+ Lembaran Kerja", "g-gold", 2.2),
         ("Lagu & Video Pendidikan", "g-pink", 3.7), ("Buku Cerita", "g-mint", 5.2)]
scenes["features"] = scene("features", FD, f"""
    #fe-bg {{ position: absolute; inset: 0; background: linear-gradient(160deg, #C8E9FF 0%, #E4DAFF 45%, #FFE0F0 80%, #FFF3C4 100%); }}
    .feat {{ display: flex; align-items: center; gap: 16px; font-size: 42px; font-weight: 900; line-height: 1.1; padding: 18px 30px 18px 18px; border-radius: 30px; }}
    .feat .ic {{ width: 54px; height: 54px; flex: none; }}
""", "\n".join([
    clip("fe-b", 0, FD, '<div id="fe-bg"></div>', "", "inset:0", "data-layout-ignore"),
    '    <div id="fe-dev" style="position:absolute;inset:0" data-layout-allow-overflow>' + phone("fe-ph", 70, 330, pw, ph, lang_vid) + '</div>',
    *[clip(f"fe-f{i}", t, FD - t, f'<div class="feat g-lav gloss {c}" id="fe-f{i}c"><span class="ic">{STAR.format(i=20 + i)}</span><span>{txt}</span></div>',
           "", f"left:490px;top:{380 + i * 175}px;width:560px", "")
      for i, (txt, c, t) in enumerate(FEATS)],
]), "\n".join([
    '    tl.fromTo("#fe-ph", { x: -600, rotation: -14 }, { x: 0, rotation: -4, duration: 0.65, ease: "power3.out" }, 0);',
    *[f'    tl.fromTo("#fe-f{i}c", {{ x: 420, opacity: 0, rotation: 6 }}, {{ x: 0, opacity: 1, rotation: 0, duration: 0.5, ease: "back.out(1.7)" }}, {fmt(t)});'
      for i, (txt, c, t) in enumerate(FEATS)],
    '    tl.to("#fe-ph", { x: -700, rotation: -16, duration: 0.35, ease: "power3.in" }, 6.65);',
    out(", ".join(f"#fe-f{i}c" for i in range(4)), 6.7, 0.2),
]))

# ================================================================== AFFILIATE (34-40)
AS, AD = 34.0, 6.0
aw, ah = 330, 680
aff_vid = device_video("af-v", 0, AD, 269.4, 1.0, aw, ah)
coins = "".join(clip(f"af-c{i}", 1.1 + i * 0.12, AD - 1.1 - i * 0.12, COIN.format(i=i), "", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
                for i, (x, y, s) in enumerate([(560, 860, 150), (760, 930, 120), (640, 1010, 100), (860, 830, 90)]))
scenes["affiliate"] = scene("affiliate", AD, f"""
    #af-bg {{ position: absolute; inset: 0; background: radial-gradient(circle at 70% 40%, #FFF3C4 0%, #FFE0F0 40%, #D9CCFF 100%); }}
    .big {{ position: absolute; left: 0; width: 1080px; text-align: center; line-height: 1.02; }}
    #af-l1 {{ top: 300px; font-size: 86px; }}
    #af-l2 {{ top: 410px; font-size: 66px; }}
    #af-p {{ top: 600px; }}
    #af-p .pill {{ font-size: 46px; padding: 16px 40px; }}
    #af-n {{ top: 705px; }}
    #af-n div {{ font-size: 36px; font-weight: 900; color: {INK}; background: #fff; padding: 12px 30px; border-radius: 999px;
                 box-shadow: 0 8px 0 rgba(43,22,96,.12), 0 14px 30px rgba(43,22,96,.18); }}
""", "\n".join([
    clip("af-b", 0, AD, '<div id="af-bg"></div>', "", "inset:0", "data-layout-ignore"),
    '    <div id="af-dev" style="position:absolute;inset:0" data-layout-allow-overflow>' + phone("af-ph", 90, 760, aw - 30, ah - 60, aff_vid.replace('id="af-v"', 'id="af-v"')) + '</div>',
    clip("af-a", 0.25, AD - 0.25, f'<div class="t3d" id="af-l1c">{words("aa", "ANAK BELAJAR")}</div>', "big", "", "").replace('class="clip big"', 'class="clip big" id-x=""'),
    clip("af-bb", 1.25, AD - 1.25, f'<div class="t3d gold" id="af-l2c">{words("ab", "MAK AYAH BOLEH JANA KOMISEN")}</div>', "big", "top:410px;font-size:66px"),
    clip("af-p", 2.85, AD - 2.85, '<div class="pill g-mint gloss" id="af-pc">Program Affiliate Percuma</div>', "row"),
    clip("af-n", 4.0, AD - 4.0, '<div id="af-nc">Komisen daripada jualan yang layak</div>', "row"),
    coins,
]).replace('id="af-a" class="clip big"', 'id="af-a" class="clip big" style="top:300px;font-size:86px"'), "\n".join([
    '    tl.fromTo("#af-ph", { y: 700, rotation: 10 }, { y: 0, rotation: 5, duration: 0.7, ease: "power3.out" }, 0.1);',
    words_in("aa", 0.25, 2, 0.12),
    words_in("ab", 1.25, 5, 0.09),
    '    tl.fromTo("#af-pc", { scale: 0.3, opacity: 0, rotation: -6 }, { scale: 1, opacity: 1, rotation: -2, duration: 0.45, ease: "back.out(2.2)" }, 2.85);',
    '    tl.fromTo("#af-nc", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, 4.0);',
    *[f'    tl.fromTo("#af-c{i}", {{ y: -260, rotation: -40, opacity: 0 }}, {{ y: 0, rotation: 0, opacity: 1, duration: 0.55, ease: "bounce.out" }}, {fmt(1.1 + i * 0.12)});' for i in range(4)],
    out("#af-l1c, #af-l2c, #af-pc, #af-nc", AD - 0.22, 0.18),
]))

# ================================================================== PRICING + CTA (40-49)
ES, ED = 40.0, TOTAL - 40.0
end_conf, end_conf_js = confetti("ec-cf", 4.2, 34, 540, 1060, 980, seed=31)
scenes["endcard"] = scene("endcard", ED, f"""
    #ec-bg {{ position: absolute; inset: 0; background: radial-gradient(circle at 50% 40%, #FFF6D0 0%, #FFE0F0 30%, #E4DAFF 60%, #A9DDFF 100%); }}
    #ec-ray {{ position: absolute; left: 540px; top: 640px; width: 2100px; height: 2100px; margin: -1050px 0 0 -1050px; border-radius: 50%;
               background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.4) 0deg 7deg, rgba(255,255,255,0) 7deg 18deg); }}
    #ec-logo {{ top: 110px; }}
    #ec-logo img {{ height: 132px; border-radius: 30px; box-shadow: 0 14px 32px rgba(43,22,96,.3); }}
    #ec-owl {{ left: 420px; top: 280px; width: 240px; height: 240px; border-radius: 50%; overflow: hidden; border: 10px solid #fff;
               box-shadow: 0 0 0 6px {GOLD}, 0 20px 50px rgba(43,22,96,.3); }}
    #ec-owl img {{ width: 100%; height: 100%; object-fit: cover; }}
    #ec-h {{ top: 560px; }}
    #ec-h .pill {{ font-size: 40px; padding: 8px 30px; }}
    #ec-rm {{ top: 615px; font-size: 150px; line-height: 1; }}
    #ec-t {{ top: 800px; gap: 14px; }}
    #ec-t .pill {{ font-size: 34px; padding: 12px 26px; }}
    #ec-btn {{ top: 895px; }}
    #ec-btn .pill {{ font-size: 50px; padding: 16px 50px; }}
    #ec-url {{ top: 1010px; }}
    #ec-url .pill {{ font-size: 88px; padding: 10px 56px; color: #fff; background: linear-gradient(180deg, #A68BFF, #7B4DF0 60%, #5B2FD0);
                     box-shadow: 0 10px 0 #3E1FA0, 0 0 0 7px #fff, 0 24px 60px rgba(43,22,96,.4), 0 0 70px rgba(255,200,61,.45); }}
    .sp {{ position: absolute; }}
""", "\n".join([
    clip("ec-b", 0, ED, '<div id="ec-bg"></div><div id="ec-ray"></div>', "", "inset:0", "data-layout-ignore"),
    clip("ec-l", 0.1, ED - 0.1, '<img id="ec-li" src="assets/img/logo-app.png" alt="Celik Kids">', "row", "", "").replace('id="ec-l" class="clip row"', 'id="ec-logo" class="clip row"'),
    clip("ec-o", 0.3, ED - 0.3, '<img id="ec-oi" src="assets/img/cikgu-celik.png" alt="Cikgu Celik">', "", "", "").replace('id="ec-o" class="clip "', 'id="ec-owl" class="clip "'),
    clip("ec-h", 0.55, ED - 0.55, '<div class="pill g-lav gloss" id="ec-hc">HANYA</div>', "row"),
    clip("ec-r", 0.7, ED - 0.7, '<div class="t3d gold" id="ec-rc">RM39.90</div>', "row", "top:615px;font-size:150px;line-height:1"),
    clip("ec-t", 1.75, ED - 1.75, '<div class="pill g-sky gloss" id="ec-t1">Bayar Sekali Sahaja</div>'
         '<div class="pill g-pink gloss" id="ec-t2">Tiada Langganan Bulanan</div>', "row"),
    clip("ec-btn", 3.2, ED - 3.2, '<div class="pill g-gold gloss" id="ec-bc">CUBA DEMO PERCUMA</div>', "row"),
    clip("ec-url", 4.1, ED - 4.1, '<div class="pill" id="ec-uc">celikkids.net</div>', "row"),
    clip("ec-cf", 4.2, 1.9, end_conf, "", "inset:0", "data-layout-ignore"),
    *[clip(f"ec-st{i}", t, ED - t, STAR.format(i=40 + i), "sp", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
      for i, (x, y, s, t) in enumerate([(250, 330, 80, 0.5), (760, 320, 70, 0.6), (110, 640, 90, 0.9), (880, 650, 80, 1.0)])],
]), "\n".join([
    '    tl.fromTo("#ec-ray", { rotation: 0 }, { rotation: 45, duration: ' + fmt(ED) + ', ease: "none" }, 0);',
    pop_in("#ec-li", 0.1, 0.5, 0.4),
    '    tl.fromTo("#ec-oi", { scale: 0.2, rotation: -30, opacity: 0 }, { scale: 1, rotation: 0, opacity: 1, duration: 0.6, ease: "back.out(1.8)" }, 0.3);',
    pop_in("#ec-hc", 0.55, 0.35, 0.5),
    '    tl.fromTo("#ec-rc", { scale: 2.2, opacity: 0, rotation: -8 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.5, ease: "back.out(2.4)" }, 0.7);',
    counter("#ec-rc", 0.7, 39.90, 0.6, dec=2, prefix="RM"),
    pop_in("#ec-t1", 1.75, 0.35, 0.5), pop_in("#ec-t2", 2.55, 0.35, 0.5),
    '    tl.fromTo("#ec-bc", { y: 40, opacity: 0, scale: 0.8 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)" }, 3.2);',
    '    tl.fromTo("#ec-uc", { scale: 1.8, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: "back.out(2.2)" }, 4.1);',
    end_conf_js,
    *[f'    tl.fromTo("#ec-st{i}", {{ scale: 0, rotation: -60 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.4)" }}, {fmt(t)});'
      for i, (x, y, s, t) in enumerate([(250, 330, 80, 0.5), (760, 320, 70, 0.6), (110, 640, 90, 0.9), (880, 650, 80, 1.0)])],
]))

# ================================================================== FX over the fullscreen part (0-27)
fx_body, fx_js = [], []
for i, (text, s, e, hl) in enumerate(HEADLINES):
    n = len(text.split(" "))
    fs_ = 56 if len(text) <= 24 else 46
    fx_body.append(clip(f"hl{i}", s, e - s, f'<div class="head g-lav gloss pill" id="hl{i}c" style="font-size:{fs_}px">{words(f"hl{i}w", text, hl)}</div>', "row", "top:300px"))
    fx_js.append(f'    tl.fromTo("#hl{i}c", {{ scale: 0.7, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.35, ease: "back.out(2)" }}, {fmt(s)});')
    fx_js.append(words_in(f"hl{i}w", s + 0.05, n, 0.07))
    fx_js.append(out(f"#hl{i}c", e - 0.18, 0.16))
for n, (t, cx, cy) in enumerate(CELEBRATE):
    el, js = confetti(f"cf{n}-", t, 22, cx, cy, 760, 100 + n)
    burst = "".join(f'<div class="ray" id="br{n}-{j}" style="transform:rotate({j * 30}deg)"></div>' for j in range(12))
    fx_body.append(clip(f"cf{n}", t, 1.6, f'<div class="burst" style="left:{cx - 160}px;top:{cy - 160}px">{burst}</div>' + el, "", "inset:0", "data-layout-ignore"))
    fx_js.append(js)
    fx_js.append(f'    tl.fromTo("#cf{n} .burst", {{ scale: 0.2, opacity: 1 }}, {{ scale: 1.5, opacity: 0, duration: 0.7, ease: "power2.out" }}, {fmt(t)});')
for i, t in enumerate(SWIPES):
    if t >= 27.0:
        continue
    fx_body.append(clip(f"sw{i}", t - 0.25, 0.5, f'<div class="swipe" id="sw{i}c"></div>', "", "inset:0", "data-layout-ignore"))
    fx_js.append(f'    tl.fromTo("#sw{i}c", {{ x: -1900, skewX: -14 }}, {{ x: 1900, skewX: -14, duration: 0.5, ease: "power2.inOut" }}, {fmt(t - 0.25)});')
if False: fx_body.append(clip("kick", 19.6, 4.9, '<div class="pill g-gold gloss" id="kickc" style="font-size:40px;padding:12px 30px">⚽&#xFE0E; Kick the Answer</div>'.replace("⚽&#xFE0E; ", ""), "row", "top:420px"))

scenes["fx"] = scene("fx", 27.0, f"""
    .head {{ color: #fff; padding: 14px 38px; white-space: nowrap; box-shadow: 0 8px 0 #6040C8, 0 0 0 5px rgba(255,255,255,.95), 0 18px 40px rgba(43,22,96,.35); }}
    .head .hl {{ color: {GOLD}; -webkit-text-stroke: 5px {INK}; paint-order: stroke fill; }}
    .burst {{ position: absolute; width: 320px; height: 320px; }}
    .ray {{ position: absolute; left: 154px; top: 0; width: 12px; height: 160px; border-radius: 12px; transform-origin: 6px 160px;
            background: linear-gradient(180deg, rgba(255,200,61,0), {GOLD}); }}
    .swipe {{ position: absolute; top: -200px; left: -400px; width: 1800px; height: 2400px;
              background: linear-gradient(90deg, rgba(183,156,255,0) 0%, {LAV} 18%, {PINK} 40%, {GOLD} 62%, {SKY} 82%, rgba(94,200,255,0) 100%); }}
""", "\n".join(fx_body), "\n".join(fx_js))

# ================================================================== CAPTIONS (safe zone: bottom edge at y 1240)
def cap_html(text, hl):
    brand = [h[1:] for h in hl if h.startswith("@")]
    wds = [h for h in hl if not h.startswith("@")]
    if brand:
        pre, post = text.split(brand[0], 1)
        return (pre + f'<span class="brand">{brand[0]}</span>' + post).strip()
    return " ".join(f'<span class="hl">{w}</span>' if w in wds else w for w in text.split(" "))


groups = []
for i, (text, s, e, hl) in enumerate(CAPTIONS):
    groups.append((f"cp-{i:02d}", text, s, e, hl))
scenes["captions"] = scene("captions", TOTAL, f"""
    .cap {{ position: absolute; left: 90px; width: 900px; bottom: 680px; display: flex; justify-content: center; text-align: center; }}
    .cap > div {{ font-size: 54px; line-height: 1.14; font-weight: 900; color: #fff; -webkit-text-stroke: 10px {INK}; paint-order: stroke fill;
                 text-shadow: 0 6px 0 rgba(43,22,96,.55), 0 0 22px rgba(43,22,96,.35); }}
    .hl {{ color: {GOLD}; }}
    .brand {{ color: #fff; background: linear-gradient(180deg, #A68BFF, #7B4DF0); border-radius: 18px; padding: 0 16px; -webkit-text-stroke: 0;
              text-shadow: none; box-shadow: 0 6px 0 #3E1FA0; }}
""", "\n".join(clip(g, s, e - s, f'<div id="{g}t">{cap_html(t, hl)}</div>', "cap") for g, t, s, e, hl in groups),
    "\n".join(('' if s == 0 else f'    tl.fromTo("#{g}t", {{ y: 18, opacity: 0, scale: 0.94 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.2, ease: "back.out(2)" }}, {fmt(s)});\n')
              + f'    tl.to("#{g}t", {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, {fmt(e - 0.1)});'
              for g, t, s, e, hl in groups))

# ================================================================== index.html
fg, bg, audio = [], [], []
for sid, s, d, src, rate, fr, note in SHOTS:
    r = f' data-playback-rate="{rate}"' if rate != 1 else ""
    common = f'muted playsinline data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{r}'
    fg.append(f'          <!-- {note} -->\n          <video id="{sid}" class="clip" src="{FG}" {common} data-track-index="0" '
              f'style="left:{fr["left"]}px;top:{fr["top"]}px;width:{fr["w"]}px;height:{fr["h"]}px;'
              f'clip-path:inset({fr["ct"]}px 0 {fr["cb"]}px 0 round 40px)"></video>')
    bg.append(f'          <video id="b{sid}" class="clip" src="{BLUR}" {common} data-track-index="1"></video>')

duck = [(0, MUSIC_LEVEL)]
for s, src, d, lvl in GAME_VOICE:
    duck += [(s - 0.15, MUSIC_LEVEL), (s, 0.28), (s + d, 0.28), (s + d + 0.25, MUSIC_LEVEL)]
duck += [(TOTAL - 1.6, MUSIC_LEVEL), (TOTAL, 0.0)]
lane = {"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(t, 3), "v": v} for t, v in duck]}]}
audio.append(f'      <!-- Celik Kids theme song (Bahasa Melayu), the music bed -->\n'
             f'      <audio id="music" src="assets/audio/theme-song.m4a" data-start="0" data-duration="{fmt(TOTAL)}" data-media-start="{MUSIC_SRC}" '
             f'data-volume="1" data-fade-in="0.2" data-track-index="2" data-automation="{json.dumps(lane).replace(chr(34), "&quot;")}"></audio>')
for i, (s, src, d, lvl) in enumerate(GAME_VOICE):
    audio.append(f'      <audio id="gv{i}" src="assets/audio/game-audio.m4a" data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}" '
                 f'data-volume="{lvl}" data-fade-in="0.05" data-fade-out="0.15" data-track-index="3"></audio>')
lanes = {}
for i, (t, f, vol) in enumerate(SFX):
    st = max(0.0, t + 0.033 - PEAK[f])
    tr = 4 if lanes.get(4, -1) <= st else 5
    lanes[tr] = st + SFX_DUR[f]
    audio.append(f'      <audio id="sfx-{i + 1:02d}" src="assets/sfx/{f}.mp3" data-start="{fmt(st)}" data-duration="{fmt(SFX_DUR[f])}" '
                 f'data-volume="{vol}" data-track-index="{tr}"></audio>')

HOSTS = [("hook", 0, 4.0, 12), ("library", 4.0, 6.0, 12), ("fx", 0, 27.0, 14), ("features", 27.0, 7.0, 12),
         ("affiliate", 34.0, 6.0, 12), ("endcard", 40.0, ED, 12), ("captions", 0, TOTAL, 30)]
hosts = [f'      <div id="{h}" data-composition-id="{h}" data-composition-src="compositions/{h}.html" data-start="{fmt(s)}" data-duration="{fmt(d)}" '
         f'data-track-index="{7 if h != "captions" else 8}" data-track-kind="{"captions" if h == "captions" else "graphics"}" '
         f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>' for h, s, d, z in HOSTS]

punch_js = []
for t, a, b, o, d, e in PUNCH:
    if e == "none":
        punch_js.append(f'      tl.set("#fscam", {{ scale: {b}, transformOrigin: "{o}" }}, {fmt(t)});')
    else:
        punch_js.append(f'      tl.fromTo("#fscam", {{ scale: {a}, transformOrigin: "{o}" }}, {{ scale: {b}, duration: {d}, ease: "{e}", immediateRender: false }}, {fmt(t)});')

rnd = random.Random(5)
layers = []
for li, (n, size, op, drift) in enumerate([(10, 20, .6, -90), (8, 30, .8, -200), (6, 44, .95, -360)]):
    stars = "".join(f'<div class="fs" style="left:{rnd.uniform(20, 1040):.0f}px;top:{rnd.uniform(40, 2300):.0f}px;width:{size}px;height:{size}px;opacity:{op}">'
                    f'{SPARK.format(c=rnd.choice([GOLD, "#FFFFFF", PINK, SKY, MINT]))}</div>' for _ in range(n))
    layers.append((f"stars{li}", stars, drift))

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- Celik Kids School Holiday Promo 2026. Generated by tools/build.py: edit the tables there and re-run. -->
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #E4DAFF; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #base {{ position: absolute; inset: 0; z-index: 0; background: linear-gradient(165deg, #C8E9FF 0%, #E4DAFF 45%, #FFE0F0 75%, #FFF3C4 100%); }}
      #bgcam {{ position: absolute; inset: 0; z-index: 1; overflow: hidden; }}
      #bgcam video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #tint {{ position: absolute; inset: 0; z-index: 2;
               background: linear-gradient(180deg, rgba(94,200,255,.35) 0%, rgba(183,156,255,.25) 35%, rgba(255,126,182,.22) 70%, rgba(255,200,61,.35) 100%); }}
      .layer {{ position: absolute; left: 0; top: 0; width: {W}px; height: 2400px; z-index: 3; }}
      .fs {{ position: absolute; filter: drop-shadow(0 0 8px rgba(255,255,255,.8)); }}
      #fscam {{ position: absolute; inset: 0; z-index: 4; overflow: hidden; }}
      #fscam video {{ position: absolute; filter: drop-shadow(0 18px 40px rgba(43,22,96,.3)); }}
      #brand {{ position: absolute; left: 0; width: {W}px; top: 120px; display: flex; justify-content: center; z-index: 15; }}
      #brand img {{ height: 104px; border-radius: 24px; box-shadow: 0 10px 26px rgba(43,22,96,.3); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}">
      <div id="base" data-layout-ignore></div>
      <div id="bgcam" data-layout-ignore>
{chr(10).join(bg)}
      </div>
      <div id="tint" data-layout-ignore></div>
{chr(10).join(f'      <div class="layer" id="{lid}" data-layout-ignore>{html}</div>' for lid, html, d in layers)}
      <div id="fscam" data-layout-allow-overflow>
{chr(10).join(fg)}
      </div>
      <div id="brand"><img id="brand-logo" src="assets/img/logo-app.png" alt="Celik Kids" /></div>
{chr(10).join(audio)}
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#brand-logo", {{ scale: 0.85 }}, {{ scale: 1, duration: 0.5, ease: "back.out(2)" }}, 0);
      tl.to("#brand-logo", {{ opacity: 0, duration: 0.2 }}, 26.8);
{chr(10).join(f'      tl.fromTo("#{lid}", {{ y: 0 }}, {{ y: {d}, duration: {fmt(TOTAL)}, ease: "none" }}, 0);' for lid, html, d in layers)}
{chr(10).join(punch_js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

os.makedirs(os.path.join(P, "compositions"), exist_ok=True)
os.makedirs(MK, exist_ok=True)
open(os.path.join(P, "index.html"), "w").write(index)
for sid, html in scenes.items():
    open(os.path.join(P, "compositions", f"{sid}.html"), "w").write(html)


def ts(x):
    ms = int(round(x * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


with open(os.path.join(MK, "CelikKids_SchoolHoliday_Subtitles.srt"), "w") as f:
    for n, (g, t, s, e, hl) in enumerate(groups, 1):
        f.write(f"{n}\n{ts(s)} --> {ts(e)}\n{t}\n\n")
with open(os.path.join(MK, "CelikKids_SchoolHoliday_Voiceover.txt"), "w") as f:
    f.write("CELIK KIDS — PROMOSI CUTI SEKOLAH 2026\nSkrip suara latar (Bahasa Melayu, suara wanita Malaysia)\n\n")
    f.write("Nota: tiada rakaman suara dibekalkan. Video ini memaparkan skrip sebagai sari kata.\n"
            "Untuk rakaman suara, ikut masa di bawah supaya sepadan dengan video (49 saat).\n\n")
    f.write("SKRIP PENUH\n-----------\n" + SCRIPT + "\n\n")
    f.write("MASA (ikut video)\n-----------------\n")
    for g, t, s, e, hl in groups:
        f.write(f"{ts(s)[3:8]}.{ts(s)[9]} – {ts(e)[3:8]}.{ts(e)[9]}   {t}\n")
with open(os.path.join(P, "EDL.md"), "w") as f:
    f.write("| Film (s) | Dur | Source (s) | Shot |\n|---|---|---|---|\n")
    for sid, s, d, src, rate, fr, note in SHOTS:
        f.write(f"| {s:.2f} | {d:.2f} | {src:.2f}–{src + d * rate:.2f} | {note} |\n")
    f.write("| 4.00 | 6.00 | 26.80– (tablet) | Game library, counters 379 / 30 |\n")
    f.write("| 27.00 | 7.00 | 152.00– (phone) | Language game collection + feature cards |\n")
    f.write("| 34.00 | 6.00 | 269.40– (phone) | Affiliate scene (designed, no dashboard footage) |\n")
    f.write("| 40.00 | 9.00 | — | Pricing + CTA |\n")
print(f"built {len(SHOTS)} shots, {len(groups)} captions, {len(scenes)} scenes; total {TOTAL}s")
