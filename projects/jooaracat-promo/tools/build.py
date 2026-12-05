#!/usr/bin/env python3
"""Jooaracat website promo — HyperFrames composition generator.

Writes index.html and compositions/*.html from the tables below.
    python3 tools/build.py      (then tools/render.sh)

Footage: assets/footage/site.mp4 = the original screen recording re-timed to 30 fps,
AssistiveTouch button softened out (ffmpeg delogo) and lightly sharpened.
The original .mov is never modified.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
W, H = 1080, 1920
TOTAL = 29.0
SRC_W, SRC_H = 1634, 2068
FOOT = "assets/footage/site.mp4"

# Device card that shows the website at its own aspect ratio
DX, DY, DW = 100, 470, 880
DH = round(DW * SRC_H / SRC_W)          # 1139
K = DW / SRC_W                          # canvas px per source px inside the card

PLUM, PURPLE, LAV = "#39153B", "#6B2FA8", "#C9B3F2"

# ------------------------------------------------------------------ shots inside the card
# id, start, dur, src_in, rate, note
SHOTS = [
    ("s-hero",    2.7, 2.3,  0.00, 0.5,   "Homepage hero"),
    ("s-trust",   5.0, 2.4,  1.00, 1.0,   "Scroll: trusted brand in Malaysia & Brunei"),
    ("s-photo",   7.4, 2.6,  3.40, 1.15,  "Product photo, New Look, since 2015"),
    ("s-komited",10.0, 2.8, 16.20, 1.0,   "Products page: headline builds, grid rises"),
    ("s-grid",   12.8, 7.2, None, None,   "Product grid: clean still (button removed with real pixels), spotlight tour"),
    ("s-brand",  20.0, 2.5, 13.00, 0.4,   "Jenama Kucing Dipercayai Sejak 2015 + video"),
    ("s-guide",  22.5, 2.5, 21.45, 0.2,   "Kenali cara penggunaan produk + video"),
    ("s-end",    25.0, 4.0, None, None,   "Product grid (clean still) in the closing device"),
]


def at(src_x, src_y):
    """Card-local px of a source point (for transform origins)."""
    return f"{src_x * K:.0f}px {src_y * K:.0f}px"


# camera inside the card (#gp): (time, scale, origin, dur, ease)
# product card centres measured on the 1634x2068 frame
VETACAT, VETAFLU, MIRACAT, DEWORM = (425, 569), (1215, 569), (425, 1394), (1215, 1394)
CAM = [
    (2.7, 1.00, at(817, 700), 0.01, "none"),
    (3.05, 1.10, at(700, 700), 1.9, "power1.inOut"),       # cinematic push on the hero
    (5.0, 1.00, at(817, 700), 0.6, "expo.out"),
    (7.55, 1.28, at(995, 800), 0.9, "power2.inOut"),       # into the product photo
    (9.2, 1.00, at(817, 1000), 0.7, "power2.inOut"),
    (10.0, 1.00, at(817, 1034), 0.01, "none"),
    (13.5, 2.08, at(*VETACAT), 0.9, "power3.inOut"),
    (15.1, 2.08, at(*VETAFLU), 0.85, "power3.inOut"),
    (16.6, 2.08, at(*MIRACAT), 0.85, "power3.inOut"),
    (18.1, 2.08, at(*DEWORM), 0.85, "power3.inOut"),
    (19.25, 1.00, at(817, 1000), 0.7, "power3.inOut"),
    (20.0, 1.00, at(817, 700), 0.01, "none"),
    (20.1, 1.14, at(817, 640), 1.0, "power2.inOut"),       # headline of the brand section
    (21.6, 1.00, at(817, 900), 0.8, "power2.inOut"),
    (22.5, 1.00, at(817, 900), 0.01, "none"),
    (22.6, 1.16, at(817, 1150), 1.1, "power2.inOut"),      # the how-to video panel
    (24.3, 1.00, at(817, 1000), 0.6, "power2.inOut"),
    (25.0, 1.00, at(817, 1034), 0.01, "none"),
]
PRODUCT_TAGS = [("VETACAT", 13.95, 15.05), ("VETAFLU", 15.5, 16.55), ("MIRACAT", 17.0, 18.05), ("DEWORMGANIC", 18.5, 19.25)]
SWEEPS = [3.25, 5.0, 7.4, 10.0, 12.8, 20.0, 22.5, 25.6]   # light sweep across the card

PEAK = {"whoosh": 0.162, "whoosh-short": 0.162, "pop": 0.12, "click-soft": 0.073, "sparkle": 0.027, "chime": 0.418}
SFX_DUR = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.37, "sparkle": 1.8, "chime": 2.5}
SFX = [
    (0.35, "sparkle", 0.40), (2.95, "whoosh", 0.38), (5.0, "whoosh-short", 0.22), (7.4, "whoosh-short", 0.22),
    (10.0, "whoosh", 0.36), (13.6, "whoosh-short", 0.16), (15.15, "whoosh-short", 0.16), (16.65, "whoosh-short", 0.16),
    (18.15, "whoosh-short", 0.16), (19.3, "whoosh-short", 0.25), (20.0, "whoosh", 0.34), (22.5, "whoosh-short", 0.25),
    (25.0, "whoosh", 0.38), (26.25, "chime", 0.40), (26.3, "sparkle", 0.30),
]


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


BASE_CSS = f"""
    #root {{ position: absolute; inset: 0; font-family: 'Poppins', sans-serif; color: #fff; }}
    .clip {{ position: absolute; }}
    .row {{ position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; text-align: center; }}
    .w {{ display: inline-block; }}
    .lav {{ background: linear-gradient(90deg, #E7D9FF, {LAV} 45%, #F4A9E0); -webkit-background-clip: text; background-clip: text; color: transparent; }}
"""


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


def words_in(prefix, t, n, gap=0.08):
    return "\n".join(
        f'    tl.fromTo("#{prefix}{j}", {{ y: 40, opacity: 0, filter: "blur(10px)" }}, '
        f'{{ y: 0, opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "expo.out" }}, {fmt(t + j * gap)});'
        for j in range(n))


def spans(prefix, text, accent=()):
    return " ".join(f'<span class="w{" lav" if w in accent else ""}" id="{prefix}{j}">{w}</span>'
                    for j, w in enumerate(text.split(" ")))


scenes = {}

# ================================================================== INTRO 0-3
scenes["intro"] = scene("intro", 3.2, f"""
    #in-badge {{ left: 390px; top: 360px; width: 300px; height: 300px; border-radius: 50%; overflow: hidden; background: {PLUM};
                box-shadow: 0 0 0 8px rgba(255,255,255,.95), 0 0 0 18px rgba(201,179,242,.35), 0 30px 80px rgba(10,0,20,.55), 0 0 120px rgba(201,179,242,.55); }}
    #in-badge img {{ position: absolute; left: 18px; top: 12px; width: 264px; }}
    #in-ring {{ left: 340px; top: 310px; width: 400px; height: 400px; border-radius: 50%; border: 2px solid rgba(255,255,255,.55); }}
    #in-t {{ top: 700px; font-size: 80px; font-weight: 800; line-height: 1.05; letter-spacing: -1px; flex-direction: column; align-items: center;
             text-shadow: 0 12px 40px rgba(20,0,40,.45); }}
    #in-sub {{ top: 905px; font-size: 28px; font-weight: 600; letter-spacing: 4px; color: rgba(255,255,255,.85); }}
    .flare {{ left: -300px; top: 0; width: 520px; height: 1920px;
              background: linear-gradient(100deg, rgba(255,255,255,0) 0%, rgba(255,255,255,.22) 50%, rgba(255,255,255,0) 100%); }}
