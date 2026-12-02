"""Compose and verify Play artwork from Android and Wear OS emulator captures."""
import argparse
import math
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets/play/en-US"
SOURCE = ROOT / "assets/source/studio-plate.png"
INK = "#F0F5EB"
MUTED = "#B4C2AD"
VOLT = "#BBF56B"
RESAMPLE = Image.Resampling.LANCZOS
FONT_DIR = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"


def font(size, regular=False):
    name = "segoeui.ttf" if regular else "bahnschrift.ttf"
    return ImageFont.truetype(str(FONT_DIR / name), size)


def label(draw, xy, text, size, color=INK, regular=False):
    draw.multiline_text(xy, text, font=font(size, regular), fill=color, spacing=5, anchor="la")


def screenshot(path, expected=None):
    with Image.open(path) as image:
        image = image.convert("RGB")
    if expected is not None and image.size != expected:
        raise ValueError(f"{path.name}: expected {expected}, got {image.size}")
    return image


def save(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path, optimize=True)
    return path


def round_mask(size, radius):
    mask = Image.new("L", size)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius, fill=255)
    return mask


def disc(base, image, left, top, diameter):
    shape = diameter, diameter
    base.paste(image.resize(shape, RESAMPLE), (left, top), round_mask(shape, diameter // 2))


def plate(size, brightness=1.0):
    with Image.open(SOURCE) as source:
        image = ImageOps.fit(source.convert("RGB"), size, RESAMPLE)
    if brightness < 1:
        image = Image.blend(Image.new("RGB", size, "#101510"), image, brightness)
    return image


def watch(base, face, x, y, diameter):
    draw = ImageDraw.Draw(base)
    strap = round(diameter * .42)
    draw.rounded_rectangle((x - strap // 2, y - int(diameter * .73),
                            x + strap // 2, y + int(diameter * .73)),
                           radius=strap // 7, fill="#151A16", outline="#283128", width=2)
    for direction in (-1, 1):
        for index in range(6):
            line_y = y + direction * int(diameter * (.5 + index * .033))
            draw.line((x - strap * .39, line_y, x + strap * .39, line_y),
                      "#242C25", width=max(1, diameter // 160))
    radius = diameter // 2
    draw.rounded_rectangle((x + radius - 2, y - 37, x + radius + diameter // 30, y - 10),
                           radius=5, fill="#69756B")
    draw.rounded_rectangle((x + radius - 2, y + 12, x + radius + diameter // 38, y + 39),
                           radius=5, fill="#39453A")
    draw.ellipse((x - radius - 3, y - radius - 3, x + radius + 3, y + radius + 3), fill="#050805")
    bevel = max(11, diameter // 26)
    for inset in range(bevel):
        sheen = round(67 + 48 * math.sin(math.pi * inset / bevel)) if inset < 6 else 43 - inset
        edge = (sheen, sheen + 6, sheen + 1)
        draw.ellipse((x - radius + inset, y - radius + inset, x + radius - inset, y + radius - inset), outline=edge)
    disc(base, face, x - radius + bevel, y - radius + bevel, diameter - 2 * bevel)


def handset(base, screen, x, y, width):
    height = round(width * screen.height / screen.width)
    left, top = x - width // 2, y
    draw = ImageDraw.Draw(base)
    draw.rounded_rectangle((left - 18, top - 18, left + width + 19, top + height + 25), 48, fill="#050705")
    draw.rounded_rectangle((left - 11, top - 11, left + width + 11, top + height + 11),
                           41, fill="#090C09", outline="#6D796E", width=3)
    draw.rounded_rectangle((left + width + 10, top + height // 4, left + width + 16,
                            top + height // 4 + 74), 3, fill="#606C60")
    shape = width, height
    base.paste(screen.resize(shape, RESAMPLE), (left, top), round_mask(shape, 32))


def banner(face):
    image = plate((1024, 500), .76)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((64, 125, 109, 131), 2, fill=VOLT)
    label(draw, (64, 145), "XB Watch\nFaces", 70)
    label(draw, (68, 328), "Digital dial for Wear OS", 25, MUTED, True)
    watch(image, face, 751, 252, 348)
    save(image, OUT / "feature-graphic.png")


def phone_marketing(phones):
    shots = (
        ("volt", "Time at a glance", "A bold digital dial for Wear OS.", VOLT),
        ("ice", "Pick your accent", "Volt, Ice, Ember, or Mono.", "#86D9F7"),
        ("ambient", "Always-on preview", "See the dial stripped back to the time.", "#E7EBE6"),
        ("setup", "Set up your watch", "Find the face and customize it on Wear OS.", "#FF9E70"),
    )
    for index, (name, title, copy, color) in enumerate(shots, 1):
        image = plate((1080, 1920), .72)
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((86, 105, 142, 112), 3, fill=color)
        label(draw, (80, 133), title, 76)
        label(draw, (85, 242), copy, 32, MUTED, True)
        handset(image, phones[name], 540, 393, 753)
        save(image, OUT / "phone-framed" / f"{index:02d}-{name}.png")


def video(faces, phones):
    from imageio_ffmpeg import get_ffmpeg_exe

    clean_detail = OUT / "xb-watch-faces-preview.mp4"
    with tempfile.TemporaryDirectory(prefix="xb-preview-") as folder:
        scratch = Path(folder)
        shots = (
            ("XB Watch Faces", "A digital dial for Wear OS", ("volt",)),
            ("Pick your accent", "Volt  /  Ice  /  Ember  /  Mono", ("ice", "ember", "mono")),
            ("Two complications", "Choose the short-text data you need.", ("volt",)),
            ("Always-on display", "Just the time when your screen dims.", ("ambient",)),
            ("Set up your watch", "Preview and install through Google Play.", ()),
        )
        clips = []
        for index, (title, copy, colors) in enumerate(shots):
            image = plate((1920, 1080), .76)
            draw = ImageDraw.Draw(image)
            if len(colors) == 3:
                label(draw, (105, 120), title, 97)
                label(draw, (110, 239), copy, 35, MUTED, True)
                for x, color in zip((425, 960, 1495), colors):
                    watch(image, faces[color], x, 660, 402)
            else:
                draw.rounded_rectangle((108, 415, 178, 423), 3, fill=VOLT)
                label(draw, (104, 449), title, 86)
                label(draw, (110, 566), copy, 36, MUTED, True)
                if colors:
                    watch(image, faces[colors[0]], 1370, 540, 676)
                else:
                    handset(image, phones["setup"], 1400, 90, 497)
            slide = save(image, scratch / f"shot-{index}.png")
            clip = scratch / f"shot-{index}.mp4"
            duration = 4 if index == 4 else 5
            frames = duration * 30
            zoom = f"scale=3840:2160,zoompan=z='1+0.018*on/{frames}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={frames}:s=1920x1080:fps=30"
            filters = f"{zoom},format=yuv420p,fade=t=in:st=0:d=0.23,fade=t=out:st={duration - .23}:d=0.23"
            subprocess.run([get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y",
                            "-i", str(slide), "-vf", filters, "-frames:v", str(frames),
                            "-c:v", "libx264", "-preset", "fast", "-crf", "19", str(clip)], check=True)
            clips.append(f"file '{clip.name}'")
        manifest = scratch / "concat.txt"
        manifest.write_text("\n".join(clips) + "\n", encoding="utf-8")
        subprocess.run([get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-y",
                        "-f", "concat", "-safe", "0", "-i", str(manifest),
                        "-c", "copy", "-movflags", "+faststart", str(clean_detail)], check=True)


def source_assets(captures, with_video):
    specifications = {
        "phone": ((1080, 1920), ("volt", "ice", "ambient", "setup")),
        "desktop": ((1920, 1080), ("volt", "ice", "ambient", "setup")),
        "tablet-7": ((1920, 1080), ("volt", "ember", "ambient", "setup")),
        "tablet-10": ((2560, 1440), ("volt", "mono", "ambient", "setup")),
    }
    phones = {}
    for device, (size, scenes) in specifications.items():
        for index, scene in enumerate(scenes, 1):
            image = screenshot(captures / f"{device}-{scene}.png", size)
            save(image, OUT / device / f"{index:02d}-{scene}.png")
            if device == "phone":
                phones[scene] = image
    for index, (filename, size) in enumerate((
        ("fold-unfolded-square-volt.png", (1600, 1600)),
        ("fold-unfolded-landscape-ice.png", (1920, 1440)),
        ("fold-cover-volt.png", (1200, 1920)),
    ), 1):
        save(screenshot(captures / filename, size), OUT / "foldable" / f"{index:02d}-{filename}")
    faces = {}
    for index, name in enumerate(("volt", "ice", "ember", "mono", "ambient"), 1):
        image = screenshot(captures / f"wear-{name}.png")
        if image.width != image.height or image.width < 384:
            raise ValueError(f"The {name} Wear OS capture must be square and at least 384px.")
        save(image, OUT / "wear-os" / f"{index:02d}-{name}.png")
        faces[name] = image
    icon = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    disc(icon, faces["volt"].convert("RGBA"), 0, 0, 512)
    save(icon, OUT / "app-icon.png")
    save(icon.resize((450, 450), RESAMPLE), ROOT / "wear/src/main/res/drawable-nodpi/face_preview.png")
    banner(faces["volt"])
    phone_marketing(phones)
    if with_video:
        video(faces, phones)


def verify():
    counts = {"phone": 4, "phone-framed": 4, "foldable": 3, "desktop": 4,
              "tablet-7": 4, "tablet-10": 4, "wear-os": 5}
    fold = [(1, 1), (4, 3), (10, 16)]
    for family, count in counts.items():
        files = sorted((OUT / family).glob("*.png"))
        if len(files) != count:
            raise ValueError(f"{family}: expected {count} PNG files, got {len(files)}")
        for index, path in enumerate(files):
            with Image.open(path) as image:
                w, h = image.size
                if family == "foldable":
                    minimum, maximum, ratio = 960, 3840, fold[index]
                elif family == "wear-os":
                    minimum, maximum, ratio = 384, 3840, (1, 1)
                elif family in ("desktop", "tablet-10"):
                    minimum, maximum, ratio = 1080, 7680, (16, 9)
                else:
                    minimum, maximum = 320, 3840
                    ratio = (9, 16) if family.startswith("phone") else (16, 9)
                if image.mode != "RGB" or not minimum <= min(w, h) <= max(w, h) <= maximum:
                    raise ValueError(f"Invalid format or dimensions for {path}")
                if w * ratio[1] != h * ratio[0] or path.stat().st_size > 8_000_000:
                    raise ValueError(f"Invalid ratio or byte size for {path}")
        print(f"{family}: {count} images OK")
    for filename, size, mode, limit in (
        ("app-icon.png", (512, 512), "RGBA", 1_024_000),
        ("feature-graphic.png", (1024, 500), "RGB", 15_000_000),
    ):
        file = OUT / filename
        with Image.open(file) as image:
            if (image.size, image.mode) != (size, mode) or file.stat().st_size > limit:
                raise ValueError(f"Invalid {filename}")
        print(f"{filename}: {size[0]}x{size[1]} OK")
    listing = (OUT / "listing.md").read_text(encoding="utf-8")
    for section, limit in (("Short description", 80), ("Full description", 4000)):
        copy = listing.split(f"## {section}\n", 1)[1].split("\n## ", 1)[0].strip()
        if not 0 < len(copy) <= limit:
            raise ValueError(f"{section}: {len(copy)} characters")
        print(f"{section}: {len(copy)}/{limit} characters")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", type=Path, default=ROOT / "captures")
    parser.add_argument("--video", action="store_true")
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if not args.verify_only:
        source_assets(args.captures, args.video)
    verify()
