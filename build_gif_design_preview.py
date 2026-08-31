from __future__ import annotations

from collections import deque
from pathlib import Path
import os
import subprocess
import textwrap

from PIL import Image, ImageSequence


ROOT = Path(__file__).resolve().parent
FACTORY = ROOT / "sprite_gif_design_preview_factory"
OUT = ROOT / "ui_assets" / "gif_design_preview"
SYSTEM_CHROME = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")


JOBS = [
    ("player_front_walk_v2", "ui_assets/player_matingti_front.png", "player-front", 1.05, "马不停蹄 正面走路"),
    ("player_back_walk_v2", "ui_assets/player_matingti_back.png", "player-back", 1.05, "马不停蹄 背面走路"),
    ("player_side_walk_v2", "ui_assets/player_matingti_side.png", "player-side", 1.05, "马不停蹄 侧面走路"),
    ("boss_fries_crawl_v2", "ui_assets/boss_1_薯条虫.png", "crawl", 1.0, "薯条虫 蠕动"),
    ("boss_burger_dash_v2", "ui_assets/boss_2_汉堡豹_侧面.png", "pounce", 0.9, "汉堡豹 冲刺"),
    ("boss_jelly_float_v2", "ui_assets/boss_3_可乐水母.png", "jelly", 1.2, "可乐水母 漂浮"),
    ("boss_rhino_stomp_v2", "ui_assets/boss_4_炸鸡犀牛_侧面.png", "stomp", 1.0, "炸鸡犀牛 踏步"),
    ("boss_bat_flap_v2", "ui_assets/boss_5_炸鸡翼蝠.png", "flap", 0.8, "炸鸡翼蝠 扇翼"),
    ("boss_turtle_shuffle_v2", "ui_assets/boss_6_鸡块龟.png", "shuffle", 1.1, "鸡块龟 慢爬"),
    ("boss_hamster_nibble_v2", "ui_assets/boss_7_鸡米花仓鼠.png", "nibble", 0.9, "鸡米花仓鼠 啃动"),
    ("boss_lion_prowl_v2", "ui_assets/boss_8_原味鸡狮_侧面.png", "pounce", 0.9, "原味鸡狮 巡猎"),
    ("boss_owl_flap_v2", "ui_assets/boss_9_蛋挞鸮.png", "flap", 0.8, "蛋挞鸮 扇翼"),
]


