import base64
import io

from odoo.tools.image import image_data_uri
from odoo.tools.mimetypes import guess_mimetype


def product_report_image_src(env, product):
    """Return a PDF-safe image src for quotation/invoice reports."""
    if not product or not product.image_128:
        return ""

    raw = base64.b64decode(product.image_128)
    if not raw:
        return ""

    mimetype = guess_mimetype(raw, default="application/octet-stream")

    if mimetype == "image/svg+xml" or raw[:1] == b"<":
        png_bytes = _svg_to_png_bytes(raw)
        if png_bytes:
            return image_data_uri(base64.b64encode(png_bytes))
        return _product_report_image_url(env, product)

    png_bytes = _raster_to_png_bytes(raw)
    if png_bytes:
        return image_data_uri(base64.b64encode(png_bytes))

    converted = env["ir.qweb"]._get_converted_image_data_uri(product.image_128)
    if converted and not converted.endswith("base64,"):
        return converted

    return _product_report_image_url(env, product)


def _product_report_image_url(env, product):
    base_url = env["ir.config_parameter"].sudo().get_param("report.url") or product.get_base_url()
    return f"{base_url.rstrip('/')}/web/image/product.product/{product.id}/image_128"


def _svg_to_png_bytes(svg_bytes):
    try:
        import cairosvg
    except ImportError:
        return None
    try:
        return cairosvg.svg2png(bytestring=svg_bytes, output_width=128, output_height=128)
    except Exception:
        return None


def _raster_to_png_bytes(raw):
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return None
    try:
        image = Image.open(io.BytesIO(raw))
        image = ImageOps.exif_transpose(image)
        if image.mode in ("RGBA", "LA"):
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1])
            image = background
        elif image.mode == "P":
            image = image.convert("RGBA")
            background = Image.new("RGB", image.size, (255, 255, 255))
            background.paste(image, mask=image.split()[-1])
            image = background
        else:
            image = image.convert("RGB")
        image.thumbnail((128, 128), Image.Resampling.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, format="PNG", optimize=True)
        return buffer.getvalue()
    except Exception:
        return None
