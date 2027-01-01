"""view_image: crop/resize local handout images and return them as visual input."""
import base64
import io


def view_image(toolbox, args):
    from PIL import Image, ImageOps
    from ._core import ToolError, rel_posix, require_file, now_tag
    root = toolbox.root
    try:
        p, rel = require_file(root, args.get("path"))
    except ToolError as exc:
        return "Error: %s" % exc
    box = args.get("box")
    try:
        with Image.open(p) as im:
            im.seek(0)
            im = ImageOps.exif_transpose(im)
            orig_w, orig_h = im.size
            if im.mode in ("RGBA", "LA", "P", "PA"):
                im = im.convert("RGBA")
                bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
                bg.alpha_composite(im)
                im = bg.convert("RGB")
            elif im.mode != "RGB":
                im = im.convert("RGB")
            crop = None
            if box is not None:
                if not isinstance(box, (list, tuple)) or len(box) != 4:
                    return "Error: box must be an array of 4 numbers [x0,y0,x1,y1] normalized to 0..1."
                x0, y0, x1, y1 = [float(v) for v in box]
                x0 = max(0.0, min(1.0, x0)); y0 = max(0.0, min(1.0, y0))
                x1 = max(0.0, min(1.0, x1)); y1 = max(0.0, min(1.0, y1))
                px0, py0, px1, py1 = int(round(x0 * orig_w)), int(round(y0 * orig_h)), int(round(x1 * orig_w)), int(round(y1 * orig_h))
                if px1 <= px0 or py1 <= py0:
                    return "Error: invalid box after applying to %dx%d; real pixel crop [%d,%d,%d,%d] is empty." % (orig_w, orig_h, px0, py0, px1, py1)
                crop = (px0, py0, px1, py1)
                im = im.crop(crop)
            w, h = im.size
            max_edge = 1800
            if max(w, h) > max_edge:
                scale = max_edge / float(max(w, h))
                im = im.resize((max(1, int(round(w * scale))), max(1, int(round(h * scale)))), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=85)
    except Exception as exc:
        return "Error: could not open image %s: %s" % (rel, exc)
    data = buf.getvalue()
    written = ""
    try:
        out_dir = root / "scratch" / "derived"
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / (p.stem + "_" + now_tag() + ".jpg")
        out.write_bytes(data)
        written = rel_posix(root, out)
    except Exception:
        written = ""
    text = "Viewed %s: original %dx%d; displayed %dx%d; crop box=%s; output JPEG %dx%d (%d bytes)." % (rel, orig_w, orig_h, im.width, im.height, crop or "none (full image)", im.width, im.height, len(data))
    if written:
        text += " Processed copy saved at %s." % written
    text += " To inspect a detail call view_image again with box=[x0,y0,x1,y1] normalized 0..1 (left-top-right-bottom)."
    return {"content": text, "images": [{"mimeType": "image/jpeg", "data": base64.b64encode(data).decode("ascii"), "name": p.stem + ".jpg"}]}
