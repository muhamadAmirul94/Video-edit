#!/usr/bin/env python3
"""Celik Kids — Promo V2 (professional fullscreen) — composition generator.

Fullscreen only: no device mockups. The 1640x2360 recording is reframed per shot
(edge-to-edge "cover" where the content allows it, full-width with a blurred
gameplay extension where answers reach the screen edges) and the camera moves
between question and answers. Writes index.html, compositions/*.html,
MARKETING_V2/CelikKids_Promo_V2_Subtitles.srt and EDL.md.

    python3 tools/build.py     then     tools/render.sh export
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
MK = os.path.join(P, "MARKETING_V2")
W, H = 1080, 1920
TOTAL = 49.0
GAMES = 380                      # total games, as given for V2

SRC_W, SRC_H = 1640, 2360
TOP_CUT, BOT_CUT = 160, 300      # status/URL bar, AssistiveTouch strip (source px)
FG, BLUR = "assets/footage/game.mp4", "assets/footage/game-blur.mp4"
GOLD, SKY, LAV, MINT, PINK, ORANGE, INK = "#FFC83D", "#4FC3F7", "#9B7BFF", "#4FD8A4", "#FF6FAE", "#FF9F1C", "#24104F"


def frame(kind, fy=None, cx=820):
    """cover: fills 1080x1920 (k = 0.98), only decorative side margins crop.
       wide : full source width, top of the app at y 330, blurred extension below."""
    if kind == "cover":
        k = 1920 / (SRC_H - TOP_CUT - BOT_CUT)
        top = -TOP_CUT * k if fy is None else 960 - fy * k
    else:
        k = 0.74                      # full answers stay in frame; only decorative side margins crop
        top = 180 - TOP_CUT * k
    return {"k": k, "left": round(540 - cx * k, 1), "top": round(top, 1), "w": round(SRC_W * k, 1),
            "h": round(SRC_H * k, 1), "ct": round(TOP_CUT * k, 1), "cb": round(BOT_CUT * k, 1)}


COVER, WIDE = frame("cover"), frame("wide")

# id, start, dur, src, rate, framing, note
SHOTS = [
    # 0-4 hook montage: 8 success moments, 0.5 s each
    ("h1", 0.0, 0.5, 236.70, 1.0, WIDE, "Football: Correct!"),
    ("h2", 0.5, 0.5, 142.30, 1.0, WIDE, "Word Search: Super!"),
    ("h3", 1.0, 0.5, 67.30, 1.0, WIDE, "Recycling: Awesome!"),
    ("h4", 1.5, 0.5, 39.65, 1.0, WIDE, "Living or Not: Well done!"),
    ("h5", 2.0, 0.5, 332.45, 1.0, WIDE, "Order to 100: Great!"),
    ("h6", 2.5, 0.5, 270.15, 1.0, WIDE, "Count by colour: Correct"),
    ("h7", 3.0, 0.5, 182.35, 1.0, WIDE, "Number Line: Amazing"),
    ("h8", 3.5, 0.5, 285.0, 1.0, WIDE, "Subtract: Well done!"),
    # 4-10 the collection, edge to edge
    ("lib1", 4.0, 2.5, 4.3, 1.0, COVER, "Learning Games collection header + worlds"),
    ("lib2", 6.5, 3.5, 26.9, 1.6, COVER, "Scrolling the worlds"),
    # 10-17 explore
    ("live", 10.0, 2.3, 38.6, 1.0, WIDE, "Science: Living or Not -> Well done!"),
    ("recy", 12.3, 2.3, 66.2, 1.0, WIDE, "Recycling -> Awesome!"),
    ("word", 14.6, 2.4, 123.9, 1.0, WIDE, "Word Search -> Well done!"),
    # 17-27 maths
    ("line", 17.0, 2.4, 180.6, 1.0, WIDE, "Number Line -> Amazing"),
    ("ball", 19.4, 5.2, 234.0, 1.0, WIDE, "Kick the Answer: Correct! Goal! Champion!"),
    ("count", 24.6, 1.3, 269.4, 1.0, WIDE, "Count by colour -> Correct"),
    ("sub", 25.9, 1.1, 284.6, 1.0, WIDE, "Let's Subtract -> Well done!"),
    # 27-34 more to discover
    ("lang", 27.0, 3.0, 147.0, 0.95, COVER, "Literacy & language games"),
    ("lang2", 30.0, 4.0, 155.8, 1.0, COVER, "More game worlds"),
    # 34-40 affiliate over the home screen with Cikgu Celik
    ("home", 34.0, 6.0, 2.4, 0.25, COVER, "Home screen with Cikgu Celik (affiliate scene)"),
    # 40-49 pricing over the collection, blurred by the scene's glass panel
    ("end", 40.0, 9.0, 4.6, 0.3, COVER, "Collection under the pricing card"),
]
SPEED_RAMPS = {"lib2": [(0, 2.4), (1.4, 2.4), (2.2, 0.9), (3.5, 0.9)],
               "ball": [(0, 1.6), (0.7, 1.6), (1.1, 1.0), (5.2, 1.0)]}
# camera on the foreground (#fscam): (time, scale, origin, dur, ease); "set" snaps
CAM = [
    *[(t, 1.18, "540px 760px", 0.45, "set-from") for t in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]],
    (4.0, 1.12, "540px 400px", 0.01, "set"), (4.05, 1.0, "540px 400px", 1.6, "expo.out"),
    (6.5, 1.0, "540px 960px", 0.01, "set"),
    (10.0, 1.45, "540px 520px", 0.01, "set"), (10.6, 1.0, "540px 620px", 0.6, "power3.inOut"),
    (12.3, 1.45, "540px 520px", 0.01, "set"), (12.8, 1.0, "540px 620px", 0.6, "power3.inOut"),
    (14.6, 1.0, "540px 760px", 0.01, "set"), (15.4, 1.12, "540px 900px", 0.6, "power2.inOut"),
    (17.0, 1.45, "540px 470px", 0.01, "set"), (17.6, 1.0, "540px 620px", 0.6, "power3.inOut"),
    (19.4, 1.0, "540px 700px", 0.01, "set"), (19.5, 1.3, "540px 860px", 1.1, "power2.inOut"),
    (23.7, 1.0, "540px 760px", 0.7, "power3.inOut"),
    (24.6, 1.45, "540px 470px", 0.01, "set"), (25.0, 1.0, "540px 620px", 0.5, "power3.inOut"),
    (25.9, 1.45, "540px 470px", 0.01, "set"), (26.25, 1.0, "540px 620px", 0.45, "power3.inOut"),
    (27.0, 1.0, "540px 960px", 0.01, "set"),
    (30.0, 1.08, "540px 960px", 0.01, "set"), (30.05, 1.0, "540px 960px", 0.8, "expo.out"),
    (34.0, 1.0, "540px 700px", 0.01, "set"), (34.05, 1.1, "540px 700px", 5.9, "none-linear"),
    (40.0, 1.0, "540px 960px", 0.01, "set"),
]
CELEBRATE = [(t, 540, 760) for t in [0.15, 0.65, 1.15, 1.65, 2.15, 2.65, 3.15, 3.65]] + \
            [(11.0, 540, 720), (13.6, 540, 720), (15.7, 540, 760), (18.95, 540, 740),
             (21.4, 540, 900), (24.8, 540, 720), (26.3, 540, 720)]
SHAKE = [21.4]                     # the football goal lands with a camera kick
SWEEPS = [4.0, 10.0, 17.0, 27.0, 34.0, 40.0]

HEADLINES = [  # text, start, end, highlight, size
    ("TEROKAI DUNIA ILMU", 10.1, 13.5, ["ILMU"], 64),
    ("BELAJAR DENGAN LEBIH SERONOK", 13.65, 16.9, ["SERONOK"], 50),
    ("MATEMATIK TAK LAGI MEMBOSANKAN!", 17.1, 24.45, ["MEMBOSANKAN!"], 46),
    ("MAIN • FIKIR • BELAJAR", 24.6, 26.9, ["FIKIR"], 60),
]
FEATURES = [("Bahasa Melayu & English", SKY), ("1,000+ Lembaran Kerja", ORANGE), ("Lagu & Video Pendidikan", PINK),
            ("Koleksi Buku Cerita", MINT), ("Khas Untuk Umur 4–6 Tahun", LAV)]

CAPTIONS = [
    ("Cuti sekolah dah bermula!", 0.0, 1.95, ["bermula!"]),
    ("Jom jadikan masa lapang anak", 2.0, 3.4, []),
    ("lebih bermanfaat bersama Celik Kids!", 3.4, 5.2, ["@Celik Kids!"]),
    (f"Dengan {GAMES} permainan pendidikan interaktif,", 5.2, 7.0, [str(GAMES)]),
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
    ("tiga puluh sembilan ringgit sembilan puluh sen.", 41.0, 43.2, []),
    ("Bayar sekali sahaja,", 43.2, 44.6, ["sekali"]),
    ("tanpa langganan bulanan.", 44.6, 46.0, ["bulanan."]),
    ("Jom cuba demo percuma sekarang", 46.0, 47.5, ["demo", "percuma"]),
    ("di celikkids.net!", 47.5, 49.0, ["@celikkids.net!"]),
]

PEAK = {"whoosh": 0.162, "whoosh-short": 0.162, "pop": 0.12, "click-soft": 0.073, "sparkle": 0.027,
        "chime": 0.418, "impact-bass-1": 0.073}
SFX_DUR = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.37, "sparkle": 1.8,
           "chime": 2.5, "impact-bass-1": 2.12}
SFX = [(0.02, "impact-bass-1", 0.34), *[(t, "whoosh-short", 0.14) for t in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5]],
       (2.0, "pop", 0.26), (4.0, "whoosh", 0.3), (4.45, "pop", 0.28), (6.95, "pop", 0.28),
       (10.0, "whoosh", 0.28), (11.0, "sparkle", 0.22), (13.6, "sparkle", 0.22), (15.7, "sparkle", 0.22),
       (17.0, "whoosh", 0.28), (18.95, "sparkle", 0.2), (21.4, "impact-bass-1", 0.36), (24.6, "whoosh-short", 0.2),
       (27.0, "whoosh", 0.28), *[(27.45 + i * 1.0, "click-soft", 0.3) for i in range(5)],
       (34.0, "whoosh", 0.3), (36.85, "chime", 0.28),
       (40.0, "whoosh", 0.3), (40.7, "impact-bass-1", 0.38), (44.2, "sparkle", 0.3), (44.25, "chime", 0.32)]
MUSIC_SRC, MUSIC_LEVEL = 3.55, 0.6     # "Hai kawan-kawan, dah bersedia? ..." -> chorus lands at ~44.1 s
GAME_VOICE = [(17.25, 180.85, 2.15, 0.55), (21.05, 236.75, 3.5, 0.6)]


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


BASE_CSS = f"""
    #root {{ position: absolute; inset: 0; font-family: 'Nunito', sans-serif; color: {INK}; }}
    .clip {{ position: absolute; }}
    .row {{ position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; text-align: center; }}
    .w {{ display: inline-block; }}
    .t3d {{ font-weight: 900; color: #fff; -webkit-text-stroke: 12px {INK}; paint-order: stroke fill; letter-spacing: -1px;
            text-shadow: 0 3px 0 {INK}, 0 6px 0 {INK}, 0 9px 0 {INK}, 0 12px 0 {INK}, 0 22px 28px rgba(20,6,60,.5); }}
    .t3d.gold {{ color: {GOLD}; }}
    .t3d .hl {{ color: {GOLD}; }}
    .glass {{ background: linear-gradient(160deg, rgba(255,255,255,.88), rgba(255,255,255,.7)); border-radius: 36px;
              box-shadow: 0 0 0 4px rgba(255,255,255,.9), 0 24px 60px rgba(20,6,60,.3); }}
