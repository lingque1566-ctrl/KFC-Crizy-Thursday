from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parent
SRC = ROOT / "ui_assets"
OUT = SRC / "animated"
OUT.mkdir(parents=True, exist_ok=True)


def load_sprite(path):
    image = Image.open(path).convert("RGBA")
    bbox = image.getbbox()
    if bbox:
        image = image.crop(bbox)
    return image


def paste_part(base, part, dx, dy):
    if dx or dy:
        moved = Image.new("RGBA", base.size, (0, 0, 0, 0))
        moved.alpha_composite(part, (dx, dy))
        return Image.alpha_composite(base, moved)
    return Image.alpha_composite(base, part)


def split_walk_frame(sprite, phase, mode):
    w, h = sprite.size
    pad = max(12, int(max(w, h) * 0.14))
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    x0 = pad
    y0 = pad
    body_cut = int(h * 0.68)
    lower_cut = int(h * 0.58 if mode == "side" else h * 0.62)

    top = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    top.alpha_composite(sprite.crop((0, 0, w, lower_cut)), (0, 0))
    canvas.alpha_composite(top, (x0, y0 + int(abs(phase) * -1)))

    lower = sprite.crop((0, lower_cut, w, h))
    left = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    right = Image.new("RGBA", sprite.size, (0, 0, 0, 0))
    left.alpha_composite(sprite.crop((0, lower_cut, w // 2, h)), (0, lower_cut))
    right.alpha_composite(sprite.crop((w // 2, lower_cut, w, h)), (w // 2, lower_cut))

    if mode == "side":
        left_dx, right_dx = int(phase * 7), int(-phase * 5)
        left_dy, right_dy = int(abs(phase) * 2), int(abs(phase) * -1)
    else:
        left_dx, right_dx = int(phase * 2), int(-phase * 2)
        left_dy, right_dy = int(phase * 7), int(-phase * 5)
    canvas = paste_part(canvas, left, x0 + left_dx, y0 + left_dy)
    canvas = paste_part(canvas, right, x0 + right_dx, y0 + right_dy)

    # Keep the torso seam natural by restoring a narrow belt area from the source.
    belt = sprite.crop((0, body_cut - 6, w, body_cut + 8))
    canvas.alpha_composite(belt, (x0, y0 + body_cut - 6))
    return canvas


def hover_frame(sprite, phase, kind):
    w, h = sprite.size
    pad = max(14, int(max(w, h) * 0.16))
    canvas = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))

    if kind in {"bat", "owl"}:
        center_l = int(w * 0.28)
        center_r = int(w * 0.72)
        left = sprite.crop((0, 0, center_l, h))
        mid = sprite.crop((center_l, 0, center_r, h))
        right = sprite.crop((center_r, 0, w, h))
        angle = phase * 10
        left = left.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
        right = right.rotate(-angle, resample=Image.Resampling.BICUBIC, expand=True)
        canvas.alpha_composite(left, (pad - int(abs(phase) * 5), pad + int(phase * 4)))
        canvas.alpha_composite(mid, (pad + center_l, pad - int(abs(phase) * 3)))
        canvas.alpha_composite(right, (pad + center_r - (right.width - (w - center_r)) + int(abs(phase) * 5), pad - int(phase * 4)))
        return canvas

    if kind == "jelly":
        top_cut = int(h * 0.52)
        top = sprite.crop((0, 0, w, top_cut))
        lower = sprite.crop((0, top_cut, w, h))
        canvas.alpha_composite(top, (pad, pad + int(phase * 3)))
        for band in range(5):
            y1 = int(lower.height * band / 5)
            y2 = int(lower.height * (band + 1) / 5)
            strip = lower.crop((0, y1, w, y2))
            dx = int(phase * (band + 1) * 2.0)
            canvas.alpha_composite(strip, (pad + dx, pad + top_cut + y1))
        return canvas

    # Ground characters: source-pixel walk cycle through lower-body separation.
    return split_walk_frame(sprite, phase, "side" if kind in {"burger", "rhino", "lion"} else "front")


def save_gif(src_name, out_name, kind, mode="front"):
    sprite = load_sprite(SRC / src_name)
    phases = [0, 0.55, 1, 0.55, 0, -0.55, -1, -0.55]
    frames = []
    for phase in phases:
        if kind == "player":
            frames.append(split_walk_frame(sprite, phase, mode))
        else:
            frames.append(hover_frame(sprite, phase, kind))

    # GIF transparency works best when quantized with a stable transparent color.
    converted = []
    for frame in frames:
        bg = Image.new("RGBA", frame.size, (1, 2, 3, 0))
        bg.alpha_composite(frame)
        pal = bg.convert("P", palette=Image.Palette.ADAPTIVE, colors=255)
        alpha = bg.getchannel("A")
        mask = alpha.point(lambda a: 255 if a <= 8 else 0)
        pal.paste(255, mask)
        converted.append(pal)
    converted[0].save(
        OUT / out_name,
        save_all=True,
        append_images=converted[1:],
        duration=95,
        loop=0,
        transparency=255,
        disposal=2,
        optimize=False,
    )


def main():
    jobs = [
        ("player_matingti_front.png", "player_front_walk.gif", "player", "front"),
        ("player_matingti_back.png", "player_back_walk.gif", "player", "front"),
        ("player_matingti_side.png", "player_side_walk.gif", "player", "side"),
        ("boss_1_薯条虫.png", "boss_fries.gif", "fries", "front"),
        ("boss_2_汉堡豹.png", "boss_burger.gif", "burger", "side"),
        ("boss_3_可乐水母.png", "boss_jelly.gif", "jelly", "front"),
        ("boss_4_炸鸡犀牛.png", "boss_rhino.gif", "rhino", "side"),
        ("boss_5_炸鸡翼蝠.png", "boss_bat.gif", "bat", "front"),
        ("boss_6_鸡块龟.png", "boss_turtle.gif", "turtle", "front"),
        ("boss_7_鸡米花仓鼠.png", "boss_hamster.gif", "hamster", "front"),
        ("boss_8_原味鸡狮.png", "boss_lion.gif", "lion", "side"),
        ("boss_9_蛋挞鸮.png", "boss_owl.gif", "owl", "front"),
    ]
    for job in jobs:
        save_gif(*job)
        print("wrote", OUT / job[1])


if __name__ == "__main__":
    main()
