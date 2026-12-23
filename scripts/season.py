"""New Year theme for the profile README.

Active from December 1 to January 12 (Moscow time). During the season the
festive images are built from the regular ones into assets/newyear and the
README points to them. Outside the season the folder is removed and the README
returns to its regular state. Safe to run any number of times.

    python3 scripts/season.py                    # today
    python3 scripts/season.py --date 2027-01-13  # preview another day
"""

import argparse
import math
import random
import re
import shutil
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
FESTIVE = ASSETS / "newyear"
README = ROOT / "README.md"
MOSCOW = timezone(timedelta(hours=3))
LIGHTS = ["#FFD27A", "#FF8FA8", "#8FD8C0", "#9CC4FF", "#F6B26B"]
FONT = 'font-family="Arial,Helvetica,sans-serif"'

CSS = """
.f{animation:fall linear infinite}
.b{animation:glow 2.4s ease-in-out infinite}
@keyframes fall{from{transform:translate(0,-12px)}to{transform:translate(var(--d),var(--h))}}
@keyframes glow{0%,100%{opacity:1}50%{opacity:.25}}
"""
STILL = """
@media (prefers-reduced-motion:reduce){*{animation:none!important}.f{transform:translateY(var(--y))}}
"""


def new_year(day: date) -> int | None:
    """Return the year being celebrated, or None outside the season."""
    if day.month == 12:
        return day.year + 1
    if day.month == 1 and day.day <= 12:
        return day.year
    return None


def snow(rng, count, width, height, small=1.0, large=3.2):
    flakes = []
    for _ in range(count):
        r = rng.uniform(small, large)
        time = rng.uniform(17, 24) - r * 3
        flakes.append(
            f'<circle class="f" cx="{rng.uniform(-20, width):.0f}" r="{r:.1f}" fill="#fff" '
            f'opacity="{rng.uniform(.45, .95):.2f}" style="--d:{rng.uniform(-35, 45):.0f}px;'
            f'--h:{height + 14}px;--y:{rng.uniform(0, height):.0f}px;'
            f'animation-duration:{time:.1f}s;animation-delay:-{rng.uniform(0, time):.1f}s"/>'
        )
    return "".join(flakes)


def garland(width, top, sag, spans, step, wire="#4F6B5C", size=1.0):
    """A wire hung in equal arcs with bulbs that light up in turn."""
    span = width / spans
    path = f"M0 {top}" + "".join(
        f"Q{span * (i + .5):.1f} {top + sag * 2} {span * (i + 1):.1f} {top}" for i in range(spans)
    )
    out = [f'<path d="{path}" fill="none" stroke="{wire}" stroke-width="{2 * size}"/>']
    for i in range(int(width / step)):
        x = step * (i + .5)
        t = (x % span) / span
        y = top + 4 * sag * t * (1 - t)
        color = LIGHTS[i % len(LIGHTS)]
        out.append(
            f'<g transform="translate({x:.1f} {y:.1f}) scale({size})">'
            f'<rect x="-2.5" y="-1" width="5" height="5" rx="1" fill="{wire}"/>'
            f'<g class="b" style="animation-delay:-{i % 4 * .6:.1f}s">'
            f'<circle cy="9" r="13" fill="{color}" opacity=".2"/>'
            f'<path d="M0 3C5 5 5.500 11 0 16C-5.500 11 -5 5 0 3Z" fill="{color}"/></g></g>'
        )
    return "".join(out)


def tree(rng, height, lights=16):
    """A fir tree with its trunk at the origin, growing up."""
    width = height * .56
    out = [f'<rect x="{-height * .035:.1f}" y="{-height * .1:.1f}" width="{height * .07:.1f}" '
           f'height="{height * .1:.1f}" fill="#5B3F35"/>']
    for i, color in enumerate(("#1F4A3C", "#275A48", "#306B55", "#3A7C63")):
        base = -height * (.08 + i * .2)
        half = width * (.5 - i * .1)
        peak = base - height * (.36 - i * .015)
        teeth = 6
        edge = "".join(
            f"L{half - half * 2 * (k + .5) / teeth:.1f} {base - height * .035:.1f}"
            f"L{half - half * 2 * (k + 1) / teeth:.1f} {base:.1f}" for k in range(teeth)
        )
        out.append(f'<path d="M0 {peak:.1f}L{half:.1f} {base:.1f}{edge}Z" fill="{color}"/>')
        out.append(f'<path d="M0 {peak:.1f}L{half * .3:.1f} {peak + (base - peak) * .3:.1f}'
                   f'L0 {peak + (base - peak) * .2:.1f}L{-half * .3:.1f} {peak + (base - peak) * .3:.1f}Z" '
                   'fill="#EEF4FA" opacity=".85"/>')
    for i in range(lights):
        level = (i + .5) / lights
        x = math.sin(i * 2.4) * width * .36 * (1 - level * .85)
        y = -height * (.13 + level * .72)
        out.append(f'<circle class="b" cx="{x:.1f}" cy="{y:.1f}" r="{height * .02:.1f}" '
                   f'fill="{LIGHTS[i % len(LIGHTS)]}" style="animation-delay:-{rng.uniform(0, 2.4):.1f}s"/>')
    return "".join(out)


