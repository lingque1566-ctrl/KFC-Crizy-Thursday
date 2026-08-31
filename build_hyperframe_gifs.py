from pathlib import Path
from collections import deque
import os
import subprocess
import textwrap
from PIL import Image, ImageSequence


ROOT = Path(__file__).resolve().parent
FACTORY = ROOT / "sprite_gif_factory"
OUT = ROOT / "ui_assets" / "hyperframes_gif"
SYSTEM_CHROME = Path("C:/Program Files/Google/Chrome/Application/chrome.exe")


JOBS = [
    {
        "id": "player_front_walk",
        "src": "../../ui_assets/player_matingti_front.png",
        "motion": "walk-front",
        "duration": 1.05,
    },
    {
        "id": "player_back_walk",
        "src": "../../ui_assets/player_matingti_back.png",
        "motion": "walk-front",
        "duration": 1.05,
    },
    {
        "id": "player_side_walk",
        "src": "../../ui_assets/player_matingti_side.png",
        "motion": "walk-side",
        "duration": 1.05,
    },
    {"id": "boss_fries", "src": "../../ui_assets/boss_1_薯条虫.png", "motion": "crawl", "duration": 1.0},
    {"id": "boss_burger", "src": "../../ui_assets/boss_2_汉堡豹_侧面.png", "motion": "pounce", "duration": 0.9},
    {"id": "boss_jelly", "src": "../../ui_assets/boss_3_可乐水母.png", "motion": "float", "duration": 1.2},
    {"id": "boss_rhino", "src": "../../ui_assets/boss_4_炸鸡犀牛_侧面.png", "motion": "stomp", "duration": 1.0},
    {"id": "boss_bat", "src": "../../ui_assets/boss_5_炸鸡翼蝠.png", "motion": "flap", "duration": 0.8},
    {"id": "boss_turtle", "src": "../../ui_assets/boss_6_鸡块龟.png", "motion": "turtle", "duration": 1.1},
    {"id": "boss_hamster", "src": "../../ui_assets/boss_7_鸡米花仓鼠.png", "motion": "nibble", "duration": 0.9},
    {"id": "boss_lion", "src": "../../ui_assets/boss_8_原味鸡狮_侧面.png", "motion": "prowl", "duration": 0.9},
    {"id": "boss_owl", "src": "../../ui_assets/boss_9_蛋挞鸮.png", "motion": "flap", "duration": 0.8},
]


STYLE = """
html, body {
  width: 100%;
  height: 100%;
  margin: 0;
  background: transparent;
  overflow: hidden;
}
[data-composition-id] {
  width: 100%;
  height: 100%;
  background: transparent;
  overflow: hidden;
}
.stage {
  position: relative;
  width: 100%;
  height: 100%;
  display: grid;
  place-items: center;
  overflow: visible;
  background: transparent;
}
.sprite {
  position: absolute;
  max-width: 82%;
  max-height: 82%;
  object-fit: contain;
  image-rendering: auto;
  transform-origin: 50% 82%;
  animation-duration: var(--duration);
  animation-timing-function: steps(8, end);
  animation-iteration-count: infinite;
}
.walk-front { animation-name: walkFront; }
.walk-side { animation-name: walkSide; }
.crawl { animation-name: crawl; }
.pounce { animation-name: pounce; }
.float { animation-name: floaty; animation-timing-function: ease-in-out; }
.stomp { animation-name: stomp; }
.flap { animation-name: flap; }
.turtle { animation-name: turtle; animation-timing-function: ease-in-out; }
.nibble { animation-name: nibble; }
.prowl { animation-name: prowl; }
@keyframes walkFront {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  12.5% { transform: translate(-3px, -2px) rotate(-1deg); }
  25% { transform: translate(-6px, 0) rotate(-2deg); }
  37.5% { transform: translate(-3px, -1px) rotate(-1deg); }
  50% { transform: translate(0, 0) rotate(0deg); }
  62.5% { transform: translate(3px, -2px) rotate(1deg); }
  75% { transform: translate(6px, 0) rotate(2deg); }
  87.5% { transform: translate(3px, -1px) rotate(1deg); }
}
@keyframes walkSide {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  12.5% { transform: translate(4px, -2px) rotate(1deg); }
  25% { transform: translate(9px, 0) rotate(2deg); }
  37.5% { transform: translate(4px, -1px) rotate(1deg); }
  50% { transform: translate(0, 0) rotate(0deg); }
  62.5% { transform: translate(-4px, -2px) rotate(-1deg); }
  75% { transform: translate(-9px, 0) rotate(-2deg); }
  87.5% { transform: translate(-4px, -1px) rotate(-1deg); }
}
@keyframes crawl {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(5px, -1px) rotate(2deg); }
  50% { transform: translate(0, 1px) rotate(0deg); }
  75% { transform: translate(-5px, -1px) rotate(-2deg); }
}
@keyframes pounce {
  0%, 100% { transform: translate(-8px, 1px) rotate(-2deg); }
  25% { transform: translate(-2px, -5px) rotate(-1deg); }
  50% { transform: translate(8px, -2px) rotate(2deg); }
  75% { transform: translate(2px, 1px) rotate(1deg); }
}
@keyframes floaty {
  0%, 100% { transform: translate(0, 4px) rotate(0deg); }
  25% { transform: translate(4px, -3px) rotate(1deg); }
  50% { transform: translate(0, -7px) rotate(0deg); }
  75% { transform: translate(-4px, -3px) rotate(-1deg); }
}
@keyframes stomp {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  20% { transform: translate(4px, -4px) rotate(1deg); }
  35% { transform: translate(7px, 2px) rotate(2deg); }
  50% { transform: translate(0, 0) rotate(0deg); }
  70% { transform: translate(-5px, -3px) rotate(-1deg); }
  85% { transform: translate(-8px, 2px) rotate(-2deg); }
}
@keyframes flap {
  0%, 100% { transform: translate(0, 3px) rotate(0deg); }
  25% { transform: translate(0, -8px) rotate(-3deg); }
  50% { transform: translate(0, -12px) rotate(0deg); }
  75% { transform: translate(0, -8px) rotate(3deg); }
}
@keyframes turtle {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  25% { transform: translate(2px, -2px) rotate(2deg); }
  50% { transform: translate(0, 0) rotate(0deg); }
  75% { transform: translate(-2px, -2px) rotate(-2deg); }
}
@keyframes nibble {
  0%, 100% { transform: translate(0, 0) rotate(0deg); }
  20% { transform: translate(3px, -2px) rotate(1deg); }
  40% { transform: translate(0, 1px) rotate(0deg); }
  60% { transform: translate(-3px, -2px) rotate(-1deg); }
  80% { transform: translate(0, 1px) rotate(0deg); }
}
@keyframes prowl {
  0%, 100% { transform: translate(-7px, 1px) rotate(-1deg); }
  25% { transform: translate(0, -3px) rotate(0deg); }
  50% { transform: translate(7px, 1px) rotate(1deg); }
  75% { transform: translate(0, -2px) rotate(0deg); }
}
"""