"""
SPARK = ('<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C22 13 27 18 40 20 '
         'C27 22 22 27 20 40 C18 27 13 22 0 20 C13 18 18 13 20 0Z" fill="{c}"/></svg>')
STAR = ('<svg viewBox="0 0 100 100" width="100%" height="100%"><defs><linearGradient id="sg{i}" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#FFF3A8"/><stop offset=".6" stop-color="#FFC83D"/><stop offset="1" stop-color="#F09A00"/></linearGradient></defs>'
        '<path d="M50 4 L62 36 L96 37 L69 58 L79 92 L50 72 L21 92 L31 58 L4 37 L38 36Z" fill="url(#sg{i})" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>'
        '<ellipse cx="42" cy="36" rx="9" ry="5" fill="rgba(255,255,255,.7)"/></svg>')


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


def words(prefix, text, hl=()):
    return " ".join(f'<span class="w{" hl" if w in hl else ""}" id="{prefix}{j}">{w}</span>' for j, w in enumerate(text.split(" ")))


def slam(prefix, t, n, gap=0.07):
    """3D kinetic: each word drops in large and slams to size."""
    return "\n".join(f'    tl.fromTo("#{prefix}{j}", {{ scale: 2.2, y: -60, opacity: 0, rotation: -8, filter: "blur(10px)" }}, '
                     f'{{ scale: 1, y: 0, opacity: 1, rotation: 0, filter: "blur(0px)", duration: 0.32, ease: "back.out(2.4)" }}, {fmt(t + j * gap)});'
                     for j in range(n))


def out(sel, t, d=0.18):
    return f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(10px)", scale: 0.92, duration: {d}, ease: "power2.in" }}, {fmt(t)});'


def counter(sel, t, to, d=1.0, dec=0, prefix=""):
    f = f'"{prefix}" + o.v.toFixed({dec})' if dec else f'"{prefix}" + Math.round(o.v).toLocaleString("en-US")'
    return (f'    (function () {{ const el = document.querySelector("{sel}"); const o = {{ v: 0 }};\n'
            f'      tl.fromTo(o, {{ v: 0 }}, {{ v: {to}, duration: {d}, ease: "power3.out", onUpdate: () => {{ el.textContent = {f}; }} }}, {fmt(t)}); }})();')


def confetti(prefix, t, n, cx, cy, spread=800, seed=1):
    rnd = random.Random(seed)
    cols = [GOLD, SKY, LAV, MINT, PINK, ORANGE, "#FFFFFF"]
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

# ================================================================== OPEN (0-4): montage headline
scenes["open"] = scene("open", 4.0, f"""
    #op-v {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 46%, rgba(36,16,79,.0) 30%, rgba(36,16,79,.5) 100%); }}
    #op-a {{ top: 690px; font-size: 104px; line-height: 1.02; flex-direction: column; align-items: center; }}
    #op-b {{ top: 1000px; }}
    #op-b div {{ font-size: 52px; font-weight: 900; color: {INK}; padding: 16px 40px; border-radius: 999px;
                 background: linear-gradient(180deg, #FFE27A, {GOLD} 60%, #F2A900); box-shadow: 0 8px 0 #C77F00, 0 0 0 6px #fff, 0 20px 44px rgba(20,6,60,.4); }}
    .sw {{ position: absolute; top: -200px; left: 0; width: 220px; height: 2400px;
           background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.7), rgba(255,255,255,0)); }}
