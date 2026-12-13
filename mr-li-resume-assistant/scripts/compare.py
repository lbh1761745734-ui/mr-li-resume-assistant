"""Make an offline numbered contact sheet from approved full-page renders. Python 3.9+."""
import argparse
from io import BytesIO
from pathlib import Path

def sheet(files, dest, thumb=False, letters=False):
    try:
        from PIL import Image, ImageDraw, ImageOps
    except ImportError:
        raise ValueError("需要 Pillow，也可直接并排查看原稿") from None
    if not 2 <= len(files) <= 6 or dest.suffix.lower() != ".png":
        raise ValueError("输出应为新 PNG，输入 2 至 6 个页面")
    if dest.exists() or dest.is_symlink():
        raise ValueError("输出已存在，另选新路径")
    if len({f.resolve() for f in files}) != len(files):
        raise ValueError("请不要重复同一路径")
    cols = 2 if len(files) in (2,4) else 3
    width, height = (220, 332) if thumb else (620, 870)
    canvas = Image.new("RGB", (cols*width, ((len(files)+cols-1)//cols)*height), "#e4e3df")
    draw = ImageDraw.Draw(canvas)
    for i, f in enumerate(files):
        if not f.is_file() or f.is_symlink():
            raise ValueError("需要本地普通文件")
        with Image.open(f) as original:
            if original.format not in ("JPEG","PNG") or getattr(original,"n_frames",1)!=1 or original.width*original.height > 32_000_000:
                raise ValueError("限 3200 万像素内的单帧 PNG 或 JPEG")
            img = ImageOps.exif_transpose(original)
            img.thumbnail((width-40,height-74),getattr(Image, "Resampling",Image).LANCZOS)
            rgba = img.convert("RGBA")
        x = i % cols * width
        y = i // cols * height
        left = x+(width-rgba.width)//2
        top = y+52
        draw.rectangle((left,top,left+rgba.width-1,top+rgba.height-1),fill="white")
        canvas.paste(rgba,(left,top),rgba.getchannel("A"))
        label = Image.new("L",(14,14))
        number = chr(65+i) if letters else f"{i+1:02d}"
        ImageDraw.Draw(label).text((3 if letters else 1,0),number,fill=255)
        canvas.paste("#131413",(left,y+9,left+36,y+45),label.resize((36,36)))
    buffer = BytesIO()
    canvas.save(buffer,format="PNG")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("xb") as out:
        out.write(buffer.getvalue())
    print("已生成对照",dest,len(files),"页")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--letters", action="store_true", help="使用旧版字母 A–F，默认整页编号 01–06")
    ap.add_argument("--thumb", action="store_true", help="内部小图对照，页面宽度最多 180 像素")
    ap.add_argument("destination", type=Path)
    ap.add_argument("inputs", type=Path, nargs="+")
    args = ap.parse_args()
    try:
        sheet(args.inputs,args.destination,args.thumb,args.letters)
    except (OSError, ValueError, RuntimeError) as exc:
        ap.error(str(exc))