STYLE = """
html, body {
  width: 100%;
  height: 100%;
  margin: 0;
  overflow: hidden;
  background: transparent;
}
[data-composition-id] {
  width: 100%;
  height: 100%;
  overflow: hidden;
  background: transparent;
}
.stage {
  position: relative;
  width: 256px;
  height: 256px;
  overflow: hidden;
  background: transparent;
}
.part {
  position: absolute;
  left: 28px;
  top: 18px;
  width: 200px;
  height: 220px;
  object-fit: contain;
  object-position: center bottom;
  transform-origin: 50% 82%;
  animation-duration: var(--duration);
  animation-iteration-count: infinite;
  animation-timing-function: steps(8, end);
}
.body { z-index: 4; }
.left, .right, .tentacle-a, .tentacle-b, .tentacle-c { z-index: 3; }
.wing-left, .wing-right { z-index: 2; transform-origin: 82% 48%; }
.wing-right { transform-origin: 18% 48%; }
.mid { z-index: 5; }
.player-front .left { animation-name: footFrontLeft; }
.player-front .right { animation-name: footFrontRight; }
.player-back .left { animation-name: footFrontLeft; }
.player-back .right { animation-name: footFrontRight; }
.player-side .left { animation-name: footSideFront; }
.player-side .right { animation-name: footSideBack; }
.crawl .left { animation-name: crawlA; }
.crawl .right { animation-name: crawlB; }
.pounce .left { animation-name: strideA; }
.pounce .right { animation-name: strideB; }
.stomp .left { animation-name: stompA; }
.stomp .right { animation-name: stompB; }
.shuffle .left { animation-name: shuffleA; }
.shuffle .right { animation-name: shuffleB; }
.nibble .body { animation-name: nibbleBody; }
.nibble .left { animation-name: nibblePawA; }
.nibble .right { animation-name: nibblePawB; }
.jelly .body { animation-name: floatBody; animation-timing-function: ease-in-out; }
.jelly .tentacle-a { animation-name: tentacleA; }
.jelly .tentacle-b { animation-name: tentacleB; }
.jelly .tentacle-c { animation-name: tentacleC; }
.flap .wing-left { animation-name: wingLeft; animation-timing-function: ease-in-out; }
.flap .wing-right { animation-name: wingRight; animation-timing-function: ease-in-out; }
.flap .mid { animation-name: floatBody; animation-timing-function: ease-in-out; }
@keyframes footFrontLeft {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(-4px, 13px); }
  50% { transform: translate(0, 0); }
  75% { transform: translate(3px, -7px); }
}
@keyframes footFrontRight {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(3px, -7px); }
  50% { transform: translate(0, 0); }
  75% { transform: translate(4px, 13px); }
}
@keyframes footSideFront {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(17px, 4px); }
  50% { transform: translate(0, 0); }
  75% { transform: translate(-9px, -4px); }
}
@keyframes footSideBack {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(-9px, -4px); }
  50% { transform: translate(0, 0); }
  75% { transform: translate(15px, 4px); }
}
@keyframes strideA {
  0%,100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(18px, 2px) rotate(3deg); }
  50% { transform: translate(0, 0) rotate(0deg); }
  75% { transform: translate(-10px, -3px) rotate(-2deg); }
}
@keyframes strideB {
  0%,100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(-10px, -3px) rotate(-2deg); }
  50% { transform: translate(0, 0) rotate(0deg); }
  75% { transform: translate(18px, 2px) rotate(3deg); }
}
@keyframes stompA {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(10px, -7px); }
  37% { transform: translate(15px, 5px); }
  50% { transform: translate(0, 0); }
}
@keyframes stompB {
  0%,100% { transform: translate(0, 0); }
  55% { transform: translate(-10px, -7px); }
  70% { transform: translate(-15px, 5px); }
}
@keyframes crawlA {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(8px, 4px); }
  75% { transform: translate(-8px, -2px); }
}
@keyframes crawlB {
  0%,100% { transform: translate(0, 0); }
  25% { transform: translate(-8px, -2px); }
  75% { transform: translate(8px, 4px); }
}
@keyframes shuffleA {
  0%,100% { transform: translate(0, 0); }
  35% { transform: translate(7px, 3px); }
  70% { transform: translate(-4px, -2px); }
}
@keyframes shuffleB {
  0%,100% { transform: translate(0, 0); }
  35% { transform: translate(-4px, -2px); }
  70% { transform: translate(7px, 3px); }
}
@keyframes nibbleBody {
  0%,100% { transform: translate(0, 0); }
  30% { transform: translate(0, 3px); }
  60% { transform: translate(0, -2px); }
}
@keyframes nibblePawA {
  0%,100% { transform: translate(0, 0); }
  35% { transform: translate(5px, -7px); }
  70% { transform: translate(-2px, 2px); }
}
@keyframes nibblePawB {
  0%,100% { transform: translate(0, 0); }
  35% { transform: translate(-2px, 2px); }
  70% { transform: translate(5px, -7px); }
}
@keyframes floatBody {
  0%,100% { transform: translate(0, 4px); }
  50% { transform: translate(0, -7px); }
}
@keyframes tentacleA {
  0%,100% { transform: translate(0, 4px); }
  50% { transform: translate(8px, -3px); }
}
@keyframes tentacleB {
  0%,100% { transform: translate(0, 0); }
  50% { transform: translate(-7px, 5px); }
}
@keyframes tentacleC {
  0%,100% { transform: translate(0, 2px); }
  50% { transform: translate(5px, -5px); }
}
@keyframes wingLeft {
  0%,100% { transform: rotate(0deg) translate(0, 3px); }
  50% { transform: rotate(-13deg) translate(-8px, -9px); }
}
@keyframes wingRight {
  0%,100% { transform: rotate(0deg) translate(0, 3px); }
  50% { transform: rotate(13deg) translate(8px, -9px); }
}
"""