""", "\n".join([
    clip("op-vc", 0, 4.0, '<div id="op-v"></div>', "", "inset:0", "data-layout-ignore"),
    clip("op-ac", 0, 3.82, f'<div id="op-a" class="row"><div class="t3d">{words("oa", "CUTI SEKOLAH")}</div>'
         f'<div class="t3d gold">{words("ob", "LEBIH BERMAKNA!")}</div></div>', "", "inset:0"),
    clip("op-bc", 1.95, 1.87, f'<div id="op-b" class="row"><div id="op-bi">JOM BELAJAR SAMBIL BERMAIN!</div></div>', "", "inset:0"),
    clip("op-sw", 0.6, 0.9, '<div class="sw" id="op-swi"></div>', "", "inset:0", "data-layout-ignore"),
]), "\n".join([
    # frame 0 already reads; each word then gets a beat-matched kick
    *[f'    tl.fromTo("#o{p}{j}", {{ scale: 1, y: 0 }}, {{ keyframes: [{{ scale: 1.14, y: -18, duration: 0.12, ease: "power2.out" }}, '
      f'{{ scale: 1, y: 0, duration: 0.25, ease: "back.out(3)" }}], immediateRender: false }}, {t:.2f});'
      for p, j, t in [("a", 0, 0.05), ("a", 1, 0.17), ("b", 0, 0.5), ("b", 1, 0.62)]],
    '    tl.fromTo("#op-swi", { x: -300, rotation: 18 }, { x: 1400, rotation: 18, duration: 0.8, ease: "power2.inOut" }, 0.6);',
    '    tl.fromTo("#op-bi", { scale: 0.2, opacity: 0, rotation: -10 }, { scale: 1, opacity: 1, rotation: -3, duration: 0.45, ease: "back.out(2.4)" }, 1.95);',
    out("#op-a, #op-bi", 3.82, 0.16),
]))

# ================================================================== COUNTERS (4-10) over the collection
scenes["counters"] = scene("counters", 6.0, f"""
    .cnt {{ position: absolute; left: 0; width: 1080px; display: flex; flex-direction: column; align-items: center; }}
    .num {{ font-size: 230px; line-height: .92; }}
    .lab {{ font-size: 46px; font-weight: 900; color: #fff; padding: 12px 34px; border-radius: 999px; margin-top: 10px;
            box-shadow: 0 8px 0 rgba(20,6,60,.35), 0 0 0 5px #fff, 0 18px 40px rgba(20,6,60,.35); }}
    #ct-shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(36,16,79,.5) 0%, rgba(36,16,79,.15) 40%, rgba(36,16,79,.15) 60%, rgba(36,16,79,.5) 100%); }}
""", "\n".join([
    clip("ct-s", 0.3, 5.7, '<div id="ct-shade" style="opacity:0"></div>', "", "inset:0", "data-layout-ignore"),
    clip("ct-a", 0.4, 5.6, f'<div class="cnt" id="ct-ac" style="top:330px"><div class="t3d gold num" id="ct-n1">0</div>'
         f'<div class="lab" style="background:linear-gradient(180deg,#5FD0FF,#1E8FD8)">PERMAINAN PENDIDIKAN</div></div>', "", "inset:0"),
    clip("ct-b", 2.9, 3.1, f'<div class="cnt" id="ct-bc" style="top:740px"><div class="t3d gold num" id="ct-n2">0</div>'
         f'<div class="lab" style="background:linear-gradient(180deg,#FF7EB6,#D8337E)">DUNIA PEMBELAJARAN</div></div>', "", "inset:0"),
]), "\n".join([
    '    tl.fromTo("#ct-shade", { opacity: 0 }, { opacity: 1, duration: 0.4 }, 0.3);',
    '    tl.fromTo("#ct-ac", { scale: 0.4, opacity: 0, y: 80 }, { scale: 1, opacity: 1, y: 0, duration: 0.55, ease: "back.out(1.9)" }, 0.4);',
    counter("#ct-n1", 0.4, GAMES, 1.2),
    '    tl.fromTo("#ct-bc", { scale: 0.4, opacity: 0, y: 80 }, { scale: 1, opacity: 1, y: 0, duration: 0.55, ease: "back.out(1.9)" }, 2.9);',
    counter("#ct-n2", 2.9, 30, 0.8),
    out("#ct-ac, #ct-bc", 5.78, 0.2),
    '    tl.to("#ct-shade", { opacity: 0, duration: 0.2 }, 5.8);',
]))

# ================================================================== FEATURES (27-34): labels slide over fullscreen gameplay
feat_body, feat_js = [], []
for i, (txt, c) in enumerate(FEATURES):
    t = 0.45 + i * 1.0
    feat_body.append(clip(f"ft{i}", t, 7.0 - t, f'<div class="feat" id="ft{i}c"><span class="ic">{STAR.format(i=i)}</span><span>{txt}</span></div>',
                          "", f"left:60px;top:{360 + i * 118}px", ""))
    feat_js.append(f'    tl.fromTo("#ft{i}c", {{ x: -700, opacity: 0, skewX: -12 }}, {{ x: 0, opacity: 1, skewX: 0, duration: 0.5, ease: "expo.out" }}, {fmt(t)});')
    feat_body[-1] = feat_body[-1].replace(f'id="ft{i}c"', f'id="ft{i}c" style="border-left: 14px solid {c}"')
feat_js.append(out(", ".join(f"#ft{i}c" for i in range(5)), 6.8, 0.18))
scenes["features"] = scene("features", 7.0, f"""
    .feat {{ display: flex; align-items: center; gap: 16px; font-size: 40px; font-weight: 900; color: {INK}; white-space: nowrap;
             padding: 12px 28px 12px 16px; border-radius: 24px; background: rgba(255,255,255,.93);
             box-shadow: 0 10px 0 rgba(20,6,60,.16), 0 18px 40px rgba(20,6,60,.3); }}
    .feat .ic {{ width: 52px; height: 52px; flex: none; }}
""", "\n".join(feat_body), "\n".join(feat_js))

# ================================================================== AFFILIATE (34-40)
scenes["affiliate"] = scene("affiliate", 6.0, f"""
    #af-shade {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(36,16,79,.82) 0%, rgba(60,24,110,.7) 50%, rgba(120,60,10,.55) 100%); }}
    #af-a {{ top: 330px; font-size: 92px; }}
    #af-b {{ top: 470px; font-size: 70px; line-height: 1.05; flex-direction: column; align-items: center; }}
    #af-c {{ top: 760px; }}
    #af-c div {{ position: relative; overflow: hidden; font-size: 52px; font-weight: 900; color: {INK}; padding: 18px 46px; border-radius: 999px;
                 background: linear-gradient(180deg, #FFE9A0, {GOLD} 55%, #E89B00); box-shadow: 0 9px 0 #A86A00, 0 0 0 6px #fff, 0 0 60px rgba(255,200,61,.7); }}
    #af-d {{ top: 900px; }}
    #af-d div {{ font-size: 38px; font-weight: 800; color: #FFF6DC; padding: 10px 30px; border-radius: 999px; border: 3px solid rgba(255,200,61,.8);
                 background: rgba(36,16,79,.55); }}
    .shine {{ position: absolute; top: -30px; left: -140px; width: 100px; height: 200px;
              background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.9), rgba(255,255,255,0)); }}
    .gs {{ position: absolute; }}