def star(size):
    points = " ".join(
        f"{math.sin(k * math.pi / 5) * (size if k % 2 == 0 else size * .45):.1f},"
        f"{-math.cos(k * math.pi / 5) * (size if k % 2 == 0 else size * .45):.1f}" for k in range(10)
    )
    return f'<polygon class="b" points="{points}" fill="#FFD27A"/>'


def festive_banner(year):
    rng = random.Random(7)
    svg = (ASSETS / "banner.svg").read_text(encoding="utf-8")
    svg = svg.replace("#171B24", "#1B2440").replace("#0B0E14", "#10131F")
    svg = re.sub(r'fill="#C6A1AC"([^>]*)>ENGINEERED WITH INTENT\.', rf'fill="#FFD27A"\1>С НОВЫМ {year} ГОДОМ!', svg)
    hat = (
        '<g transform="translate(66 143) rotate(-14)">'
        '<path d="M-19 0C-16 -24 0 -36 17 -30C27 -26 31 -16 32 -8C24 -16 19 -14 18 0Z" fill="#B8324B"/>'
        '<rect x="-23" y="-5" width="45" height="11" rx="5.500" fill="#F7F3F5"/>'
        '<circle cx="32" cy="-5" r="6.500" fill="#F7F3F5"/></g>'
    )
    roof_tree = (
        '<g transform="translate(903 80) rotate(-98) scale(.58 1)">' + tree(rng, 150, 16) + "</g>"
        '<path d="M806 76Q812 90 810 106M862 58Q870 80 868 101" fill="none" stroke="#D9B98A" stroke-width="2.500"/>'
    )
    drift = ('<path d="M0 420V398Q90 380 190 395T400 393T620 398T840 391T1040 397T1200 386V420Z" fill="#E9F0F8"/>'
             '<path d="M0 420V409Q140 398 300 408T640 407T930 409T1200 402V420Z" fill="#fff"/>')
    cap = ('<path d="M656 33Q655 20 672 21Q700 14 742 20Q790 13 842 20Q900 14 951 20Q1010 13 1060 20Q1112 14 1156 '
           '20Q1174 20 1172 33Q1163 38 1152 31Q1128 41 1100 31Q1060 38 1020 31Q985 43 950 31Q900 37 860 31Q830 41 '
           '800 31Q760 37 724 31Q700 42 682 31Q668 40 656 33Z" fill="#F4F8FC"/>')
    extra = (
        f"<style>{CSS}{STILL}</style>"
        f'<clipPath id="card"><rect width="1200" height="420" rx="14"/></clipPath><g clip-path="url(#card)">'
        f'<g clip-path="url(#photo)">{roof_tree}</g>{cap}{hat}'
        f'<g>{garland(624, 6, 15, 3, 34.6)}</g>'
        f"{snow(rng, 90, 1200, 420)}{drift}</g>"
    )
    return svg.replace("</svg>", extra + "</svg>")


def festive_button(source, index):
    rng = random.Random(index)
    svg = source.read_text(encoding="utf-8").strip()
    width = int(re.search(r'width="(\d+)"', svg)[1])
    fill = "#1D3A33" if index % 2 else "#4A1F2D"
    svg = re.sub(r'fill="#(?:211D26|151922)" stroke="#9B7381"', f'fill="{fill}" stroke="#D9B98A"', svg)
    cap = f"M1 8Q1 .5 8 .5H{width - 8}Q{width - 1} .5 {width - 1} 8"
    x = width - 1
    while x > 1:
        step = min(rng.uniform(12, 22), x - 1)
        if x - step < 8:
            step = x - 1
        cap += f"Q{x - step / 2:.1f} {rng.uniform(8, 13):.1f} {x - step:.1f} {8 if x - step <= 1 else 5}"
        x -= step
    extra = (f"<style>{CSS}{STILL}</style>"
             f'<clipPath id="k"><rect width="{width}" height="38" rx="7"/></clipPath>'
             f'<g clip-path="url(#k)">{snow(rng, 9, width, 38, .6, 1.3)}</g>'
             f'<path d="{cap}Z" fill="#F4F8FC"/>')
    return svg.replace("</svg>", extra + "</svg>\n")


