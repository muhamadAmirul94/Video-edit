#!/usr/bin/env python3
"""Celik Kids Promo 02 — "Create, Discover & Play" (fullscreen edition) — generator.

Writes index.html, compositions/*.html, CelikKids_Promo_02_Subtitles.srt, EDL.md
and thumbnail/index.html from the tables below.  Re-run after editing a table:

    python3 tools/build.py

Times are seconds.  VO_* / caption times are positions inside the supplied
ElevenLabs narration; the film plays the narration from OFF seconds.
"""
import json
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.dirname(HERE)
W, H = 1080, 1920
OFF = 0.2
TOTAL = 52.0
END_START = 42.66

SRC_W, SRC_H, CHROME = 1640, 2360, 160      # iPad recording, Safari bar height (source px)
FG = "assets/footage/gameplay2.mp4"          # 1440 wide encode of the 1640x2360 recording
BLUR = "assets/footage/gameplay2-blur.mp4"   # 270x480 blurred cover crop, for the background fill
OLD = "assets/footage/v1-gameplay.mp4"       # earlier real recording (worksheet library only)

# ------------------------------------------------------------------ framing
# How a shot sits on the 1080x1920 canvas.  k = canvas px per source px.
#   cover: zoomed so the footage fills the whole canvas; only decorative edges crop
#   wide : full source width (answer rows reach the edges), blur-fill above/below
def frame(kind, fy=None):
    if kind == "cover":
        k, cx, cy = 0.90, 820, 820
    else:
        k, cx, cy, fy = 1080 / SRC_W, 820, 300, CHROME
    return {"k": k, "left": round(540 - cx * k, 1), "top": round(cy - fy * k, 1),
            "w": round(SRC_W * k, 1), "h": round(SRC_H * k, 1), "clip": round(CHROME * k, 1)}


# ------------------------------------------------------------------ fullscreen shots
# id, out_start, dur, src_in, rate, framing, gameplay-audio level (0 = muted), note
SHOTS = [
    ("f-home",   4.40, 2.00,   0.00, 0.45, frame("wide"),        0,    "Home: Celik Kids hero + Cikgu Celik"),
    ("f-trA",    6.40, 2.80, 166.30, 1.18, frame("cover", 1115), 0.12, "Surih huruf A -> Syabas!"),
    ("f-spiral", 9.20, 2.06, 210.40, 2.10, frame("cover", 1215), 0,    "Surih lingkaran siput (spiral)"),
    ("f-pagar", 11.26, 2.04, 196.00, 2.10, frame("cover", 1215), 0,    "Jejak garisan: pagar"),
    ("f-trR",   13.30, 2.50, 226.00, 2.16, frame("cover", 1115), 0,    "Surih huruf R"),
    ("f-math",  15.80, 0.74, 361.00, 2.16, frame("wide"),        0,    "Nombor 11-20: pick 16"),
    ("f-word",  16.54, 0.82,  96.00, 2.00, frame("wide"),        0,    "Lawan kata: Betul"),
    ("f-grid",  17.36, 2.12,   5.00, 1.00, frame("wide"),        0,    "30 adventure worlds grid"),
    ("f-memory",19.48, 1.32,  74.60, 1.36, frame("wide"),        0.12, "Cari pasangan: Bagus!"),
    ("f-msia",  20.80, 1.80, 252.60, 2.00, frame("wide"),        0,    "Negeri-negeri Malaysia (behind the phone)"),
    ("f-xylo",  22.60, 3.30, 305.00, 1.00, frame("cover", 968),  0.14, "Taman Muzik xylophone"),
    ("f-xylo2", 25.90, 3.26, 308.30, 1.00, frame("cover", 968),  0,    "Xylophone (behind the worksheet tablet)"),
    ("f-stats", 29.16, 3.48,   3.00, 0.46, frame("wide"),        0,    "Pengembara progress: stars, stickers"),
    ("f-flagA", 32.90, 3.36, 274.80, 1.00, frame("wide"),        0.12, "Bendera negeri: Hebat!"),
    ("f-flagB", 36.26, 3.70, 279.60, 1.16, frame("wide"),        0.12, "Bendera negeri: Pandai!"),
    ("f-robot", 39.96, 0.90, 122.90, 1.67, frame("wide"),        0,    "Makmal Robot: Terbaik!"),
    ("f-colour",40.86, 0.90, 143.00, 1.60, frame("wide"),        0,    "Warna-warni: Merah"),
    ("f-adab",  41.76, 0.90,  38.40, 1.50, frame("wide"),        0,    "Adab: Hebat"),
]
SPEED_RAMPS = {  # shot id -> rate lane (t local to the clip): fast trace, then slow to watch it land
    "f-spiral": [(0, 3.0), (0.9, 3.0), (1.4, 1.2), (2.06, 1.2)],
    "f-pagar":  [(0, 2.8), (0.8, 2.8), (1.3, 1.3), (2.04, 1.3)],
}
# camera on the foreground: (time, from, to, origin, dur, ease)
PUNCH = [
    (4.40, 1.10, 1.0, "540px 560px", 0.55, "expo.out"),
    (6.40, 1.08, 1.0, "540px 820px", 0.5, "expo.out"),
    (8.75, 1.0, 1.06, "540px 820px", 0.4, "power2.out"),        # Syabas!
    (9.20, 1.08, 1.0, "540px 820px", 0.45, "expo.out"),
    (11.26, 1.08, 1.0, "540px 820px", 0.45, "expo.out"),
    (13.30, 1.08, 1.0, "540px 820px", 0.45, "expo.out"),
    (15.80, 1.06, 1.0, "540px 700px", 0.3, "expo.out"),
    (16.54, 1.06, 1.0, "540px 700px", 0.3, "expo.out"),
    (17.36, 1.0, 1.12, "540px 700px", 2.1, "power1.inOut"),      # grid glides closer
    (19.48, 1.06, 1.0, "540px 900px", 0.35, "expo.out"),
    (22.60, 1.10, 1.0, "540px 820px", 0.55, "expo.out"),
    (24.30, 1.0, 1.07, "540px 820px", 0.6, "power2.inOut"),
    (29.16, 1.08, 1.0, "540px 900px", 0.5, "expo.out"),
    (30.50, 1.0, 1.10, "540px 1000px", 0.8, "power2.inOut"),     # push into the progress card
    (32.90, 1.06, 1.0, "540px 600px", 0.5, "expo.out"),
    (34.95, 1.0, 1.05, "540px 600px", 0.4, "power2.out"),       # Hebat!
    (36.26, 1.06, 1.0, "540px 600px", 0.45, "expo.out"),
    (39.96, 1.06, 1.0, "540px 700px", 0.3, "expo.out"),
    (40.86, 1.06, 1.0, "540px 700px", 0.3, "expo.out"),
    (41.76, 1.06, 1.0, "540px 700px", 0.3, "expo.out"),
]
SWIPES = [6.40, 13.30, 22.60, 29.16, 32.90]  # branded full-frame swipe covering these cuts