def write_project(job: dict) -> Path:
    project = FACTORY / job["id"]
    project.mkdir(parents=True, exist_ok=True)
    duration = job["duration"]
    html = f"""<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>{STYLE}</style>
</head>
<body>
  <div data-composition-id="{job['id']}" data-start="0" data-duration="{duration}" data-width="256" data-height="256" data-track-index="0">
    <div class="stage" style="--duration:{duration}s">
      <img class="sprite {job['motion']}" src="{job['src']}" alt="">
    </div>
  </div>
  <script>
    window.__timelines = window.__timelines || {{}};
    window.__timelines["{job['id']}"] = {{
      duration: () => {duration},
      totalDuration: () => {duration},
      pause: () => window.__timelines["{job['id']}"],
      play: () => window.__timelines["{job['id']}"],
      time: () => window.__timelines["{job['id']}"],
      progress: () => window.__timelines["{job['id']}"]
    }};
  </script>
</body>
</html>
"""
    (project / "index.html").write_text(textwrap.dedent(html), encoding="utf-8")
    return project


def make_edge_white_transparent(path: Path) -> None:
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
    converted[0].save(
        path,
        save_all=True,
        append_images=converted[1:],
        duration=src.info.get("duration", 100),
        loop=0,
        transparency=255,
        disposal=2,
        optimize=False,
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    FACTORY.mkdir(parents=True, exist_ok=True)
    (FACTORY / "DESIGN.md").write_text(
        "# Sprite GIF Factory\n\n"
        "Transparent sprite loops rendered with HyperFrames from the existing game character and Boss PNG assets. "
        "The source art remains dominant; motion is produced as short video/GIF loops rather than runtime canvas doodles.\n",
        encoding="utf-8",
    )
    for job in JOBS:
        project = write_project(job)
        output = OUT / f"{job['id']}.gif"
        cmd = [
            "npx.cmd",
            "hyperframes",
            "render",
            str(project),
            "--format",
            "gif",
            "--fps",
            "10",
            "--gif-loop",
            "0",
            "--quality",
            "draft",
            "--low-memory-mode",
            "--output",
            str(output),
            "--quiet",
        ]
        print("render", job["id"])
        env = os.environ.copy()
        if SYSTEM_CHROME.exists():
            env["HYPERFRAMES_BROWSER_PATH"] = str(SYSTEM_CHROME)
        subprocess.run(cmd, cwd=ROOT, check=True, env=env)
        make_edge_white_transparent(output)
        print("wrote", output)


if __name__ == "__main__":
    main()