""", "\n".join([
    clip("af-s", 0, 6.0, '<div id="af-shade"></div>', "", "inset:0", "data-layout-ignore"),
    clip("af-ac", 0.25, 5.75, f'<div id="af-a" class="row"><div class="t3d">{words("aa", "ANAK MENIMBA ILMU", ("ILMU",))}</div></div>', "", "inset:0"),
    clip("af-bc", 1.2, 4.8, f'<div id="af-b" class="row"><div class="t3d gold">{words("ab", "MAK AYAH BERPELUANG")}</div>'
         f'<div class="t3d gold">{words("ac", "JANA KOMISEN")}</div></div>', "", "inset:0"),
    clip("af-cc", 2.8, 3.2, '<div id="af-c" class="row"><div id="af-ci">DAFTAR AFFILIATE PERCUMA<span class="shine" id="af-sh"></span></div></div>', "", "inset:0"),
    clip("af-dc", 3.9, 2.1, '<div id="af-d" class="row"><div id="af-di">Komisen daripada jualan yang layak</div></div>', "", "inset:0"),
    *[clip(f"af-g{i}", 1.0 + i * 0.2, 5.0 - i * 0.2, STAR.format(i=10 + i), "gs", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
      for i, (x, y, s) in enumerate([(70, 250, 70), (940, 250, 64), (60, 880, 60), (950, 880, 70)])],
]), "\n".join([
    '    tl.fromTo("#af-shade", { opacity: 0 }, { opacity: 1, duration: 0.45, ease: "power2.out" }, 0);',
    slam("aa", 0.25, 3, 0.1),
    slam("ab", 1.2, 3, 0.09), slam("ac", 1.5, 2, 0.09),
    '    tl.fromTo("#af-ci", { scale: 0.3, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2.2)" }, 2.8);',
    '    tl.fromTo("#af-sh", { x: 0, rotation: 20 }, { x: 900, rotation: 20, duration: 0.8, ease: "power2.inOut" }, 3.3);',
    '    tl.fromTo("#af-di", { y: 30, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, 3.9);',
    *[f'    tl.fromTo("#af-g{i}", {{ scale: 0, rotation: -60 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.4)" }}, {fmt(1.0 + i * 0.2)});' for i in range(4)],
    out("#af-a, #af-b, #af-ci, #af-di", 5.8, 0.18),
]))

# ================================================================== PRICE + CTA (40-49)
ED = TOTAL - 40.0
ec_el, ec_js = confetti("ec-cf", 4.2, 36, 540, 1000, 1000, 77)
scenes["endcard"] = scene("endcard", ED, f"""
    #ec-shade {{ position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 40%, rgba(255,246,208,.55) 0%, rgba(155,123,255,.6) 55%, rgba(36,16,79,.85) 100%); }}
    #ec-ray {{ position: absolute; left: 540px; top: 620px; width: 2200px; height: 2200px; margin: -1100px 0 0 -1100px; border-radius: 50%;
               background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.22) 0deg 7deg, rgba(255,255,255,0) 7deg 18deg); }}
    #ec-logo {{ top: 250px; }}
    #ec-logo img {{ height: 138px; border-radius: 30px; box-shadow: 0 0 0 5px #fff, 0 18px 40px rgba(20,6,60,.4); }}
    #ec-owl {{ left: 60px; top: 250px; width: 170px; height: 170px; border-radius: 50%; overflow: hidden; border: 8px solid #fff;
               box-shadow: 0 0 0 5px {GOLD}, 0 18px 40px rgba(20,6,60,.4); }}
    #ec-owl img {{ width: 100%; height: 100%; object-fit: cover; }}
    #ec-h {{ top: 440px; }}
    #ec-h div {{ font-size: 46px; font-weight: 900; color: #fff; padding: 8px 34px; border-radius: 999px; background: linear-gradient(180deg, #A68BFF, #6A3FE0);
                 box-shadow: 0 6px 0 #3E1FA0, 0 0 0 5px #fff; }}
    #ec-r {{ top: 505px; }}
    #ec-r div {{ position: relative; overflow: hidden; font-size: 176px; line-height: 1; padding: 0 20px; }}
    #ec-t {{ top: 720px; gap: 16px; }}
    #ec-t div {{ font-size: 36px; font-weight: 900; color: #fff; padding: 12px 28px; border-radius: 999px; box-shadow: 0 6px 0 rgba(20,6,60,.35), 0 0 0 4px #fff; }}
    #ec-btn {{ top: 845px; }}
    #ec-btn div {{ font-size: 50px; font-weight: 900; color: {INK}; padding: 18px 44px; border-radius: 999px;
                   background: linear-gradient(180deg, #FFE27A, {GOLD} 60%, #F2A900); box-shadow: 0 9px 0 #C77F00, 0 0 0 6px #fff, 0 0 60px rgba(255,200,61,.6); }}
    #ec-url {{ top: 990px; }}
    #ec-url div {{ position: relative; overflow: hidden; font-size: 98px; font-weight: 900; color: #fff; padding: 8px 60px; border-radius: 999px;
                   background: linear-gradient(180deg, #A68BFF, #7B4DF0 60%, #5B2FD0); box-shadow: 0 11px 0 #3E1FA0, 0 0 0 8px #fff, 0 0 80px rgba(255,200,61,.55); }}
    .shine {{ position: absolute; top: -40px; left: -160px; width: 110px; height: 280px;
              background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.85), rgba(255,255,255,0)); }}
    .gs {{ position: absolute; }}