# ------------------------------------------------------------------ headlines (kinetic)
# text, start, end, highlight words.  Sit in the top safe band (y 300-420).
HEADLINES = [
    ("BELAJAR SAMBIL BERMAIN", 4.55, 6.25, ["BERMAIN"]),
    ("LATIH TANGAN ANAK", 6.55, 9.10, ["TANGAN"]),
    ("SERONOK MENYURIH GARISAN", 9.30, 13.20, ["MENYURIH"]),
    ("BELAJAR MENULIS HURUF", 13.42, 15.70, ["HURUF"]),
    ("INTERAKTIF & MENCERIAKAN", 19.55, 20.70, ["MENCERIAKAN"]),
    ("JOM BELAJAR MUZIK", 22.72, 23.95, ["MUZIK"]),
    ("SESUAI UNTUK ANAK 4–6 TAHUN", 24.00, 25.80, ["4–6"]),
    ("MUDAH DIGUNAKAN OLEH IBU BAPA", 29.30, 32.75, ["IBU", "BAPA"]),
    ("KENALI BENDERA NEGERI", 33.02, 36.30, ["BENDERA"]),
    ("BANYAK AKTIVITI DALAM SATU TEMPAT", 40.05, 42.55, ["SATU", "TEMPAT"]),
]

# ------------------------------------------------------------------ narration captions
CAPTIONS = [  # text, vo_start, vo_end, highlight ("@x" = brand chip)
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
PEAK = {"whoosh": 0.162, "whoosh-short": 0.162, "pop": 0.12, "click-soft": 0.073,
        "sparkle": 0.027, "chime": 0.418, "impact-bass-1": 0.073}
SFX_DUR = {"whoosh": 0.57, "whoosh-short": 0.57, "pop": 0.72, "click-soft": 0.37,
           "sparkle": 1.8, "chime": 2.5, "impact-bass-1": 2.12}
SFX = [
    (0.55, "sparkle", 0.25), (4.55, "whoosh", 0.30), (6.40, "whoosh-short", 0.28), (8.90, "sparkle", 0.25),
    (13.30, "whoosh-short", 0.26), (19.95, "sparkle", 0.22), (20.85, "pop", 0.32),
    (22.60, "whoosh", 0.28), (25.95, "whoosh-short", 0.28), (26.25, "pop", 0.30), (29.16, "whoosh", 0.26),
    (32.90, "whoosh-short", 0.26), (34.34, "impact-bass-1", 0.38), (36.66, "pop", 0.30), (38.40, "pop", 0.30),
    (40.05, "click-soft", 0.32), (41.46, "pop", 0.30), (42.66, "whoosh", 0.30), (42.95, "sparkle", 0.28),
    (47.25, "impact-bass-1", 0.32), (48.16, "chime", 0.30),
]
VO_GAIN = 1.585 * 0.84     # +2.5 dB on the supplied MP3 (measured -20.1 LUFS); V1 mix landed at -14.5 LUFS
MUSIC = 0.10 * 0.84        # theme song bed ~10 %
SFX_MASTER = 0.84


def fmt(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def T(v):  # narration time -> film time
    return v + OFF


# ================================================================== shared pieces
BASE_CSS = """
    #root { position: absolute; inset: 0; font-family: 'Nunito', sans-serif; color: #2A1450; }
    .clip { position: absolute; }
    .row { position: absolute; left: 0; width: 1080px; display: flex; justify-content: center; }
    .pill { border-radius: 999px; font-weight: 900; white-space: nowrap; }
    .purple { background: linear-gradient(135deg, #8A4DF0, #6A2FD6); color: #fff; }
    .yellow { background: linear-gradient(135deg, #FFE066, #FFC21F); color: #2A1450; }
    .pink { background: linear-gradient(135deg, #F0509A, #D52C78); color: #fff; }
    .white { background: #fff; color: #2A1450; }
    .glow { box-shadow: 0 0 0 5px rgba(255,255,255,.9), 0 10px 28px rgba(91,44,160,.35), 0 0 46px rgba(255,210,63,.45); }
    .scrim { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(42,20,80,.72), rgba(123,63,228,.62) 55%, rgba(224,54,127,.55)); }
    .device { position: absolute; background: #1B1230; box-shadow: 0 0 0 4px #3A2A5C, 0 40px 90px rgba(20,8,50,.55), 0 0 60px rgba(255,210,63,.25); }
    .device .screen { position: absolute; overflow: hidden; background: #fff; }
    .device .screen video { position: absolute; }
    .device .cam { position: absolute; background: #2E2248; border-radius: 99px; }
"""

SPARK = ('<svg viewBox="0 0 40 40" width="100%" height="100%"><path d="M20 0 C22 13 27 18 40 20 '
         'C27 22 22 27 20 40 C18 27 13 22 0 20 C13 18 18 13 20 0Z" fill="{c}"/></svg>')
ICONS = {
    "star": '<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M50 5 L62 36 L95 38 L69 59 L78 92 L50 73 L22 92 L31 59 L5 38 L38 36Z" fill="#FFD23F" stroke="#fff" stroke-width="6" stroke-linejoin="round"/></svg>',
    "note": '<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M38 12 L84 4 L84 66" fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M38 12 L38 74" stroke="#fff" stroke-width="10" stroke-linecap="round"/><ellipse cx="27" cy="76" rx="16" ry="12" fill="#FF5FA2" stroke="#fff" stroke-width="5"/><ellipse cx="73" cy="68" rx="16" ry="12" fill="#8A4DF0" stroke="#fff" stroke-width="5"/></svg>',
    "pencil": '<svg viewBox="0 0 100 100" width="100%" height="100%"><g transform="rotate(-40 50 50)"><rect x="40" y="8" width="20" height="62" rx="4" fill="#FFC21F" stroke="#fff" stroke-width="5"/><path d="M40 70 L50 92 L60 70Z" fill="#FFE2B8" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><rect x="40" y="8" width="20" height="12" rx="4" fill="#FF5FA2" stroke="#fff" stroke-width="5"/></g></svg>',
    "pin": '<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M50 95 C50 95 18 58 18 38 A32 32 0 0 1 82 38 C82 58 50 95 50 95Z" fill="#E0367F" stroke="#fff" stroke-width="6"/><circle cx="50" cy="38" r="12" fill="#fff"/></svg>',
    "heart": '<svg viewBox="0 0 100 100" width="100%" height="100%"><path d="M50 88 C20 66 6 50 6 32 A20 20 0 0 1 50 22 A20 20 0 0 1 94 32 C94 50 80 66 50 88Z" fill="#FF5FA2" stroke="#fff" stroke-width="6"/></svg>',
}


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


def pop_in(sel, t, d=0.4, s0=0.6, ease="back.out(1.8)"):
    return (f'    tl.fromTo("{sel}", {{ scale: {s0}, opacity: 0, filter: "blur(8px)" }}, '
            f'{{ scale: 1, opacity: 1, filter: "blur(0px)", duration: {d}, ease: "{ease}" }}, {fmt(t)});')


def out(sel, t, d=0.18):
    return (f'    tl.to("{sel}", {{ opacity: 0, filter: "blur(8px)", scale: 0.95, duration: {d}, '
            f'ease: "power2.in" }}, {fmt(t)});')


def counter(sel, t, to, d=0.7, comma=False):
    f = 'Math.round(o.v).toLocaleString("en-US")' if comma else 'Math.round(o.v)'
    return (f'    (function () {{ const el = document.querySelector("{sel}"); const o = {{ v: 0 }};\n'
            f'      tl.fromTo(o, {{ v: 0 }}, {{ v: {to}, duration: {d}, ease: "power2.out", '
            f'onUpdate: () => {{ el.textContent = {f}; }} }}, {fmt(t)}); }})();')


def device_video(vid, src, start, dur, media_start, rate, sw, sh, crop_top_src, src_w=SRC_W, cx_frac=0.5):
    """A <video> cover-filling a device screen of sw x sh, cropping the Safari bar."""
    k = max(sw / src_w, sh / ((SRC_H if src == FG else 2360) - crop_top_src))
    vw, vh = src_w * k, (SRC_H if src == FG else 2360) * k
    left = sw / 2 - cx_frac * vw
    top = -crop_top_src * k
    r = f' data-playback-rate="{rate}"' if rate != 1 else ""
    return (f'<video id="{vid}" class="clip" src="{src}" muted playsinline data-start="{fmt(start)}" '
            f'data-duration="{fmt(dur)}" data-media-start="{fmt(media_start)}"{r} data-track-index="1" '
            f'style="left:{left:.1f}px;top:{top:.1f}px;width:{vw:.1f}px;height:{vh:.1f}px"></video>')


def tablet(id_, x, y, sw, sh, video_html, extra_style=""):
    b = 20
    return (f'<div class="device" id="{id_}" style="left:{x}px;top:{y}px;width:{sw + 2 * b}px;height:{sh + 2 * b}px;'
            f'border-radius:46px;{extra_style}"><div class="cam" style="left:{(sw + 2 * b) / 2 - 5}px;top:7px;width:10px;height:10px"></div>'
            f'<div class="screen" style="left:{b}px;top:{b}px;width:{sw}px;height:{sh}px;border-radius:28px">{video_html}</div></div>')


def phone(id_, x, y, sw, sh, video_html, extra_style=""):
    b = 14
    return (f'<div class="device" id="{id_}" style="left:{x}px;top:{y}px;width:{sw + 2 * b}px;height:{sh + 2 * b}px;'
            f'border-radius:58px;{extra_style}"><div class="screen" style="left:{b}px;top:{b}px;width:{sw}px;height:{sh}px;border-radius:44px">'
            f'{video_html}</div><div class="cam" style="left:{(sw + 2 * b) / 2 - 48}px;top:{b + 12}px;width:96px;height:26px;background:#0B0716"></div></div>')


def confetti(prefix, t, n, cx, cy, spread=520, seed=1):
    """Light confetti burst: deterministic pieces that pop up and fall."""
    rnd = random.Random(seed)
    cols = ["#FFD23F", "#FF5FA2", "#8A4DF0", "#33C6D6", "#FFFFFF"]
    els, js = [], []
    for i in range(n):
        pid = f"{prefix}{i}"
        w, h = rnd.choice([(14, 8), (10, 10), (16, 7)])
        rr = "50%" if w == h else "3px"
        els.append(f'<div id="{pid}" style="position:absolute;left:{cx}px;top:{cy}px;width:{w}px;height:{h}px;'
                   f'border-radius:{rr};background:{rnd.choice(cols)}"></div>')
        dx = rnd.uniform(-spread / 2, spread / 2)
        up = rnd.uniform(160, 380)
        fall = rnd.uniform(260, 520)
        rot = rnd.uniform(-540, 540)
        d1, d2 = rnd.uniform(0.3, 0.45), rnd.uniform(0.8, 1.2)
        js.append(f'    tl.fromTo("#{pid}", {{ x: 0, y: 0, rotation: 0, opacity: 1 }}, {{ keyframes: ['
                  f'{{ x: {dx * 0.6:.0f}, y: {-up:.0f}, rotation: {rot * 0.4:.0f}, opacity: 1, duration: {d1:.2f}, ease: "power2.out" }}, '
                  f'{{ x: {dx:.0f}, y: {fall - up:.0f}, rotation: {rot:.0f}, opacity: 0, duration: {d2:.2f}, ease: "power1.in" }}] }}, {fmt(t)});')
    return "".join(els), "\n".join(js)


scenes = {}

# ================================================================== HERO (tablet reveal, 0 - 4.9)
HERO_D = 4.9
tw, th = 700, 930
tx, ty = (W - tw - 40) / 2, 560
hero_vid = device_video("hr-v", FG, 0, HERO_D, 299.0, 1.0, tw, th, CHROME, cx_frac=0.5)
c_el, c_js = confetti("hr-c", 0.35, 22, 540, 760, 820, seed=3)
scenes["hero"] = scene("hero", HERO_D, """
    #hr-bg { position: absolute; inset: 0; background: radial-gradient(circle at 50% 38%, #FFE7A8 0%, #FDE4F2 32%, #E7DAFF 62%, #CDB4FF 100%); }
    #hr-ray { position: absolute; left: 540px; top: 1000px; width: 1600px; height: 1600px; margin: -800px 0 0 -800px; border-radius: 50%;
              background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.28) 0deg 8deg, rgba(255,255,255,0) 8deg 20deg); }
    .hr-l { position: absolute; left: 0; width: 1080px; text-align: center; font-weight: 900; line-height: 1; }
    #hr-l1 { top: 300px; font-size: 92px; color: #fff; -webkit-text-stroke: 14px #4B1FA0; paint-order: stroke fill;
             text-shadow: 0 10px 0 rgba(75,31,160,.35), 0 0 40px rgba(255,255,255,.6); }
    #hr-l2 { top: 410px; font-size: 92px; color: #FFD23F; -webkit-text-stroke: 14px #4B1FA0; paint-order: stroke fill;
             text-shadow: 0 10px 0 rgba(75,31,160,.35), 0 0 40px rgba(255,210,63,.6); }
    .w { display: inline-block; }
""", "\n".join([
    clip("hr-bgc", 0, HERO_D, '<div id="hr-bg"></div><div id="hr-ray"></div>', "", "inset:0", "data-layout-ignore"),
    '    <div id="hr-dev" style="position:absolute;inset:0" data-layout-allow-overflow>' + tablet("hr-tab", tx, ty, tw, th, hero_vid) + '</div>',
    clip("hr-conf", 0.3, 2.2, c_el, "", "inset:0", "data-layout-ignore"),
    clip("hr-t1", 0, 4.45, '<div class="hr-l" id="hr-l1"><span class="w" id="hr-w1">JOM</span> <span class="w" id="hr-w2">TEROKAI</span></div>', "", "inset:0"),
    clip("hr-t2", 0, 4.45, '<div class="hr-l" id="hr-l2"><span class="w" id="hr-w3">DUNIA</span> <span class="w" id="hr-w4">CELIK</span> <span class="w" id="hr-w5">KIDS!</span></div>', "", "inset:0"),
]), "\n".join([
    # tablet already on screen at frame 0 (thumbnail), tilted; it settles flat — the reveal
    f'    tl.fromTo("#hr-tab", {{ rotationX: 18, rotationZ: -4, y: 60, scale: 0.92, transformPerspective: 1600, transformOrigin: "50% 100%" }}, '
    f'{{ rotationX: 0, rotationZ: -2, y: 0, scale: 1, duration: 0.9, ease: "power3.out" }}, 0);',
    '    tl.fromTo("#hr-ray", { rotation: 0 }, { rotation: 40, duration: 4.9, ease: "none" }, 0);',
    *[f'    tl.fromTo("#hr-w{i}", {{ y: 0, scale: 1 }}, {{ keyframes: [{{ y: -18, scale: 1.08, duration: 0.14, ease: "power2.out" }}, '
      f'{{ y: 0, scale: 1, duration: 0.22, ease: "back.out(3)" }}], immediateRender: false }}, {0.08 + i * 0.09:.2f});'
      for i in range(1, 6)],
    c_js,
    # zoom through the tablet screen into the fullscreen film
    '    tl.to("#hr-tab", { scale: 2.3, rotationZ: 0, y: -140, duration: 0.55, ease: "power3.in" }, 4.3);',
    '    tl.to("#hr-tab", { opacity: 0, duration: 0.2, ease: "power1.in" }, 4.62);',
    '    tl.to("#hr-l1, #hr-l2", { y: -80, opacity: 0, filter: "blur(10px)", duration: 0.25, ease: "power2.in" }, 4.2);',
    '    tl.to("#hr-bg, #hr-ray", { opacity: 0, duration: 0.3, ease: "power1.in" }, 4.55);',
]))

# ================================================================== PHONE pop-in (20.8 - 22.6)
PH_S, PH_D = 20.80, 1.80
psw, psh = 380, 780
ph_vid = device_video("ph-v", FG, 0, PH_D, 252.6, 2.0, psw, psh, CHROME, cx_frac=0.5)
scenes["phone"] = scene("phone", PH_D, """
    #ph-h { top: 300px; }
    #ph-h .pill { font-size: 46px; padding: 14px 34px; }
    .stk { position: absolute; }
""", "\n".join([
    clip("ph-scr", 0, PH_D, "", "scrim", "", "data-layout-ignore"),
    '    <div id="ph-dev" style="position:absolute;inset:0" data-layout-allow-overflow>' + phone("ph-ph", (W - psw - 28) / 2, 420, psw, psh, ph_vid) + '</div>',
    clip("ph-h", 0.12, PH_D - 0.12, '<div class="pill yellow glow" id="ph-hc">KENALI NEGERI-NEGERI MALAYSIA</div>', "row"),
    clip("ph-pin", 0.35, PH_D - 0.35, ICONS["pin"], "stk", "left:770px;top:520px;width:110px;height:110px", "data-layout-ignore"),
    clip("ph-st", 0.5, PH_D - 0.5, ICONS["star"], "stk", "left:190px;top:900px;width:90px;height:90px", "data-layout-ignore"),
]), "\n".join([
    '    tl.fromTo("#ph-scr", { opacity: 0 }, { opacity: 1, duration: 0.25, ease: "power2.out" }, 0);',
    '    tl.fromTo("#ph-ph", { scale: 0.3, y: 260, rotation: 12, opacity: 0 }, { scale: 1, y: 0, rotation: 3, opacity: 1, duration: 0.5, ease: "back.out(1.6)" }, 0);',
    pop_in("#ph-hc", 0.12, 0.35, 0.6),
    '    tl.fromTo("#ph-pin", { scale: 0, rotation: -30 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.5)" }, 0.35);',
    '    tl.fromTo("#ph-st", { scale: 0, rotation: 40 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.5)" }, 0.5);',
    '    tl.to("#ph-ph", { scale: 0.85, y: -60, opacity: 0, duration: 0.25, ease: "power3.in" }, 1.55);',
    out("#ph-hc, #ph-pin, #ph-st", 1.55, 0.2),
    '    tl.to("#ph-scr", { opacity: 0, duration: 0.25, ease: "power1.in" }, 1.55);',
]))

# ================================================================== WORKSHEETS tablet (25.9 - 29.16), earlier real recording
SH_S, SH_D = 25.90, 3.26
ssw, ssh = 470, 610
sh_vid = device_video("sh-v", OLD, 0, SH_D, 202.5, 1.0, ssw, ssh, 225, cx_frac=0.5)
scenes["sheets"] = scene("sheets", SH_D, """
    .stat { position: absolute; left: 0; width: 1080px; top: 290px; display: flex; flex-direction: column; align-items: center; }
    .num { font-size: 150px; line-height: .95; font-weight: 900; color: #FFD23F; -webkit-text-stroke: 12px #4B1FA0; paint-order: stroke fill;
           text-shadow: 0 0 40px rgba(255,210,63,.6); }
    .lab { font-size: 48px; padding: 10px 32px; margin-top: 8px; }
    .stk { position: absolute; }
""", "\n".join([
    clip("sh-scr", 0, SH_D, "", "scrim", "", "data-layout-ignore"),
    '    <div id="sh-dev" style="position:absolute;inset:0" data-layout-allow-overflow>' + tablet("sh-tab", (W - ssw - 40) / 2, 560, ssw, ssh, sh_vid) + '</div>',
    clip("sh-s", T(26.48) - SH_S, SH_S + SH_D - T(26.48),
         '<div class="stat" id="sh-sc"><div class="num"><span id="sh-n">0</span>+</div>'
         '<div class="pill white lab glow">LEMBARAN KERJA</div></div>', "", "inset:0"),
    clip("sh-p", T(28.40) - SH_S, SH_S + SH_D - T(28.40), '<div class="pill pink glow" id="sh-pc" style="font-size:44px;padding:12px 32px">BOLEH DICETAK</div>', "row", "top:1080px"),
    clip("sh-pen", 0.5, SH_D - 0.5, ICONS["pencil"], "stk", "left:800px;top:600px;width:120px;height:120px", "data-layout-ignore"),
    clip("sh-star", 0.7, SH_D - 0.7, ICONS["star"], "stk", "left:150px;top:980px;width:96px;height:96px", "data-layout-ignore"),
]), "\n".join([
    '    tl.fromTo("#sh-scr", { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "power2.out" }, 0);',
    '    tl.fromTo("#sh-tab", { x: 700, rotation: 14, opacity: 0 }, { x: 0, rotation: -3, opacity: 1, duration: 0.55, ease: "power3.out" }, 0);',
    pop_in("#sh-sc", T(26.48) - SH_S, 0.4, 0.5), counter("#sh-n", T(26.48) - SH_S, 1000, 0.7, comma=True),
    '    tl.fromTo("#sh-pc", { scale: 1.6, rotation: -8, opacity: 0 }, { scale: 1, rotation: -3, opacity: 1, duration: 0.3, ease: "back.out(2.4)" }, ' + fmt(T(28.40) - SH_S) + ');',
    '    tl.fromTo("#sh-pen", { scale: 0, rotation: -40 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.5)" }, 0.5);',
    '    tl.fromTo("#sh-star", { scale: 0, rotation: 40 }, { scale: 1, rotation: 0, duration: 0.4, ease: "back.out(2.5)" }, 0.7);',
    '    tl.to("#sh-tab", { x: -700, rotation: -12, opacity: 0, duration: 0.3, ease: "power3.in" }, ' + fmt(SH_D - 0.3) + ');',
    out("#sh-sc, #sh-pc, #sh-pen, #sh-star", SH_D - 0.3, 0.2),
    '    tl.to("#sh-scr", { opacity: 0, duration: 0.25 }, ' + fmt(SH_D - 0.28) + ');',
]))

# ================================================================== PRICE (over the flag quiz, 32.9 - 39.96)
PS, PD = 32.90, 39.96 - 32.90
scenes["price"] = scene("price", PD, """
    #pr-p { top: 1030px; align-items: center; }
    .rm { font-size: 112px; line-height: 1; font-weight: 900; color: #FFD23F; -webkit-text-stroke: 13px #4B1FA0; paint-order: stroke fill;
          text-shadow: 0 0 46px rgba(255,210,63,.7), 0 10px 0 rgba(75,31,160,.35); }
    .sah { font-size: 44px; padding: 6px 26px; margin-left: 14px; }
    .term { font-size: 50px; padding: 14px 38px; }
""", "\n".join([
    clip("pr-p", T(33.94) - PS, PD - (T(33.94) - PS),
         '<div id="pr-pc" style="display:flex;align-items:center"><div class="rm">RM39.90</div>'
         '<div class="pill pink sah glow" id="pr-sh">SAHAJA!</div></div>', "row"),
    clip("pr-t1", T(36.26) - PS, T(38.00) - T(36.26) - 0.02, '<div class="pill yellow term glow" id="pr-t1c">BAYAR SEKALI</div>', "row", "top:306px"),
    clip("pr-t2", T(38.00) - PS, PD - (T(38.00) - PS), '<div class="pill pink term glow" id="pr-t2c" style="font-size:44px">TIADA LANGGANAN BULANAN</div>', "row", "top:306px"),
]), "\n".join([
    pop_in("#pr-pc", T(33.94) - PS, 0.45, 0.3, "back.out(2)"),
    '    tl.fromTo("#pr-sh", { scale: 1.8, rotation: -10, opacity: 0 }, { scale: 1, rotation: -4, opacity: 1, duration: 0.3, ease: "back.out(2.4)" }, ' + fmt(T(34.82) - PS) + ');',
    pop_in("#pr-t1c", T(36.26) - PS, 0.32, 0.5),
    out("#pr-t1c", T(38.00) - PS - 0.16, 0.14),
    pop_in("#pr-t2c", T(38.00) - PS, 0.32, 0.5),
    out("#pr-pc, #pr-t2c", PD - 0.2, 0.18),
]))

# ================================================================== FX: headlines, stickers, confetti, swipes, demo chip
fx_body, fx_js = [], []
for i, (text, s, e, hl) in enumerate(HEADLINES):
    words = text.split(" ")
    spans = " ".join(f'<span class="hw{" hl" if w in hl else ""}" id="hl{i}w{j}">{w}</span>' for j, w in enumerate(words))
    fs_ = 54 if len(text) <= 24 else (46 if len(text) <= 30 else 40)
    fx_body.append(clip(f"hl{i}", s, e - s, f'<div class="head" id="hl{i}c" style="font-size:{fs_}px">{spans}</div>', "row", "top:306px"))
    fx_js.append(f'    tl.fromTo("#hl{i}c", {{ scale: 0.85, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.3, ease: "back.out(1.8)" }}, {fmt(s)});')
    for j in range(len(words)):
        fx_js.append(f'    tl.fromTo("#hl{i}w{j}", {{ y: 34, opacity: 0, rotation: -6 }}, {{ y: 0, opacity: 1, rotation: 0, duration: 0.3, '
                     f'ease: "back.out(2.2)" }}, {fmt(s + 0.06 + j * 0.07)});')
    fx_js.append(out(f"#hl{i}c", e - 0.18, 0.16))

STICKERS = [  # icon, x, y, size, in, out
    ("pencil", 820, 450, 130, 6.70, 9.05),
    ("pencil", 110, 470, 110, 9.45, 13.15), ("star", 880, 1020, 84, 11.4, 13.15),
    ("heart", 860, 470, 96, 19.6, 20.7),
    ("note", 110, 500, 120, 22.85, 25.8), ("note", 840, 560, 104, 23.25, 25.8), ("star", 880, 1010, 80, 24.6, 25.8),
    ("star", 130, 520, 92, 29.5, 32.7),
    ("pin", 860, 480, 104, 33.2, 39.8), ("star", 130, 640, 84, 35.0, 36.15), ("star", 870, 700, 84, 39.0, 39.8),
]
for i, (ic, x, y, sz, a, b) in enumerate(STICKERS):
    fx_body.append(clip(f"st{i}", a, b - a, ICONS[ic], "stk", f"left:{x}px;top:{y}px;width:{sz}px;height:{sz}px", "data-layout-ignore"))
    fx_js.append(f'    tl.fromTo("#st{i}", {{ scale: 0, rotation: {-35 if i % 2 else 35} }}, {{ scale: 1, rotation: 0, duration: 0.42, ease: "back.out(2.6)" }}, {fmt(a)});')
    fx_js.append(f'    tl.to("#st{i}", {{ scale: 0, opacity: 0, duration: 0.16, ease: "power2.in" }}, {fmt(b - 0.16)});')

for n, (t, cx, cy, seed) in enumerate([(8.85, 540, 700, 11), (19.95, 540, 720, 12), (34.95, 540, 520, 13), (39.05, 540, 520, 14)]):
    el, js = confetti(f"cf{n}-", t, 24, cx, cy, 760, seed)
    fx_body.append(clip(f"cf{n}", t, 1.75, el, "", "inset:0", "data-layout-ignore"))
    fx_js.append(js)

for i, t in enumerate(SWIPES):
    fx_body.append(clip(f"sw{i}", t - 0.25, 0.5, f'<div class="swipe" id="sw{i}c"></div>', "", "inset:0", "data-layout-ignore"))
    fx_js.append(f'    tl.fromTo("#sw{i}c", {{ x: -1900, skewX: -14 }}, {{ x: 1900, skewX: -14, duration: 0.5, ease: "power2.inOut" }}, {fmt(t - 0.25)});')

fx_body.append(clip("demo", 40.55, 42.66 - 40.55,
                    '<div class="pill yellow glow" id="democ" style="font-size:42px;padding:12px 32px">CUBA DEMO PERCUMA · celikkids.net</div>', "row", "top:1010px"))
fx_js.append(pop_in("#democ", 40.55, 0.35, 0.6, "back.out(2.2)"))
fx_js.append(out("#democ", 42.66 - 0.18, 0.15))

scenes["fx"] = scene("fx", END_START, """
    .head { font-size: 54px; font-weight: 900; color: #fff; padding: 14px 36px; border-radius: 999px;
            background: linear-gradient(135deg, rgba(138,77,240,.96), rgba(106,47,214,.96));
            box-shadow: 0 0 0 5px rgba(255,255,255,.92), 0 14px 34px rgba(42,20,80,.38), 0 0 50px rgba(255,210,63,.4);
            white-space: nowrap; }
    .hw { display: inline-block; }
    .hl { color: #FFD23F; }
    .stk { position: absolute; filter: drop-shadow(0 8px 14px rgba(42,20,80,.35)); }
    .swipe { position: absolute; top: -200px; left: -400px; width: 1800px; height: 2400px;
             background: linear-gradient(90deg, rgba(138,77,240,0) 0%, #8A4DF0 18%, #FF5FA2 50%, #FFD23F 82%, rgba(255,210,63,0) 100%); }
""", "\n".join(fx_body), "\n".join(fx_js))

# ================================================================== END CARD (42.66 - 52)
ES, ED = END_START, TOTAL - END_START
etw, eth = 420, 560          # tablet screen
epw, eph = 230, 480          # phone screen
end_tab_v = device_video("ec-tv", FG, 0, ED, 211.0, 1.0, etw, eth, CHROME)
end_ph_v = device_video("ec-pv", FG, 0, ED, 264.4, 1.0, epw, eph, CHROME)
STATS = [("379", "PERMAINAN PENDIDIKAN", "purple"), ("30", "DUNIA PEMBELAJARAN", "pink"),
         ("1,000+", "LEMBARAN KERJA", "purple"), ("4–6", "TAHUN · UNTUK ANAK", "pink")]
B = 4.5    # phase B (offer) starts, local seconds
ec_conf, ec_conf_js = confetti("ec-cf", B + 1.5, 30, 540, 1100, 900, seed=21)
scenes["endcard"] = scene("endcard", ED, """
    #ec-bg { position: absolute; inset: 0; background: radial-gradient(circle at 50% 42%, #FFF1C2 0%, #FDE4F2 30%, #E9DCFF 62%, #C9AEFF 100%); }
    #ec-ray { position: absolute; left: 540px; top: 640px; width: 1700px; height: 1700px; margin: -850px 0 0 -850px; border-radius: 50%;
              background: repeating-conic-gradient(from 0deg, rgba(255,255,255,.3) 0deg 7deg, rgba(255,255,255,0) 7deg 18deg); }
    #ec-logo { top: 96px; }
    #ec-logo img { height: 124px; border-radius: 28px; box-shadow: 0 12px 30px rgba(91,44,160,.3); }
    .stats { position: absolute; left: 36px; width: 1008px; top: 244px; display: grid; grid-template-columns: 1fr 1fr; gap: 12px 16px; }
    .sc { display: flex; align-items: center; gap: 12px; padding: 8px 18px 8px 10px; border-radius: 999px; background: #fff;
          box-shadow: 0 8px 20px rgba(91,44,160,.22); font-weight: 900; font-size: 28px; color: #2A1450; white-space: nowrap; justify-content: flex-start; }
    .sc b { display: inline-flex; align-items: center; justify-content: center; min-width: 80px; height: 54px; padding: 0 12px;
            border-radius: 999px; color: #fff; font-size: 32px; }
    .sc b.purple { background: linear-gradient(135deg, #8A4DF0, #6A2FD6); } .sc b.pink { background: linear-gradient(135deg, #F0509A, #D52C78); }
    #ec-devs { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
    .rm { top: 790px; font-size: 84px; font-weight: 900; color: #FFD23F; -webkit-text-stroke: 11px #4B1FA0; paint-order: stroke fill;
          text-shadow: 0 0 40px rgba(255,210,63,.7); }
    .terms { top: 898px; font-size: 32px; font-weight: 900; color: #4B1FA0; }
    .jom { top: 950px; font-size: 44px; font-weight: 900; color: #fff; -webkit-text-stroke: 9px #E0367F; paint-order: stroke fill; }
    .btn { top: 1010px; }
    .btn .pill { font-size: 42px; padding: 12px 40px; box-shadow: 0 8px 0 #D9A400, 0 0 0 5px #fff, 0 0 40px rgba(255,210,63,.6); }
    .url { top: 1100px; }
    .url .pill { font-size: 66px; padding: 14px 50px; box-shadow: 0 10px 0 #4B1FA0, 0 0 0 6px #fff, 0 20px 50px rgba(91,44,160,.4); }
    .sp { position: absolute; }
""", "\n".join([
    clip("ec-bgc", 0, ED, '<div id="ec-bg"></div><div id="ec-ray"></div>', "", "inset:0", "data-layout-ignore"),
    '    <div id="ec-devs" data-layout-allow-overflow>' + tablet("ec-tab", 150, 470, etw, eth, end_tab_v, "")
    + phone("ec-ph", 640, 560, epw, eph, end_ph_v, "") + '</div>',
    clip("ec-logo", 0.05, ED - 0.05, '<img id="ec-logoi" src="assets/img/logo-app.png" alt="Celik Kids">', "row"),
    clip("ec-stats", 0.5, ED - 0.5, '<div class="stats">' + "".join(
        f'<div class="sc" id="ec-s{i}"><b class="{c}">{n}</b><span>{l}</span></div>' for i, (n, l, c) in enumerate(STATS)) + '</div>', "", "inset:0"),
    clip("ec-rm", B + 0.05, ED - B - 0.05, '<div id="ec-rmc">RM39.90 SAHAJA!</div>', "row rm"),
    clip("ec-terms", B + 0.35, ED - B - 0.35, '<div id="ec-tc">BAYAR SEKALI • TIADA LANGGANAN BULANAN</div>', "row terms"),
    clip("ec-jom", B + 0.6, ED - B - 0.6, '<div id="ec-jc">JOM CUBA SEKARANG!</div>', "row jom"),
    clip("ec-btn", B + 0.8, ED - B - 0.8, '<div class="pill yellow" id="ec-bc">CUBA DEMO PERCUMA</div>', "row btn"),
    clip("ec-url", B + 1.0, ED - B - 1.0, '<div class="pill purple" id="ec-uc">celikkids.net</div>', "row url"),
    clip("ec-cf", B + 1.5, 1.8, ec_conf, "", "inset:0", "data-layout-ignore"),
    *[clip(f"ec-sp{i}", t, ED - t, SPARK.format(c=c), "sp", f"left:{x}px;top:{y}px;width:{s}px;height:{s}px", "data-layout-ignore")
      for i, (x, y, s, c, t) in enumerate([(90, 140, 50, "#FFD23F", 0.3), (950, 120, 40, "#FF5FA2", 0.5),
                                            (70, 700, 44, "#8A4DF0", 0.9), (980, 640, 56, "#FFD23F", 1.1),
                                            (110, 1160, 40, "#FF5FA2", B + 1.2), (940, 1180, 46, "#8A4DF0", B + 1.3)])],
]), "\n".join([
    '    tl.fromTo("#ec-ray", { rotation: 0 }, { rotation: 50, duration: ' + fmt(ED) + ', ease: "none" }, 0);',
    pop_in("#ec-logoi", 0.05, 0.5, 0.4, "back.out(1.8)"),
    '    tl.fromTo("#ec-tab", { x: -600, rotation: -16, opacity: 0 }, { x: 0, rotation: -5, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.15);',
    '    tl.fromTo("#ec-ph", { x: 500, rotation: 18, opacity: 0 }, { x: 0, rotation: 6, opacity: 1, duration: 0.6, ease: "power3.out" }, 0.35);',
    *[pop_in(f"#ec-s{i}", 0.5 + i * 0.28, 0.35, 0.5) for i in range(4)],
    # phase B: devices step back and up, the offer takes the lower half
    f'    tl.to("#ec-devs", {{ scale: 0.52, y: -12, transformOrigin: "50% 470px", duration: 0.55, ease: "power3.inOut" }}, {fmt(B - 0.1)});',
    pop_in("#ec-rmc", B + 0.05, 0.45, 0.3, "back.out(2)"),
    pop_in("#ec-tc", B + 0.35, 0.35, 0.7),
    '    tl.fromTo("#ec-jc", { y: 30, opacity: 0, rotation: -4 }, { y: 0, opacity: 1, rotation: -2, duration: 0.35, ease: "back.out(2.4)" }, ' + fmt(B + 0.6) + ');',
    pop_in("#ec-bc", B + 0.8, 0.35, 0.6),
    '    tl.fromTo("#ec-uc", { scale: 1.7, opacity: 0 }, { scale: 1, opacity: 1, duration: 0.45, ease: "back.out(2.2)" }, ' + fmt(B + 1.0) + ');',
    ec_conf_js,
    *[f'    tl.fromTo("#ec-sp{i}", {{ scale: 0, rotation: -40 }}, {{ scale: 1, rotation: 0, duration: 0.35, ease: "back.out(2)" }}, {fmt(t)});'
      for i, t in enumerate([0.3, 0.5, 0.9, 1.1, B + 1.2, B + 1.3])],
]))

# ================================================================== CAPTIONS (mobile-safe: bottom edge at y 1240)
def cap_html(text, hl):
    brand = [h[1:] for h in hl if h.startswith("@")]
    words = [h for h in hl if not h.startswith("@")]
    if brand:
        pre, post = text.split(brand[0], 1)
        return (pre + f'<span class="brand">{brand[0]}</span>' + post).strip()
    return " ".join(f'<span class="hl">{w}</span>' if w in words else w for w in text.split(" "))


groups = []
for i, (text, s, e, hl) in enumerate(CAPTIONS):
    start = 0.0 if i == 0 else s + OFF - 0.05
    nxt = CAPTIONS[i + 1][1] + OFF - 0.05 if i + 1 < len(CAPTIONS) else TOTAL
    end = min(e + OFF + 0.3, nxt)
    groups.append((f"cp-{i:02d}", text, round(start, 3), round(end, 3), hl))

scenes["captions"] = scene("captions", TOTAL, """
    .cap { position: absolute; left: 70px; width: 940px; bottom: 680px; display: flex; justify-content: center; text-align: center; }
    .cap > div { font-size: 60px; line-height: 1.12; font-weight: 900; color: #fff;
                 -webkit-text-stroke: 11px #2A1450; paint-order: stroke fill;
                 text-shadow: 0 6px 0 rgba(42,20,80,.5), 0 0 24px rgba(42,20,80,.35); }
    .hl { color: #FFD23F; }
    .brand { color: #fff; background: linear-gradient(135deg, #8A4DF0, #6A2FD6); border-radius: 18px; padding: 0 16px;
             -webkit-text-stroke: 0; text-shadow: none; box-shadow: 0 6px 0 #4B1FA0; }
""", "\n".join(clip(g, s, e - s, f'<div id="{g}t">{cap_html(t, hl)}</div>', "cap") for g, t, s, e, hl in groups),
    "\n".join(('' if s == 0 else
               f'    tl.fromTo("#{g}t", {{ scale: 0.88, opacity: 0 }}, {{ scale: 1, opacity: 1, duration: 0.16, ease: "back.out(2)" }}, {fmt(s)});\n')
              + f'    tl.to("#{g}t", {{ opacity: 0, duration: 0.08, ease: "power2.in" }}, {fmt(e - 0.08)});'
              for g, t, s, e, hl in groups))

# ================================================================== index.html
HOSTS = [  # id, start, dur, z
    ("hero", 0, HERO_D, 12), ("phone", PH_S, PH_D, 12), ("sheets", SH_S, SH_D, 12),
    ("price", PS, PD, 13), ("fx", 0, END_START, 14), ("endcard", ES, ED, 12), ("captions", 0, TOTAL, 30),
]
fg_html, bg_html, audio = [], [], []
for sid, s, d, src, rate, fr, lvl, note in SHOTS:
    r = f' data-playback-rate="{rate}"' if rate != 1.0 else ""
    ramp = ""
    if sid in SPEED_RAMPS:
        lane = {"version": 1, "lanes": [{"target": "rate", "points": [{"t": t, "v": v} for t, v in SPEED_RAMPS[sid]]}]}
        ramp = f' data-automation="{json.dumps(lane).replace(chr(34), "&quot;")}"'
    common = f'muted playsinline data-start="{fmt(s)}" data-duration="{fmt(d)}" data-media-start="{fmt(src)}"{r}{ramp}'
    fg_html.append(f'          <!-- {note} -->\n          <video id="{sid}" class="clip fgv" src="{FG}" {common} data-track-index="0" '
                   f'style="left:{fr["left"]}px;top:{fr["top"]}px;width:{fr["w"]}px;height:{fr["h"]}px;'
                   f'clip-path:inset({fr["clip"]}px 0 0 0 round 36px 36px 0 0)"></video>')
    bg_html.append(f'          <video id="b{sid}" class="clip bgv" src="{BLUR}" {common} data-track-index="1"></video>')
    if lvl:
        audio.append(f'      <audio id="ga-{sid[2:]}" src="assets/audio/gameplay2-audio.m4a" data-start="{fmt(s)}" data-duration="{fmt(d)}" '
                     f'data-media-start="{fmt(src)}"{r}{ramp} data-volume="{lvl}" data-fade-in="0.08" data-fade-out="0.12" data-track-index="5"></audio>')
# hook tablet + end-card gameplay sound, lightly
audio.append('      <audio id="ga-hero" src="assets/audio/gameplay2-audio.m4a" data-start="0" data-duration="4.4" data-media-start="299" '
             'data-volume="0.10" data-fade-out="0.4" data-track-index="5"></audio>')

music_lane = {"version": 1, "lanes": [{"target": "volume", "points": [
    {"t": 0, "v": MUSIC}, {"t": 47.3, "v": MUSIC}, {"t": 47.9, "v": 0.24}, {"t": 50.6, "v": 0.24}, {"t": TOTAL, "v": 0.0}]}]}
audio = [
    f'      <!-- Official narration: the supplied ElevenLabs MP3, unedited apart from +2.5 dB -->\n'
    f'      <audio id="vo" src="assets/audio/voiceover.mp3" data-start="{OFF}" data-duration="47.386" data-volume="{VO_GAIN:.3f}" data-track-index="2"></audio>',
    f'      <!-- Celik Kids theme song as a low bed -->\n'
    f'      <audio id="music" src="assets/audio/theme-song.m4a" data-start="0" data-duration="{fmt(TOTAL)}" data-media-start="16.4" '
    f'data-volume="1" data-fade-in="0.3" data-track-index="3" data-automation="{json.dumps(music_lane).replace(chr(34), "&quot;")}"></audio>',
] + audio
lanes = {}
for i, (t, f, vol) in enumerate(SFX):
    st = max(0.0, t + 0.033 - PEAK[f])
    tr = 6 if lanes.get(6, -1) <= st else 7
    lanes[tr] = st + SFX_DUR[f]
    audio.append(f'      <audio id="sfx-{i + 1:02d}" src="assets/sfx/{f}.mp3" data-start="{fmt(st)}" data-duration="{fmt(SFX_DUR[f])}" '
                 f'data-volume="{vol * SFX_MASTER:.3f}" data-track-index="{tr}"></audio>')

hosts = [f'      <div id="{h}" data-composition-id="{h}" data-composition-src="compositions/{h}.html" data-start="{fmt(s)}" '
         f'data-duration="{fmt(d)}" data-track-index="{8 if h != "captions" else 9}" data-track-kind="{"captions" if h == "captions" else "graphics"}" '
         f'data-width="{W}" data-height="{H}" style="z-index:{z}"></div>' for h, s, d, z in HOSTS]

punch_js = []
for t, a, b, o, d, e in PUNCH:
    punch_js.append(f'      tl.fromTo("#fscam", {{ scale: {a}, transformOrigin: "{o}" }}, {{ scale: {b}, duration: {d}, ease: "{e}", immediateRender: false }}, {fmt(t)});')
    # parallax: the blurred fill moves less than the foreground
    a2, b2 = 1 + (a - 1) * 0.4, 1 + (b - 1) * 0.4
    punch_js.append(f'      tl.fromTo("#bgcam", {{ scale: {a2:.3f} }}, {{ scale: {b2:.3f}, duration: {d:.2f}, ease: "{e}", immediateRender: false }}, {fmt(t)});')

rnd = random.Random(7)
star_layers = []
for li, (n, size, op, drift) in enumerate([(10, 18, .55, -90), (8, 28, .75, -200), (6, 40, .9, -360)]):
    stars = "".join(
        f'<div class="fs" style="left:{rnd.uniform(20, 1040):.0f}px;top:{rnd.uniform(40, 2200):.0f}px;width:{size}px;height:{size}px;opacity:{op}">'
        f'{SPARK.format(c=rnd.choice(["#FFD23F", "#FFFFFF", "#FF9FCB", "#C9AEFF"]))}</div>' for _ in range(n))
    star_layers.append((f"stars{li}", stars, drift))

index = f"""<!doctype html>
<html lang="ms" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={W}, height={H}" />
    <!-- Celik Kids Promo 02 (fullscreen). Generated by tools/build.py: edit the tables there and re-run. -->
    <script src="assets/vendor/gsap.min.js"></script>
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: {W}px; height: {H}px; overflow: hidden; background: #E9DCFF; }}
      #root {{ width: 100%; height: 100%; position: relative; }}
      #base {{ position: absolute; inset: 0; z-index: 0; background: linear-gradient(165deg, #FDE4F2 0%, #E9DCFF 50%, #FFF1C2 100%); }}
      #bgcam {{ position: absolute; inset: 0; z-index: 1; overflow: hidden; }}
      #bgcam video {{ position: absolute; left: 0; top: 0; width: {W}px; height: {H}px; object-fit: cover; }}
      #tint {{ position: absolute; inset: 0; z-index: 2;
               background: linear-gradient(180deg, rgba(106,47,214,.40) 0%, rgba(138,77,240,.18) 30%, rgba(255,95,162,.16) 75%, rgba(255,194,31,.30) 100%); }}
      .layer {{ position: absolute; left: 0; top: 0; width: {W}px; height: 2400px; z-index: 3; }}
      .fs {{ position: absolute; filter: drop-shadow(0 0 8px rgba(255,255,255,.7)); }}
      #fscam {{ position: absolute; inset: 0; z-index: 4; overflow: hidden; }}
      #fscam video {{ position: absolute; box-shadow: 0 -10px 40px rgba(42,20,80,.25); }}
      #brand {{ position: absolute; left: 0; width: {W}px; top: 46px; display: flex; justify-content: center; z-index: 9; }}
      #brand img {{ height: 88px; border-radius: 24px; box-shadow: 0 10px 26px rgba(42,20,80,.35); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{fmt(TOTAL)}" data-width="{W}" data-height="{H}">
      <div id="base" data-layout-ignore></div>
      <div id="bgcam" data-layout-ignore>
{chr(10).join(bg_html)}
      </div>
      <div id="tint" data-layout-ignore></div>
{chr(10).join(f'      <div class="layer" id="{lid}" data-layout-ignore>{html}</div>' for lid, html, d in star_layers)}
      <div id="fscam" data-layout-allow-overflow>
{chr(10).join(fg_html)}
      </div>
      <div id="brand"><img id="brand-logo" src="assets/img/logo-app.png" alt="Celik Kids" /></div>
{chr(10).join(audio)}
{chr(10).join(hosts)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      const tl = gsap.timeline({{ paused: true }});
      // logo: shown on the fullscreen section only
      tl.fromTo("#brand-logo", {{ opacity: 0, y: -30, scale: 0.8 }}, {{ opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(2)" }}, 4.7);
      tl.to("#brand-logo", {{ opacity: 0, duration: 0.25 }}, {fmt(END_START - 0.2)});
{chr(10).join(f'      tl.fromTo("#{lid}", {{ y: 0 }}, {{ y: {d}, duration: {fmt(TOTAL)}, ease: "none" }}, 0);' for lid, html, d in star_layers)}
{chr(10).join(punch_js)}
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


with open(os.path.join(P, "CelikKids_Promo_02_Subtitles.srt"), "w") as f:
    for n, (g, t, s, e, hl) in enumerate(groups, 1):
        f.write(f"{n}\n{ts(s)} --> {ts(e)}\n{t}\n\n")

with open(os.path.join(P, "EDL.md"), "w") as f:
    f.write("| Film (s) | Dur | Source (s) | Speed | Framing | Shot |\n|---|---|---|---|---|---|\n")
    f.write(f"| 0.00 | {HERO_D} | 297.0– (tablet) | 1x | tablet mockup | Hook: xylophone in tablet, JOM TEROKAI DUNIA CELIK KIDS! |\n")
    for sid, s, d, src, rate, fr, lvl, note in SHOTS:
        kind = "cover" if fr["k"] > 0.7 else "wide"
        f.write(f"| {s:.2f} | {d:.2f} | {src:.2f}–{src + d * rate:.2f} | {rate}x | {kind} | {note} |\n")
    f.write(f"| {PH_S:.2f} | {PH_D} | 252.6– (phone) | 2x | phone mockup | Negeri-negeri Malaysia |\n")
    f.write(f"| {SH_S:.2f} | {SH_D} | 202.5– (earlier recording) | 1x | tablet mockup | Perpustakaan Lembaran, 1,000+ |\n")
    f.write(f"| {ES:.2f} | {ED:.2f} | 211 / 264.4 | 1x | tablet + phone | End card |\n")

print(f"built {len(SHOTS)} fullscreen shots, {len(groups)} captions, {len(HEADLINES)} headlines, {len(SFX)} sfx, {len(scenes)} scenes; total {TOTAL}s")