""", "\n".join([
    clip("in-ring", 0.0, 3.2, "", "", "", "data-layout-ignore"),
    clip("in-badge", 0.0, 3.2, '<img src="assets/img/logo-header.png" alt="Jooaracat">'),
    clip("in-tc", 0.0, 3.2, f'<div id="in-t" class="row"><div>{spans("iw", "Sayangi Si Bulus", ("Si", "Bulus"))}</div><div>{spans("iw", "Anda", ())[:0]}<span class="w" id="iw3">Anda</span></div></div>', "", "inset:0"),
    clip("in-s", 0.0, 3.2, '<div id="in-sub" class="row">JOOARACAT · SINCE 2015</div>', "", "inset:0"),
    clip("in-fl", 0.25, 1.4, '<div class="flare clip" id="in-flare" style="position:absolute"></div>', "", "inset:0", "data-layout-ignore"),
]), "\n".join([
    # frame 0 already shows the badge (thumbnail); it blooms in place
    '    tl.fromTo("#in-badge", { scale: 0.86, rotation: -8 }, { scale: 1, rotation: 0, duration: 0.9, ease: "back.out(1.6)" }, 0);',
    '    tl.fromTo("#in-ring", { scale: 0.7, opacity: 0.9 }, { scale: 1.35, opacity: 0, duration: 1.4, ease: "power2.out" }, 0.1);',
    '    tl.fromTo("#in-flare", { x: 0 }, { x: 1700, duration: 1.2, ease: "power2.inOut" }, 0.25);',
    words_in("iw", 0.55, 4, 0.12),
    '    tl.fromTo("#in-sub", { opacity: 0, scaleX: 1.25, filter: "blur(6px)" }, { opacity: 1, scaleX: 1, filter: "blur(0px)", duration: 0.9, ease: "expo.out" }, 1.2);',
    # hand-off: badge flies to the top brand mark, text lifts away
    '    tl.to("#in-badge", { y: -305, scale: 0.4, duration: 0.6, ease: "power3.inOut" }, 2.55);',
    '    tl.to("#in-badge", { opacity: 0, duration: 0.2, ease: "power1.in" }, 2.95);',
    '    tl.to("#in-t, #in-sub", { y: -160, opacity: 0, filter: "blur(12px)", duration: 0.45, ease: "power2.in" }, 2.5);',
]))

# ================================================================== SECTION TITLES + TAGS + SWEEPS (3-25)
TITLES = [
    ("t1", "Kenali Jooaracat", ("Jooaracat",), 3.15, 9.85, 88),
    ("t2", "Pilihan Produk Penjagaan Kucing", ("Penjagaan", "Kucing"), 10.1, 19.9, 64),
]
ov_body, ov_js = [], []
for tid, text, acc, s, e, fs in TITLES:
    n = len(text.split(" "))
    ov_body.append(clip(tid, s, e - s, f'<div class="title" id="{tid}c" style="font-size:{fs}px">{spans(tid + "w", text, acc)}</div>', "row", "top:298px"))
    ov_js.append(words_in(tid + "w", s, n, 0.09))
    ov_js.append(f'    tl.to("#{tid}c", {{ y: -40, opacity: 0, filter: "blur(10px)", duration: 0.3, ease: "power2.in" }}, {fmt(e - 0.3)});')
ov_body.append(clip("t1u", 3.6, 6.2, '<div class="rule" id="t1ul"></div>', "row", "top:404px"))
ov_js.append('    tl.fromTo("#t1ul", { scaleX: 0 }, { scaleX: 1, duration: 0.7, ease: "expo.out" }, 3.6);')
ov_js.append('    tl.to("#t1ul", { opacity: 0, duration: 0.25 }, 9.55);')
for i, (name, a, b) in enumerate([]):   # product names are already large on the zoomed cards
    ov_body.append(clip(f"pt{i}", a, b - a, f'<div class="ptag" id="pt{i}c"><span class="dot"></span>{name}</div>', "row", "top:1610px"))
    ov_js.append(f'    tl.fromTo("#pt{i}c", {{ y: 26, opacity: 0, scale: 0.94 }}, {{ y: 0, opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.8)" }}, {fmt(a)});')
    ov_js.append(f'    tl.to("#pt{i}c", {{ y: -14, opacity: 0, duration: 0.2, ease: "power2.in" }}, {fmt(b - 0.2)});')
for i, t in enumerate(SWEEPS):
    ov_body.append(clip(f"sw{i}", t, 0.9, f'<div class="sweep" id="sw{i}c"></div>', "win", "", "data-layout-ignore"))
    ov_js.append(f'    tl.fromTo("#sw{i}c", {{ x: -700 }}, {{ x: 1300, duration: 0.85, ease: "power2.inOut" }}, {fmt(t)});')
scenes["overlays"] = scene("overlays", 25.0, f"""
    .title {{ font-weight: 800; line-height: 1.08; letter-spacing: -1px; max-width: 960px; text-shadow: 0 10px 34px rgba(15,0,30,.5); }}
    .rule {{ width: 140px; height: 6px; border-radius: 6px; background: linear-gradient(90deg, {LAV}, #F4A9E0); transform-origin: 50% 50%; }}
    .ptag {{ display: flex; align-items: center; gap: 16px; font-size: 44px; font-weight: 700; letter-spacing: 4px; color: {PLUM};
             background: #fff; padding: 14px 38px; border-radius: 999px; box-shadow: 0 16px 40px rgba(15,0,30,.4), 0 0 0 6px rgba(201,179,242,.45); }}
    .dot {{ width: 16px; height: 16px; border-radius: 50%; background: {PURPLE}; box-shadow: 0 0 14px {LAV}; }}
    .win {{ left: {DX}px; top: {DY}px; width: {DW}px; height: {DH}px; border-radius: 46px; overflow: hidden; }}
    .sweep {{ position: absolute; top: -200px; left: 0; width: 260px; height: {DH + 400}px; transform: rotate(18deg);
              background: linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,.55), rgba(255,255,255,0)); }}
""", "\n".join(ov_body), "\n".join(ov_js))
# the sweep's rotate is static CSS on a non-tweened property set; GSAP moves x only -> keep rotation in GSAP instead
scenes["overlays"] = scenes["overlays"].replace("transform: rotate(18deg);", "").replace(
    '{ x: -700 }, { x: 1300,', '{ x: -700, rotation: 18 }, { x: 1300, rotation: 18,')

# ================================================================== CLOSING 25-29
CS = 25.0
scenes["closing"] = scene("closing", TOTAL - CS, f"""
    #cl-badge {{ left: 445px; top: 150px; width: 190px; height: 190px; border-radius: 50%; overflow: hidden; background: {PLUM};
                box-shadow: 0 0 0 6px #fff, 0 0 0 14px rgba(201,179,242,.35), 0 0 90px rgba(201,179,242,.6); }}
    #cl-badge img {{ position: absolute; left: 12px; top: 8px; width: 166px; }}
    #cl-t {{ top: 380px; font-size: 84px; font-weight: 800; line-height: 1.06; letter-spacing: -1px; flex-direction: column; align-items: center;
             text-shadow: 0 10px 34px rgba(15,0,30,.5); }}
    #cl-url {{ top: 600px; }}
    #cl-url div {{ position: relative; overflow: hidden; font-size: 50px; font-weight: 700; color: {PLUM}; background: #fff; padding: 18px 48px;
                   border-radius: 999px; box-shadow: 0 18px 50px rgba(15,0,30,.45), 0 0 0 8px rgba(201,179,242,.5), 0 0 80px rgba(201,179,242,.55); }}
    #cl-shine {{ position: absolute; top: -20px; left: -120px; width: 90px; height: 140px;
                 background: linear-gradient(90deg, rgba(255,255,255,0), rgba(201,179,242,.85), rgba(255,255,255,0)); }}