def crop_source(path: Path) -> Image.Image:
    image = Image.open(path).convert("RGBA")
    bbox = image.getbbox()
    return image.crop(bbox) if bbox else image


def layer(sprite: Image.Image, keep: tuple[int, int, int, int]) -> Image.Image:
    out = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    out.alpha_composite(sprite.crop(keep), (keep[0], keep[1]))
    return out


def save_layers(job_dir: Path, source: Path, motion: str) -> list[tuple[str, str]]:
    sprite = crop_source(source)
    w, h = sprite.size
    assets = job_dir / "parts"
    assets.mkdir(parents=True, exist_ok=True)

    def save(name: str, img: Image.Image) -> str:
        p = assets / f"{name}.png"
        img.save(p)
        return f"parts/{name}.png"

    if motion in {"player-front", "player-back"}:
        cut = int(h * 0.62)
        left_mid = int(w * 0.50)
        return [
            ("body", save("body", layer(sprite, (0, 0, w, cut + 10)))),
            ("left", save("left", layer(sprite, (0, cut - 8, left_mid + 7, h)))),
            ("right", save("right", layer(sprite, (left_mid - 7, cut - 8, w, h)))),
        ]
    if motion == "player-side":
        cut = int(h * 0.58)
        return [
            ("body", save("body", layer(sprite, (0, 0, w, cut + 12)))),
            ("left", save("left", layer(sprite, (0, cut - 8, int(w * 0.58), h)))),
            ("right", save("right", layer(sprite, (int(w * 0.42), cut - 8, w, h)))),
        ]
    if motion == "flap":
        l = int(w * 0.34)
        r = int(w * 0.66)
        return [
            ("wing-left", save("wing_left", layer(sprite, (0, 0, l + 12, h)))),
            ("wing-right", save("wing_right", layer(sprite, (r - 12, 0, w, h)))),
            ("mid", save("mid", layer(sprite, (l - 8, 0, r + 8, h)))),
        ]
    if motion == "jelly":
        top = int(h * 0.54)
        return [
            ("body", save("body", layer(sprite, (0, 0, w, top + 8)))),
            ("tentacle-a", save("tentacle_a", layer(sprite, (0, top - 8, int(w * 0.43), h)))),
            ("tentacle-b", save("tentacle_b", layer(sprite, (int(w * 0.28), top - 8, int(w * 0.72), h)))),
            ("tentacle-c", save("tentacle_c", layer(sprite, (int(w * 0.57), top - 8, w, h)))),
        ]

    cut = int(h * 0.60)
    mid = int(w * 0.52)
    return [
        ("body", save("body", layer(sprite, (0, 0, w, cut + 12)))),
        ("left", save("left", layer(sprite, (0, cut - 8, mid + 10, h)))),
        ("right", save("right", layer(sprite, (mid - 10, cut - 8, w, h)))),
    ]


def write_project(job_id: str, src: str, motion: str, duration: float) -> Path:
    project = FACTORY / job_id
    project.mkdir(parents=True, exist_ok=True)
    parts = save_layers(project, ROOT / src, motion)
    images = "\n".join(f'<img class="part {cls}" src="{href}" alt="">' for cls, href in parts)
    html = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>{STYLE}</style>
</head>
<body>
  <div data-composition-id="{job_id}" data-start="0" data-duration="{duration}" data-width="256" data-height="256" data-track-index="0">
    <div class="stage {motion}" style="--duration:{duration}s">
      {images}
    </div>
  </div>