def garland_divider():
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 64" role="img">'
            f"<title>Новогодняя гирлянда</title><style>{CSS}{STILL}</style>"
            f"{garland(1200, 8, 26, 5, 30, size=1.25)}</svg>\n")


def firework(x, y, radius, color, delay):
    rays = "".join(
        f'<path d="M{math.cos(a) * radius * .35:.1f} {math.sin(a) * radius * .35:.1f}'
        f'L{math.cos(a) * radius:.1f} {math.sin(a) * radius:.1f}"/>'
        for a in (k * math.pi / 8 for k in range(16))
    )
    return (f'<g transform="translate({x} {y})"><g class="w" stroke="{color}" stroke-width="3" '
            f'stroke-linecap="round" style="animation-delay:{delay}s">{rays}</g></g>')


def car(rng):
    """The rose sedan from the banner with a fir tree on its roof."""
    wheel = ('<g transform="translate({x} 0)"><circle r="17" fill="#15161C"/><g class="s">'
             '<circle r="11" fill="#3A3C47"/><path d="M-10 0H10M0 -10V10M-7 -7L7 7M7 -7L-7 7" '
             'stroke="#A9ACB8" stroke-width="2"/></g></g>')
    return (
        '<g class="c"><path d="M196 -26L430 -54V16Z" fill="url(#beam)"/>'
        f'<g transform="translate(128 -66) rotate(-90)">{tree(rng, 112, 12)}</g>'
        '<path d="M-20 -8C-22 -26 -16 -35 6 -38L40 -42C58 -62 74 -66 100 -66C126 -66 138 -58 156 -42'
        'C184 -38 200 -32 202 -18L200 -4Q198 2 190 2H-10Q-19 2 -20 -8Z" fill="#B98594"/>'
        '<path d="M50 -42C62 -56 74 -60 92 -60V-42ZM98 -60C120 -60 130 -54 144 -42H98Z" fill="#1D2130"/>'
        '<path d="M-18 -20H200" stroke="#D9AFBB" stroke-width="2"/>'
        '<rect x="188" y="-31" width="12" height="7" rx="3" fill="#FFF3CF"/>'
        '<rect x="-20" y="-30" width="9" height="8" rx="2" fill="#E2475F"/>'
        + wheel.format(x=24) + wheel.format(x=158) + "</g>"
    )