""", "\n".join([
    clip("cl-b", 0.2, TOTAL - CS - 0.2, '<img src="assets/img/logo-header.png" alt="Jooaracat">', "", "", 'id-proxy="1"').replace('id="cl-b"', 'id="cl-badge"'),
    clip("cl-tc", 0.45, TOTAL - CS - 0.45, f'<div id="cl-t" class="row"><div>{spans("cw", "Layari Website", ("Website",))}</div>'
         f'<div><span class="w" id="cw2">Rasmi</span> <span class="w" id="cw3">Kami</span></div></div>', "", "inset:0"),
    clip("cl-u", 1.25, TOTAL - CS - 1.25, '<div id="cl-url" class="row"><div id="cl-uc">www.jooaracatshop.com<span id="cl-shine"></span></div></div>', "", "inset:0"),
]), "\n".join([
    '    tl.fromTo("#cl-badge", { scale: 0.3, opacity: 0, rotation: -20 }, { scale: 1, opacity: 1, rotation: 0, duration: 0.7, ease: "back.out(1.8)" }, 0.2);',
    words_in("cw", 0.45, 4, 0.1),
    '    tl.fromTo("#cl-uc", { scale: 0.7, opacity: 0, y: 30 }, { scale: 1, opacity: 1, y: 0, duration: 0.6, ease: "back.out(1.9)" }, 1.25);',
    '    tl.fromTo("#cl-shine", { x: 0, rotation: 20 }, { x: 900, rotation: 20, duration: 0.9, ease: "power2.inOut" }, 1.9);',
    '    tl.fromTo("#cl-shine", { x: 0, rotation: 20 }, { x: 900, rotation: 20, duration: 0.9, ease: "power2.inOut", immediateRender: false }, 3.0);',
]))

# ================================================================== index.html
vids = []
for sid, s, d, src, rate, note in SHOTS:
    if src is None:
        vids.append(f'          <!-- {note} -->\n          <img id="{sid}" class="clip" src="assets/img/grid-clean.png" alt="Produk Jooaracat" '
                    f'data-start="{fmt(s)}" data-duration="{fmt(d)}" data-track-index="0" />')
        continue
    r = f' data-playback-rate="{rate}"' if rate != 1 else ""
    srcf = "assets/footage/hero-raw.mp4" if sid == "s-hero" else FOOT
    vids.append(f'          <!-- {note} -->\n          <video id="{sid}" class="clip" src="{srcf}" muted playsinline data-start="{fmt(s)}" '
                f'data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{r} data-track-index="0"></video>')
audio = []
lanes = {}
for i, (t, f, vol) in enumerate(SFX):
    st = max(0.0, t + 0.033 - PEAK[f])
    tr = 1 if lanes.get(1, -1) <= st else 2
    lanes[tr] = st + SFX_DUR[f]
    audio.append(f'      <audio id="sfx-{i + 1:02d}" src="assets/sfx/{f}.mp3" data-start="{fmt(st)}" data-duration="{fmt(SFX_DUR[f])}" '
                 f'data-volume="{vol}" data-track-index="{tr}"></audio>')
MUSIC = os.path.join(P, "assets", "audio", "music.mp3")
if os.path.exists(MUSIC):   # drop a licensed track here and re-run to get the music version
    audio.insert(0, f'      <audio id="music" src="assets/audio/music.mp3" data-start="0" data-duration="{fmt(TOTAL)}" data-volume="0.35" '
                    f'data-fade-in="0.6" data-fade-out="1.5" data-track-index="3"></audio>')

cam_js = []
for t, sc, o, d, e in CAM:
    if e == "none":
        cam_js.append(f'      tl.set("#gp", {{ scale: {sc}, transformOrigin: "{o}" }}, {fmt(t)});')
    else:
        cam_js.append(f'      tl.to("#gp", {{ scale: {sc}, transformOrigin: "{o}", duration: {d}, ease: "{e}" }}, {fmt(t)});')

bokeh = [(120, 300, 300, "rgba(201,179,242,.35)", -60), (820, 180, 380, "rgba(244,169,224,.22)", 80),
         (900, 1350, 420, "rgba(201,179,242,.28)", -90), (60, 1500, 360, "rgba(255,255,255,.14)", 70),
         (480, 900, 520, "rgba(107,47,168,.45)", -40), (300, 1780, 260, "rgba(244,169,224,.2)", 50)]
bokeh_html = "\n".join(f'        <div class="bk" id="bk{i}" style="left:{x - s // 2}px;top:{y - s // 2}px;width:{s}px;height:{s}px;'
                       f'background:radial-gradient(circle, {c} 0%, rgba(0,0,0,0) 70%)"></div>' for i, (x, y, s, c, dy) in enumerate(bokeh))
bokeh_js = "\n".join(f'      tl.fromTo("#bk{i}", {{ y: 0 }}, {{ y: {dy}, duration: {fmt(TOTAL)}, ease: "none" }}, 0);' for i, (*_, dy) in enumerate(bokeh))

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- Jooaracat website promo. Generated by tools/build.py: edit the tables there and re-run. -->
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {W}px; height: {H}px; overflow: hidden; background: {PLUM}; }}
      #root {{ position: relative; width: 100%; height: 100%; font-family: 'Poppins', sans-serif; }}
      #bg {{ position: absolute; inset: 0; z-index: 0; overflow: hidden;
             background: radial-gradient(ellipse at 50% 30%, #6B2FA8 0%, #4A1A5E 40%, {PLUM} 75%, #1E0A21 100%); }}
      #rays {{ position: absolute; left: 540px; top: 640px; width: 2400px; height: 2400px; margin: -1200px 0 0 -1200px; border-radius: 50%;
               background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.045) 0deg 6deg, rgba(255,255,255,0) 6deg 16deg); }}
      .bk {{ position: absolute; border-radius: 50%; }}
      #dev {{ position: absolute; left: {DX - 14}px; top: {DY - 14}px; width: {DW + 28}px; height: {DH + 28}px; z-index: 5;
              border-radius: 58px; background: linear-gradient(145deg, #2A1030, #120614);
              box-shadow: 0 0 0 2px rgba(201,179,242,.55), 0 40px 100px rgba(8,0,16,.6), 0 0 120px rgba(201,179,242,.28); }}
      #screen {{ position: absolute; left: 14px; top: 14px; width: {DW}px; height: {DH}px; border-radius: 46px; overflow: hidden; background: #fff; }}
      #gp {{ position: absolute; left: 0; top: 0; width: {DW}px; height: {DH}px; }}
      #gp video, #gp img {{ position: absolute; left: 0; top: 0; width: {DW}px; height: {DH}px; }}
      #mark {{ position: absolute; left: 0; width: {W}px; top: 150px; display: flex; justify-content: center; z-index: 8; }}
      #mark img {{ height: 110px; border-radius: 26px; box-shadow: 0 0 0 3px rgba(255,255,255,.85), 0 12px 30px rgba(8,0,16,.5); }}
      #foot {{ position: absolute; left: 0; width: {W}px; top: 1625px; z-index: 8; text-align: center; font-size: 30px; font-weight: 500;
               letter-spacing: 8px; color: rgba(255,255,255,.8); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}">
      <div id="bg" data-layout-ignore>
        <div id="rays"></div>
{bokeh_html}
      </div>
      <div id="dev" data-layout-allow-overflow>
        <div id="screen">
          <div id="gp">
{chr(10).join(vids)}
          </div>
        </div>
      </div>
      <div id="mark"><img id="mark-img" src="assets/img/logo-header.png" alt="Jooaracat" /></div>
{chr(10).join(audio)}
      <div id="intro" data-composition-id="intro" data-composition-src="compositions/intro.html" data-start="0" data-duration="3.2"
           data-track-index="4" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:10"></div>
      <div id="overlays" data-composition-id="overlays" data-composition-src="compositions/overlays.html" data-start="0" data-duration="25"
           data-track-index="5" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:9"></div>
      <div id="closing" data-composition-id="closing" data-composition-src="compositions/closing.html" data-start="{fmt(CS)}" data-duration="{fmt(TOTAL - CS)}"
           data-track-index="4" data-track-kind="graphics" data-width="{W}" data-height="{H}" style="z-index:10"></div>
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      tl.fromTo("#rays", {{ rotation: 0 }}, {{ rotation: 30, duration: {fmt(TOTAL)}, ease: "none" }}, 0);
{bokeh_js}
      // device: hidden under the intro, rises in at 2.75 s
      tl.fromTo("#dev", {{ y: 1500, rotationX: 24, scale: 0.9, transformPerspective: 2000 }},
                {{ y: 0, rotationX: 0, scale: 1, duration: 0.9, ease: "power3.out" }}, 2.75);
      // brand mark on top during the website part
      tl.fromTo("#mark-img", {{ opacity: 0, scale: 0.6 }}, {{ opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2)" }}, 3.08);
      tl.to("#mark-img", {{ opacity: 0, duration: 0.3 }}, 24.85);
      // closing: device steps back and tilts under the CTA
      tl.to("#dev", {{ scale: 0.6, y: 400, rotationY: -14, rotationX: 6, transformPerspective: 2000, duration: 0.9, ease: "power3.inOut" }}, 25.0);
{chr(10).join(cam_js)}
      window.__timelines["main"] = tl;
    </script>
  </body>
</html>
"""

os.makedirs(os.path.join(P, "compositions"), exist_ok=True)
open(os.path.join(P, "index.html"), "w").write(index)
for sid, html in scenes.items():
    open(os.path.join(P, "compositions", f"{sid}.html"), "w").write(html)
with open(os.path.join(P, "EDL.md"), "w") as f:
    f.write("| Film (s) | Dur | Source (s) | Speed | Shot |\n|---|---|---|---|---|\n")
    for sid, s, d, src, rate, note in SHOTS:
        f.write(f"| {s:.2f} | {d:.2f} | " + ("19.6 still" if src is None else f"{src:.2f}–{src + d * rate:.2f}") + f" | {rate or '-'}x | {note} |\n")
    f.write("\nRemoved from the 28.9 s recording: 6.4–16.2 s (order form with payment and bank details, menu), "
            "20.4–21.4 s and 22.2–28.9 s (footer, repeat scroll back to the top).\n")
print(f"built {len(SHOTS)} shots, {len(SFX)} sfx, {len(scenes)} scenes; total {TOTAL}s; music={'yes' if os.path.exists(MUSIC) else 'no'}")