""", "\n".join([
    clip("ec-s", 0, ED, '<div id="ec-shade"></div><div id="ec-ray"></div>', "", "inset:0", "data-layout-ignore"),
    clip("ec-l", 0.1, ED - 0.1, '<div id="ec-logo" class="row"><img id="ec-li" src="assets/img/logo-app.png" alt="Celik Kids"></div>', "", "inset:0"),
    clip("ec-o", 0.3, ED - 0.3, '<div id="ec-owl"><img id="ec-oi" src="assets/img/cikgu-celik.png" alt="Cikgu Celik"></div>', "", "inset:0"),
    clip("ec-hc", 0.55, ED - 0.55, '<div id="ec-h" class="row"><div id="ec-hi">HANYA</div></div>', "", "inset:0"),
    clip("ec-rc", 0.7, ED - 0.7, '<div id="ec-r" class="row"><div class="t3d gold" id="ec-ri"><span id="ec-rn">RM39.90</span><span class="shine" id="ec-rs"></span></div></div>', "", "inset:0"),
    clip("ec-tc", 1.8, ED - 1.8, '<div id="ec-t" class="row"><div id="ec-t1" style="background:linear-gradient(180deg,#5FD0FF,#1E8FD8)">Bayar Sekali Sahaja</div>'
         '<div id="ec-t2" style="background:linear-gradient(180deg,#FF7EB6,#D8337E)">Tiada Langganan Bulanan</div></div>', "", "inset:0"),
    clip("ec-bc", 3.3, ED - 3.3, '<div id="ec-btn" class="row"><div id="ec-bi">CUBA DEMO PERCUMA SEKARANG!</div></div>', "", "inset:0"),
    clip("ec-uc", 4.1, ED - 4.1, '<div id="ec-url" class="row"><div id="ec-ui">celikkids.net<span class="shine" id="ec-us"></span></div></div>', "", "inset:0"),
    clip("ec-cf", 4.2, 1.9, ec_el, "", "inset:0", "data-layout-ignore"),
    *[clip(f"ec-g{i}", t, ED - t, STAR.format(i=30 + i), "gs", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
      for i, (x, y, s, t) in enumerate([(880, 270, 86, 0.5), (120, 560, 70, 0.9), (900, 560, 80, 1.0), (60, 1000, 60, 4.3), (960, 1010, 64, 4.4)])],
]), "\n".join([
    '    tl.fromTo("#ec-shade", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 0);',
    '    tl.fromTo("#ec-ray", { rotation: 0 }, { rotation: 40, duration: ' + fmt(ED) + ', ease: "none" }, 0);',
    '    tl.fromTo("#ec-li", { scale: 0.3, opacity: 0, rotationY: 90, transformPerspective: 1200 }, { scale: 1, opacity: 1, rotationY: 0, duration: 0.7, ease: "back.out(1.7)" }, 0.1);',
    '    tl.fromTo("#ec-oi", { scale: 0.2, opacity: 0, rotation: -40 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.6, ease: "back.out(2)" }, 0.3);',
    '    tl.fromTo("#ec-hi", { y: -40, opacity: 0 }, { y: 0, opacity: 1, duration: 0.35, ease: "back.out(2)" }, 0.55);',
    '    tl.fromTo("#ec-ri", { scale: 2.6, opacity: 0, rotationX: 60, transformPerspective: 1200 }, { scale: 1, opacity: 1, rotationX: 0, duration: 0.6, ease: "back.out(2.2)" }, 0.7);',
    counter("#ec-rn", 0.7, 39.90, 0.7, dec=2, prefix="RM"),
    '    tl.fromTo("#ec-rs", { x: 0, rotation: 20 }, { x: 1000, rotation: 20, duration: 0.8, ease: "power2.inOut" }, 1.5);',
    '    tl.fromTo("#ec-t1", { x: -500, opacity: 0 }, { x: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, 1.8);',
    '    tl.fromTo("#ec-t2", { x: 500, opacity: 0 }, { x: 0, opacity: 1, duration: 0.45, ease: "expo.out" }, 2.6);',
    '    tl.fromTo("#ec-bi", { y: 50, opacity: 0, scale: 0.8 }, { y: 0, opacity: 1, scale: 1, duration: 0.45, ease: "back.out(2.2)" }, 3.3);',
    '    tl.fromTo("#ec-ui", { scale: 1.9, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.5, ease: "back.out(2.2)" }, 4.1);',
    '    tl.fromTo("#ec-us", { x: 0, rotation: 20 }, { x: 1100, rotation: 20, duration: 0.9, ease: "power2.inOut" }, 5.0);',
    '    tl.fromTo("#ec-us", { x: 0, rotation: 20 }, { x: 1100, rotation: 20, duration: 0.9, ease: "power2.inOut", immediateRender: false }, 7.2);',
    ec_js,
    *[f'    tl.fromTo("#ec-g{i}", {{ scale: 0, rotation: -60 }}, {{ scale: 1, rotation: 0, duration: 0.45, ease: "back.out(2.4)" }}, {fmt(t)});'
      for i, t in enumerate([0.5, 0.9, 1.0, 4.3, 4.4])],
]))

# ================================================================== FX over gameplay (0-34)
fx_body, fx_js = [], []
for i, (text, s, e, hl, fs) in enumerate(HEADLINES):
    n = len(text.split(" "))
    fx_body.append(clip(f"hl{i}", s, e - s, f'<div class="t3d" id="hl{i}c" style="font-size:{fs}px">{words(f"hl{i}w", text, hl)}</div>', "row", "top:1545px"))
    fx_js.append(slam(f"hl{i}w", s, n, 0.07))
    fx_js.append(out(f"#hl{i}c", e - 0.18, 0.16))
for n, (t, cx, cy) in enumerate(CELEBRATE):
    el, js = confetti(f"cf{n}-", t, 16 if t < 4 else 24, cx, cy, 760, 300 + n)
    burst = "".join(f'<div class="ray" style="transform:rotate({j * 30}deg)"></div>' for j in range(12))
    fx_body.append(clip(f"cf{n}", t, 1.5, f'<div class="burst" id="bu{n}" style="left:{cx - 170}px;top:{cy - 170}px">{burst}</div>' + el, "", "inset:0", "data-layout-ignore"))
    fx_js.append(js)
    fx_js.append(f'    tl.fromTo("#bu{n}", {{ scale: 0.2, opacity: 1, rotation: 0 }}, {{ scale: 1.6, opacity: 0, rotation: 25, duration: 0.7, ease: "power2.out" }}, {fmt(t)});')
for i, t in enumerate(SWEEPS):
    if t > 34:
        continue
    fx_body.append(clip(f"sw{i}", t - 0.22, 0.55, f'<div class="sweep" id="sw{i}c"></div>', "", "inset:0", "data-layout-ignore"))
    fx_js.append(f'    tl.fromTo("#sw{i}c", {{ x: -1900, skewX: -16 }}, {{ x: 1900, skewX: -16, duration: 0.55, ease: "power3.inOut" }}, {fmt(t - 0.22)});')
scenes["fx"] = scene("fx", 34.0, f"""
    .burst {{ position: absolute; width: 340px; height: 340px; }}
    .ray {{ position: absolute; left: 163px; top: 0; width: 14px; height: 170px; border-radius: 14px; transform-origin: 7px 170px;
            background: linear-gradient(180deg, rgba(255,200,61,0), {GOLD}); }}
    .sweep {{ position: absolute; top: -200px; left: -400px; width: 1800px; height: 2400px;
              background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,.9) 10%, {SKY} 26%, {LAV} 42%, {PINK} 58%, {GOLD} 74%, rgba(255,255,255,.9) 90%, rgba(255,255,255,0) 100%); }}