def scene(year):
    rng = random.Random(26)
    stars = "".join(
        f'<circle class="b" cx="{rng.uniform(0, 1200):.0f}" cy="{rng.uniform(8, 150):.0f}" '
        f'r="{rng.uniform(.7, 1.6):.1f}" fill="#fff" style="animation-delay:-{rng.uniform(0, 2.4):.1f}s"/>'
        for _ in range(45)
    )
    houses, x = [], 0
    while x < 1200:
        w, h = rng.randint(48, 86), rng.randint(38, 66)
        houses.append(f'<rect x="{x}" y="{262 - h}" width="{w + 1}" height="{h}" fill="#232A48"/>'
                      f'<rect x="{x}" y="{259 - h}" width="{w + 1}" height="4" fill="#C9D6E8"/>')
        for wx in range(x + 9, x + w - 9, 14):
            for wy in range(262 - h + 11, 250, 16):
                if rng.random() < .6:
                    houses.append(f'<rect x="{wx}" y="{wy}" width="6" height="8" fill="#FFD27A" '
                                  f'opacity="{rng.uniform(.35, .95):.2f}"/>')
        x += w
    # Peter and Paul Cathedral on the left, Saint Isaac's Cathedral on the right.
    landmarks = (
        '<g fill="#2D3558"><rect x="196" y="176" width="48" height="86"/><rect x="204" y="150" width="32" height="28"/>'
        '<path d="M208 150Q220 128 232 150Z"/></g><path d="M216.500 138L220 48L223.500 138Z" fill="#D9B45F"/>'
        '<circle cx="220" cy="47" r="3" fill="#FFD27A"/>'
        '<g fill="#2D3558"><rect x="846" y="196" width="128" height="66"/><rect x="880" y="166" width="60" height="32"/>'
        '<rect x="858" y="180" width="14" height="18"/><rect x="948" y="180" width="14" height="18"/></g>'
        '<path d="M876 168Q878 122 910 118Q942 122 944 168Z" fill="#D9B45F"/>'
        '<rect x="904" y="102" width="12" height="18" fill="#D9B45F"/><path d="M910 84V104" stroke="#FFD27A" stroke-width="2"/>'
    )
    css = """
.w{fill:none;opacity:0;animation:boom 6s ease-out infinite}
.c{animation:drive 16s linear infinite}
.s{animation:spin .9s linear infinite}
@keyframes boom{0%{transform:scale(.05);opacity:0}4%{opacity:1}22%{transform:scale(1);opacity:.9}36%,100%{transform:scale(1.12);opacity:0}}
@keyframes drive{from{transform:translateX(-460px)}to{transform:translateX(1330px)}}
@keyframes spin{to{transform:rotate(360deg)}}
"""
    still = STILL.replace(".f{", ".c{transform:translateX(420px)}.f{")
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 340" role="img">'
        f"<title>С Новым {year} годом! Зимний Петербург, розовый седан везёт ёлку на крыше.</title>"
        '<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0D1226"/>'
        '<stop offset=".7" stop-color="#2C2B52"/><stop offset="1" stop-color="#6B4A66"/></linearGradient>'
        '<linearGradient id="beam"><stop stop-color="#FFF0C2" stop-opacity=".6"/>'
        '<stop offset="1" stop-color="#FFF0C2" stop-opacity="0"/></linearGradient>'
        '<clipPath id="card"><rect width="1200" height="340" rx="14"/></clipPath></defs>'
        f"<style>{CSS}{css}{still}</style>"
        f'<g clip-path="url(#card)"><rect width="1200" height="340" fill="url(#sky)"/>{stars}'
        f'{firework(287, 152, 50, "#FF8FA8", 0)}{firework(640, 168, 42, "#8FD8C0", 1.6)}'
        f'{firework(1040, 74, 60, "#FFD27A", 3)}{firework(110, 78, 50, "#9CC4FF", 4.4)}'
        f'{landmarks}{"".join(houses)}'
        f'<text x="600" y="98" text-anchor="middle" fill="#FFF6EA" {FONT} font-size="50" font-weight="700" '
        f'letter-spacing="-1">С Новым {year} годом!</text>'
        '<path d="M0 260Q200 246 420 258T820 256T1200 250V340H0Z" fill="#C4D2E6"/>'
        f'<g transform="translate(1075 296)">{tree(rng, 190, 26)}<g transform="translate(0 -188)">{star(15)}</g></g>'
        f'<g transform="translate(70 292)">{tree(rng, 120, 12)}</g>'
        '<rect y="292" width="1200" height="20" fill="#8E9DB8"/>'
        f'<g transform="translate(0 290)">{car(rng)}</g>'
        '<path d="M0 340V312Q160 300 340 311T700 309T1000 312T1200 305V340Z" fill="#fff"/>'
        f"{snow(rng, 85, 1200, 340)}</g></svg>\n"
    )


def fill(text, name, content):
    pattern = rf"(<!-- season:{name} -->).*?(<!-- /season:{name} -->)"
    text, count = re.subn(pattern, lambda m: m[1] + content + m[2], text, flags=re.S)
    if count != 1:
        raise SystemExit(f"README.md: expected one season:{name} block, found {count}")
    return text


def picture(name, alt):
    return f'\n<p align="center"><img src="assets/newyear/{name}" width="100%" alt="{alt}" /></p>\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=date.fromisoformat, default=datetime.now(MOSCOW).date())
    year = new_year(parser.parse_args().date)

    # Always start from the regular README, then decorate it if needed.
    text = README.read_text(encoding="utf-8").replace("assets/newyear/", "assets/")
    text = fill(fill(text, "garland", ""), "scene", "")
    if FESTIVE.exists():
        shutil.rmtree(FESTIVE)

    if year:
        FESTIVE.mkdir()
        buttons = sorted(ASSETS.glob("cv-*.svg")) + [ASSETS / "telegram.svg", ASSETS / "email.svg"]
        images = {"banner.svg": festive_banner(year)}
        images |= {b.name: festive_button(b, i) for i, b in enumerate(buttons)}
        for name in images:
            text = text.replace(f'"assets/{name}"', f'"assets/newyear/{name}"')
        images |= {"garland.svg": garland_divider(), "scene.svg": scene(year)}
        for name, svg in images.items():
            (FESTIVE / name).write_text(svg, encoding="utf-8")
        text = fill(text, "garland", picture("garland.svg", "Новогодняя гирлянда"))
        text = fill(text, "scene", picture("scene.svg", f"С Новым {year} годом!"))

    README.write_text(text, encoding="utf-8")
    print(f"New Year theme: {year or 'off'}")


if __name__ == "__main__":
    main()