</body>
</html>
"""
    (project / "index.html").write_text(textwrap.dedent(html), encoding="utf-8")
    return project


def edge_white_transparent(path: Path) -> None:
    src = Image.open(path)
    frames = []
    for frame in ImageSequence.Iterator(src):
        rgba = frame.convert("RGBA")
        pix = rgba.load()
        w, h = rgba.size
        seen = set()
        q = deque()

        def is_bg(x: int, y: int) -> bool:
            r, g, b, a = pix[x, y]
            return a > 0 and r >= 244 and g >= 244 and b >= 244

        for x in range(w):
            for y in (0, h - 1):
                if is_bg(x, y):
                    seen.add((x, y))
                    q.append((x, y))
        for y in range(h):
            for x in (0, w - 1):
                if (x, y) not in seen and is_bg(x, y):
                    seen.add((x, y))
                    q.append((x, y))
        while q:
            x, y = q.popleft()
            for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in seen and is_bg(nx, ny):
                    seen.add((nx, ny))
                    q.append((nx, ny))
        for x, y in seen:
            r, g, b, _ = pix[x, y]
            pix[x, y] = (r, g, b, 0)
        frames.append(rgba)

    converted = []
    for frame in frames:
        pal = frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=255)
        mask = frame.getchannel("A").point(lambda a: 255 if a <= 8 else 0)
        pal.paste(255, mask)
        converted.append(pal)
    converted[0].save(path, save_all=True, append_images=converted[1:], duration=src.info.get("duration", 100), loop=0, transparency=255, disposal=2, optimize=False)


def write_contact_sheet() -> None:
    cards = []
    for job_id, _src, _motion, _duration, label in JOBS:
        file = f"{job_id}.gif"
        cards.append(f"""
        <figure>
          <img src="{file}" alt="{label}">
          <figcaption>{label}<span>{file}</span></figcaption>
        </figure>
        """)
    html = f"""<!doctype html>
<html lang="zh-CN">
<head>
  <meta charset="utf-8">
  <title>GIF 动作提案预览</title>
  <style>
    body {{ margin: 0; padding: 28px; background: #e9f3df; color: #263822; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Microsoft YaHei", sans-serif; }}
    h1 {{ margin: 0 0 8px; color: #c72125; font-size: 30px; }}
    p {{ margin: 0 0 22px; color: #526b43; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(190px, 1fr)); gap: 16px; }}
    figure {{ margin: 0; padding: 14px; border: 2px solid rgba(47, 107, 65, .18); border-radius: 14px; background: rgba(255, 253, 248, .88); box-shadow: 0 10px 22px rgba(31, 54, 26, .08); }}
    img {{ display: block; width: 150px; height: 150px; object-fit: contain; margin: 0 auto 10px; background: repeating-conic-gradient(rgba(47,107,65,.08) 0 25%, transparent 0 50%) 50% / 18px 18px; border-radius: 10px; }}
    figcaption {{ font-size: 14px; font-weight: 900; text-align: center; }}
    span {{ display: block; margin-top: 3px; color: #738463; font-size: 11px; font-weight: 700; }}
  </style>
</head>
<body>
  <h1>GIF 动作提案预览</h1>
  <p>这些 GIF 只用于评审，尚未内嵌到游戏。人物走路拆分腿部图层，Boss 按各自运动方式拆分素材部件。</p>
  <div class="grid">{''.join(cards)}</div>
</body>
</html>
"""
    (OUT / "preview.html").write_text(textwrap.dedent(html), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FACTORY.mkdir(parents=True, exist_ok=True)
    (FACTORY / "DESIGN.md").write_text(
        "# GIF design preview\n\nLayered transparent sprite proposals rendered through HyperFrames. Character bodies keep a stable size; moving parts are split from the original PNGs.\n",
        encoding="utf-8",
    )
    env = os.environ.copy()
    if SYSTEM_CHROME.exists():
        env["HYPERFRAMES_BROWSER_PATH"] = str(SYSTEM_CHROME)
    for job_id, src, motion, duration, _label in JOBS:
        project = write_project(job_id, src, motion, duration)
        output = OUT / f"{job_id}.gif"
        print("render", job_id)
        subprocess.run(
            [
                "npx.cmd", "hyperframes", "render", str(project),
                "--format", "gif",
                "--fps", "10",
                "--gif-loop", "0",
                "--quality", "draft",
                "--low-memory-mode",
                "--output", str(output),
                "--quiet",
            ],
            cwd=ROOT,
            check=True,
            env=env,
        )
        edge_white_transparent(output)
        print("wrote", output)
    write_contact_sheet()


if __name__ == "__main__":
    main()