""", "\n".join(fx_body), "\n".join(fx_js))

# ================================================================== CAPTIONS
def cap_html(text, hl):
    brand = [h[1:] for h in hl if h.startswith("@")]
    wds = [h for h in hl if not h.startswith("@")]
    if brand:
        pre, post = text.split(brand[0], 1)
        return (pre + f'<span class="brand">{brand[0]}</span>' + post).strip()
    return " ".join(f'<span class="hl">{w}</span>' if w in wds else w for w in text.split(" "))


groups = [(f"cp-{i:02d}", t, s, e, hl) for i, (t, s, e, hl) in enumerate(CAPTIONS)]
scenes["captions"] = scene("captions", TOTAL, f"""
    .cap {{ position: absolute; left: 90px; width: 900px; bottom: 680px; display: flex; justify-content: center; text-align: center; }}
    .cap > div {{ font-size: 54px; line-height: 1.14; font-weight: 900; color: #FFFBEF; -webkit-text-stroke: 10px #2A1450; paint-order: stroke fill;
                 text-shadow: 0 6px 0 rgba(42,20,80,.5), 0 0 22px rgba(42,20,80,.35); }}
    .hl {{ color: {GOLD}; }}
    .brand {{ color: #fff; background: linear-gradient(180deg, #A68BFF, #7B4DF0); border-radius: 18px; padding: 0 16px; -webkit-text-stroke: 0;
              text-shadow: none; box-shadow: 0 6px 0 #3E1FA0; }}
""", "\n".join(clip(g, s, e - s, f'<div id="{g}t">{cap_html(t, hl)}</div>', "cap") for g, t, s, e, hl in groups),
    "\n".join(('' if s == 0 else f'    tl.fromTo("#{g}t", {{ y: 22, opacity: 0, scale: 0.9 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.2, ease: "back.out(2.2)" }}, {fmt(s)});\n')
              + f'    tl.to("#{g}t", {{ opacity: 0, duration: 0.1, ease: "power2.in" }}, {fmt(e - 0.1)});' for g, t, s, e, hl in groups))

# ================================================================== index.html
fg, bg, audio = [], [], []
for sid, s, d, src, rate, fr, note in SHOTS:
    r = f' data-playback-rate="{rate}"' if rate != 1 else ""
    ramp = ""
    if sid in SPEED_RAMPS:
        lane = {"version": 1, "lanes": [{"target": "rate", "points": [{"t": t, "v": v} for t, v in SPEED_RAMPS[sid]]}]}
        ramp = f' data-automation="{json.dumps(lane).replace(chr(34), "&quot;")}"'
    common = f'muted playsinline data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{r}{ramp}'
    if sid == "end":
        bg.append(f'          <video id="b-{sid}" class="clip" src="{BLUR}" {common} data-track-index="1"></video>')
        continue
    fg.append(f'          <!-- {note} -->\n          <video id="f-{sid}" class="clip" src="{FG}" {common} data-track-index="0" '
              f'style="left:{fr["left"]}px;top:{fr["top"]}px;width:{fr["w"]}px;height:{fr["h"]}px;'
              f'clip-path:inset({fr["ct"]}px 0 {fr["cb"]}px 0)"></video>')
    bg.append(f'          <video id="b-{sid}" class="clip" src="{BLUR}" {common} data-track-index="1"></video>')

duck = [(0, MUSIC_LEVEL)]
for s, src, d, lvl in GAME_VOICE:
    duck += [(s - 0.15, MUSIC_LEVEL), (s, 0.3), (s + d, 0.3), (s + d + 0.25, MUSIC_LEVEL)]
duck += [(TOTAL - 1.4, MUSIC_LEVEL), (TOTAL, 0.0)]
lane = {"version": 1, "lanes": [{"target": "volume", "points": [{"t": round(t, 3), "v": v} for t, v in duck]}]}
audio.append(f'      <!-- Celik Kids theme song (Bahasa Melayu), from "Hai kawan-kawan, dah bersedia?" -->\n'
             f'      <audio id="music" src="assets/audio/theme-song.m4a" data-start="0" data-duration="{fmt(TOTAL)}" data-media-start="{MUSIC_SRC}" '
             f'data-volume="1" data-track-index="2" data-automation="{json.dumps(lane).replace(chr(34), "&quot;")}"></audio>')
for i, (s, src, d, lvl) in enumerate(GAME_VOICE):
    audio.append(f'      <audio id="gv{i}" src="assets/audio/game-audio.m4a" data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}" '
                 f'data-volume="{lvl}" data-fade-in="0.05" data-fade-out="0.15" data-track-index="3"></audio>')
lanes = {}
for i, (t, f, vol) in enumerate(SFX):
    st = max(0.0, t + 0.033 - PEAK[f])
    tr = next(k for k in range(4, 12) if lanes.get(k, -1) <= st)
    lanes[tr] = st + SFX_DUR[f]
    audio.append(f'      <audio id="sfx-{i + 1:02d}" src="assets/sfx/{f}.mp3" data-start="{fmt(st)}" data-duration="{fmt(SFX_DUR[f])}" '
                 f'data-volume="{vol}" data-track-index="{tr}"></audio>')

HOSTS = [("open", 0, 4.0, 12), ("counters", 4.0, 6.0, 12), ("fx", 0, 34.0, 14), ("features", 27.0, 7.0, 13),
         ("affiliate", 34.0, 6.0, 12), ("endcard", 40.0, ED, 12), ("captions", 0, TOTAL, 30)]
hosts = [f'      <div id="{h}" data-composition-id="{h}" data-composition-src="compositions/{h}.html" data-start="{fmt(s)}" data-duration="{fmt(d)}" '
         f'data-track-index="{7 if h != "captions" else 8}" data-track-kind="{"captions" if h == "captions" else "graphics"}" '
         f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>' for h, s, d, z in HOSTS]

cam_js = []
for t, sc, o, d, e in CAM:
    if e == "set":
        cam_js.append(f'      tl.set("#fscam", {{ scale: {sc}, transformOrigin: "{o}" }}, {fmt(t)});')
    elif e == "set-from":   # montage: every cut lands slightly large and settles (match-cut energy)
        cam_js.append(f'      tl.fromTo("#fscam", {{ scale: {sc}, transformOrigin: "{o}" }}, {{ scale: 1, duration: {d}, ease: "expo.out", immediateRender: false }}, {fmt(t)});')
    elif e == "none-linear":
        cam_js.append(f'      tl.to("#fscam", {{ scale: {sc}, transformOrigin: "{o}", duration: {d}, ease: "none" }}, {fmt(t)});')
    else:
        cam_js.append(f'      tl.to("#fscam", {{ scale: {sc}, transformOrigin: "{o}", duration: {d}, ease: "{e}" }}, {fmt(t)});')
for t in SHAKE:
    cam_js.append(f'      tl.fromTo("#shake", {{ x: 0, y: 0 }}, {{ keyframes: [{{ x: -14, y: 8, duration: 0.05 }}, {{ x: 12, y: -10, duration: 0.05 }}, '
                  f'{{ x: -8, y: 6, duration: 0.05 }}, {{ x: 0, y: 0, duration: 0.08 }}], immediateRender: false }}, {fmt(t)});')

rnd = random.Random(9)
layers = []
for li, (n, size, op, drift) in enumerate([(10, 18, .55, -100), (8, 28, .8, -220), (6, 42, .95, -380)]):
    stars = "".join(f'<div class="fs" style="left:{rnd.uniform(20, 1040):.0f}px;top:{rnd.uniform(40, 2300):.0f}px;width:{size}px;height:{size}px;opacity:{op}">'
                    f'{SPARK.format(c=rnd.choice([GOLD, "#FFFFFF", PINK, SKY, MINT]))}</div>' for _ in range(n))
    layers.append((f"stars{li}", stars, drift))

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- Celik Kids Promo V2 (professional fullscreen, no device mockups). Generated by tools/build.py. -->
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: #2A1450; }}
      #root {{ position: relative; width: 100%; height: 100%; }}
      #shake {{ position: absolute; inset: 0; }}
      #bgcam {{ position: absolute; inset: 0; z-index: 1; overflow: hidden; }}
      #bgcam video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #tint {{ position: absolute; inset: 0; z-index: 2;
               background: linear-gradient(180deg, rgba(79,195,247,.32) 0%, rgba(155,123,255,.2) 35%, rgba(255,111,174,.18) 70%, rgba(255,200,61,.32) 100%); }}
      .layer {{ position: absolute; left: 0; top: 0; width: {W}px; height: 2400px; z-index: 3; }}
      .fs {{ position: absolute; filter: drop-shadow(0 0 8px rgba(255,255,255,.8)); }}
      #fscam {{ position: absolute; inset: 0; z-index: 4; overflow: hidden; }}
      #fscam video {{ position: absolute; }}
      #vig {{ position: absolute; inset: 0; z-index: 5; background: radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(36,16,79,.28) 100%); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}"
         data-motion-blur="on">
      <div id="shake" data-layout-allow-overflow>
        <div id="bgcam" data-layout-ignore>
{chr(10).join(bg)}
        </div>
        <div id="tint" data-layout-ignore></div>
{chr(10).join(f'        <div class="layer" id="{lid}" data-layout-ignore>{html}</div>' for lid, html, d in layers)}
        <div id="fscam" data-layout-allow-overflow>
{chr(10).join(fg)}
        </div>
        <div id="vig" data-layout-ignore></div>
      </div>
{chr(10).join(audio)}
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
{chr(10).join(f'      tl.fromTo("#{lid}", {{ y: 0 }}, {{ y: {d}, duration: {fmt(TOTAL)}, ease: "none" }}, 0);' for lid, html, d in layers)}
{chr(10).join(cam_js)}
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


with open(os.path.join(MK, "CelikKids_Promo_V2_Subtitles.srt"), "w") as f:
    for n, (g, t, s, e, hl) in enumerate(groups, 1):
        f.write(f"{n}\n{ts(s)} --> {ts(e)}\n{t}\n\n")
with open(os.path.join(P, "EDL.md"), "w") as f:
    f.write("| Film (s) | Dur | Source (s) | Speed | Framing | Shot |\n|---|---|---|---|---|---|\n")
    for sid, s, d, src, rate, fr, note in SHOTS:
        f.write(f"| {s:.2f} | {d:.2f} | {src:.2f}– | {rate}x{' ramp' if sid in SPEED_RAMPS else ''} | {'cover' if fr['k'] > .8 else 'wide'} | {note} |\n")
print(f"built {len(SHOTS)} shots, {len(groups)} captions, {len(scenes)} scenes; total {TOTAL}s; games={GAMES}")
