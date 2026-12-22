#!/usr/bin/env python3
"""CrawlRaven report deck engine: builds a branded .pptx from a report JSON file.

Usage:
    pip install python-pptx pillow   # if they are not installed
    python build_deck.py report.json "Report name - example.com - Dec 2026.pptx"

One engine for every CrawlRaven report skill. The JSON has a cover block and an
ordered list of slides; each slide has a "type" and the fields that type reads.
The types and their fields are in references/deck-data.md. Charts are native
PowerPoint charts, so they stay editable in PowerPoint and Keynote.
scripts/export.py then makes the PDF. Image paths (logo, screenshots) are
relative to the JSON file. The script prints WARNING lines for anything it had
to skip or work around.
"""
import json
import os
import sys
import tempfile

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_MARKER_STYLE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

W, H = Inches(13.333), Inches(7.5)
MX = Inches(0.6)
WHITE = RGBColor(255, 255, 255)
INK = RGBColor(0x0F, 0x17, 0x2A)
WARNINGS = []
# Friendlier names for the original monthly-report slide types.
ALIASES = {"tiles": "highlights", "wins": "highlights", "bars": "grew", "positions": "rankings",
           "work": "shipped", "setback": "fix", "actions": "next"}


def warn(msg):
    if msg not in WARNINGS:
        WARNINGS.append(msg)


def rgb(value, default="000000"):
    v = str(value or default).strip().lstrip("#")
    if len(v) == 3:
        v = "".join(c * 2 for c in v)
    try:
        return RGBColor(int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))
    except ValueError:
        warn(f"Colour {value!r} is not a hex colour; used #{default}.")
        return rgb(default)


def mix(a, b, t):
    """Blend colour a towards b by t (0..1)."""
    return RGBColor(*[int(a[i] + (b[i] - a[i]) * t) for i in range(3)])


def luminance(c):
    def ch(v):
        v = v / 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


class Theme:
    """Light theme from the client's brand. A brand colour too light for white text
    (yellow, lime, sky blue) is darkened until white text on it reads at about 4.5:1."""

    def __init__(self, brand, legacy_color=None):
        b = brand or {}
        primary = rgb(b.get("primary") or legacy_color, "4338CA")
        while luminance(primary) > 0.18:
            primary = mix(primary, INK, 0.15)
        self.primary = primary
        self.secondary = rgb(b.get("secondary") or b.get("primary") or legacy_color, "6366F1")
        # Montserrat for headlines and big numbers, Roboto for everything else.
        # A client font is used only when the user asks for it (brand.heading_font / brand.body_font).
        self.font = b.get("body_font") or "Roboto"
        self.head_font = b.get("heading_font") or "Montserrat"
        self.ink = INK
        self.muted = RGBColor(0x5B, 0x64, 0x76)
        self.tile = RGBColor(0xF6, 0xF6, 0xFA)
        self.line = RGBColor(0xE4, 0xE4, 0xEC)
        self.soft = rgb(b.get("soft")) if b.get("soft") else mix(self.secondary, WHITE, 0.88)
        self.before = RGBColor(0xCB, 0xCF, 0xDA)
        self.good = RGBColor(0x15, 0x80, 0x3D)
        self.bad = RGBColor(0xB4, 0x23, 0x18)
        self.good_bg = mix(WHITE, self.good, 0.16)
        self.bad_bg = mix(WHITE, self.bad, 0.14)


def notes(slide, value):
    if value:
        slide.notes_slide.notes_text_frame.text = str(value)


def num(v):
    try:
        return float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return 0.0


def fit(text, sizes):
    """Pick a font size by text length: sizes = [(max_chars, size), ...]; the last is the floor."""
    n = len(str(text or ""))
    for limit, size in sizes:
        if n <= limit:
            return size
    return sizes[-1][1]


def png_path(path):
    """python-pptx takes PNG/JPG/GIF/BMP/TIFF. WebP and friends go through Pillow.
    SVG needs cairosvg; without it, return None and the caller falls back to text."""
    if not path or not os.path.exists(path):
        return None
    ext = os.path.splitext(path)[1].lower()
    if ext in (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".tif", ".tiff"):
        return path
    out = tempfile.mkstemp(suffix=".png")[1]
    if ext == ".svg":
        try:
            import cairosvg  # optional
            cairosvg.svg2png(url=path, write_to=out, output_height=400)
            return out
        except Exception:
            warn(f"{os.path.basename(path)} is an SVG and could not be converted, so the name is shown as text. Use a PNG logo.")
            return None
    try:
        from PIL import Image
        Image.open(path).convert("RGBA").save(out)
        return out
    except Exception:
        warn(f"Could not read the image {os.path.basename(path)}; skipped it.")
        return None


# ---------------- primitives ----------------
class Kit:
    def __init__(self, theme):
        self.t = theme

    def text(self, s, x, y, w, h, value, size=14, bold=False, color=None, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, wrap=True, spacing=None):
        box = s.shapes.add_textbox(int(x), int(y), int(w), int(h))
        tf = box.text_frame
        tf.word_wrap = wrap
        tf.vertical_anchor = anchor
        tf.margin_left = tf.margin_right = Inches(0.02)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        lines = value if isinstance(value, list) else [value]
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = align
            if spacing:
                p.line_spacing = spacing
            r = p.add_run()
            r.text = "" if line is None else str(line)
            r.font.size = Pt(size)
            r.font.bold = bold
            r.font.color.rgb = color or self.t.ink
            r.font.name = self.t.head_font if (bold and size >= 20) else self.t.font
        return box

    def bullets(self, s, x, y, w, h, items, size=14, color=None, bullet_color=None, gap=6):
        """A list with real bullets, a hanging indent and space between items."""
        from pptx.oxml.ns import qn
        from lxml import etree
        box = s.shapes.add_textbox(int(x), int(y), int(w), int(h))
        tf = box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = Inches(0.02)
        tf.margin_top = tf.margin_bottom = Inches(0.02)
        indent = int(Pt(size * 1.05))
        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(gap)
            p.line_spacing = 1.08
            pPr = p._p.get_or_add_pPr()
            pPr.set("marL", str(indent))
            pPr.set("indent", str(-indent))
            buClr = etree.SubElement(pPr, qn("a:buClr"))
            clr = etree.SubElement(buClr, qn("a:srgbClr"))
            clr.set("val", str(bullet_color or self.t.primary))
            buSz = etree.SubElement(pPr, qn("a:buSzPct"))
            buSz.set("val", "100000")
            buFont = etree.SubElement(pPr, qn("a:buFont"))
            buFont.set("typeface", self.t.font)
            bu = etree.SubElement(pPr, qn("a:buChar"))
            bu.set("char", "•")
            r = p.add_run()
            r.text = str(it)
            r.font.size = Pt(size)
            r.font.color.rgb = color or self.t.ink
            r.font.name = self.t.font
        return box

    @staticmethod
    def est_lines(text, width, size):
        per = max(int(width / Inches(0.0082 * size)), 1)
        return max(1, -(-len(str(text)) // per))

    def list_height(self, items, width, size, gap=6):
        width = width - Pt(size * 1.05)
        n = sum(self.est_lines(it, width, size) for it in items)
        return Pt(n * size * 1.3 + len(items) * gap)

    def rect(self, s, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE, line=None, radius=0.08):
        r = s.shapes.add_shape(shape, int(x), int(y), int(w), int(h))
        r.fill.solid()
        r.fill.fore_color.rgb = fill
        if line is None:
            r.line.fill.background()
        else:
            r.line.color.rgb = line
            r.line.width = Pt(1)
        r.shadow.inherit = False
        if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            r.adjustments[0] = radius
        return r

    def pill(self, s, x, y, label, good, size=12):
        t = self.t
        fg, bg = (t.good, t.good_bg) if good is True else (t.bad, t.bad_bg) if good is False else (t.muted, t.tile)
        w = Inches(0.35 + 0.0105 * size * len(str(label)))
        p = self.rect(s, x, y, w, Inches(0.024 * size + 0.08), bg, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        tf = p.text_frame
        tf.word_wrap = False
        tf.margin_left = tf.margin_right = Inches(0.04)
        tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        para = tf.paragraphs[0]
        para.alignment = PP_ALIGN.CENTER
        r = para.add_run()
        r.text = str(label)
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.color.rgb = fg
        r.font.name = t.font
        return p

    def line(self, s, x1, y1, x2, y2, color, width=1.5):
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, int(x1), int(y1), int(x2), int(y2))
        c.line.color.rgb = color
        c.line.width = Pt(width)
        try:
            c.shadow.inherit = False
        except Exception:
            pass
        return c

    def picture(self, s, path, x, y, w, h):
        """Place an image cropped to fill the box from the top (screenshots keep their header)."""
        path = png_path(path)
        if not path:
            return None
        from PIL import Image
        iw, ih = Image.open(path).size
        box_ratio = h / w
        pic = s.shapes.add_picture(path, int(x), int(y), int(w))
        img_ratio = ih / iw
        if img_ratio > box_ratio:
            pic.crop_bottom = 1 - box_ratio / img_ratio
            pic.height = int(h)
        else:
            pic.height = int(w * img_ratio)
        pic.line.color.rgb = self.t.line
        pic.line.width = Pt(1)
        return pic

    def chart_style(self, ch, size=11):
        ch.font.size = Pt(size)
        ch.font.name = self.t.font
        ch.font.color.rgb = self.t.muted


# ---------------- deck ----------------
def score_value(v):
    """A 0-100 score as an int, or None for letter grades and text."""
    try:
        n = float(str(v).strip().split("/")[0])
    except (TypeError, ValueError):
        return None
    return int(round(n)) if 0 <= n <= 100 else None


def score_band(n):
    """0-49 Poor, 50-79 Needs work, 80-100 Good."""
    return ("Good", "good") if n >= 80 else ("Needs work", "warn") if n >= 50 else ("Poor", "bad")


def strip_brand(text):
    """White-label: remove CrawlRaven mentions from a source line."""
    import re
    t = re.sub(r"\s*(,\s*)?(via|from|through|using) CrawlRaven('s)?", "", str(text))
    return re.sub(r"\bCrawlRaven\b ?", "", t).replace("  ", " ").strip(" ,;")


class Deck:
    def __init__(self, data, base_dir):
        self.d = data
        self.white = bool(data.get("white_label"))
        self.base = base_dir
        self.t = Theme(data.get("brand"), data.get("brand_color"))
        self.k = Kit(self.t)
        self.prs = Presentation()
        self.prs.slide_width, self.prs.slide_height = W, H
        self.blank = self.prs.slide_layouts[6]
        self.n = 0
        p = data.get("period", {})
        self.name = data.get("client") or data.get("site", "")
        self.footer = data.get("footer") or (f'{self.name}  ·  {p.get("start", "")} to {p.get("end", "")}' if p.get("start") else self.name)
        self._logo = None
        lp = self.path((data.get("brand") or {}).get("logo"))
        if lp:
            if os.path.exists(lp):
                self._logo = png_path(lp)
            else:
                warn(f"Logo file not found: {lp}. The name is shown as text.")

    def path(self, rel):
        if not rel:
            return None
        return rel if os.path.isabs(rel) else os.path.join(self.base, rel)

    def has_file(self, rel):
        return bool(rel) and os.path.exists(self.path(rel) or "")

    def new_slide(self):
        s = self.prs.slides.add_slide(self.blank)
        bg = s.background.fill
        bg.solid()
        bg.fore_color.rgb = WHITE
        return s

    def logo(self, s, x, y, h, max_w):
        """The logo at height h, capped at max_w wide; the client name as text if there is no logo."""
        if self._logo:
            from PIL import Image
            iw, ih = Image.open(self._logo).size
            w = int(h * iw / ih)
            if w > max_w:
                w, h = int(max_w), int(max_w * ih / iw)
            s.shapes.add_picture(self._logo, int(x), int(y), int(w), int(h))
            return
        self.k.text(s, x, y, max_w, h, self.name, max(int(h / 12700 * 0.6), 12), True, self.t.primary)

    def frame(self, eyebrow, headline):
        """Eyebrow and headline across the top, logo top right, footer. Sets self.box (x, y, w, h)."""
        k, t = self.k, self.t
        self.n += 1
        s = self.new_slide()
        if not headline:
            warn(f"Slide {self.n} ({eyebrow}) has no headline. Every slide needs a full-sentence takeaway.")
        k.rect(s, 0, 0, W, Inches(0.09), t.primary)
        k.text(s, MX, Inches(0.38), Inches(9), Inches(0.3), (eyebrow or "").upper(), 11, True, t.primary)
        size = fit(headline, [(70, 28), (100, 26), (130, 23), (999, 20)])
        k.text(s, MX, Inches(0.68), W - 2 * MX - Inches(1.8), Inches(1.15), headline or "", size, True, t.ink, spacing=0.95)
        lh = Inches(0.31)
        if self._logo:
            from PIL import Image
            iw, ih = Image.open(self._logo).size
            if iw / ih < 3:            # compact or square logo: give it more height
                lh = Inches(0.5)
        self.logo(s, W - MX - Inches(1.6), Inches(0.3), lh, Inches(1.6))
        k.rect(s, MX, H - Inches(0.5), W - 2 * MX, Emu(9525), t.line)
        k.text(s, MX, H - Inches(0.44), Inches(9), Inches(0.3), self.footer, 9, False, t.muted)
        k.text(s, W - MX - Inches(1), H - Inches(0.44), Inches(1), Inches(0.3), str(self.n), 9, False, t.muted, PP_ALIGN.RIGHT)
        self.box = (MX, Inches(2.0), W - 2 * MX, H - Inches(2.6))
        return s

    # ---- components ----
    def c_tiles(self, s, box, wins, big=48, label=16, cols=2):
        k, t = self.k, self.t
        x0, y0, bw, bh = box
        wins = [w for w in (wins or []) if w][:4]
        if not wins:
            return
        cols = min(cols, len(wins))
        rows = (len(wins) + cols - 1) // cols
        gap = Inches(0.22)
        tw = (bw - gap * (cols - 1)) / cols
        th = (bh - gap * (rows - 1)) / rows
        for i, w in enumerate(wins):
            x = x0 + (i % cols) * (tw + gap)
            y = y0 + (i // cols) * (th + gap)
            first = i == 0
            k.rect(s, x, y, tw, th, t.primary if first else t.tile, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
            pad = Inches(0.25)
            k.text(s, x + pad, y + pad * 0.8, tw - 2 * pad, th * 0.45, w.get("big", ""),
                   fit(w.get("big"), [(6, big), (9, big - 10), (99, big - 18)]), True, WHITE if first else t.primary)
            k.text(s, x + pad, y + th * 0.5, tw - 2 * pad, th * 0.25, w.get("label", ""), label, True, WHITE if first else t.ink)
            if w.get("sub"):
                k.text(s, x + pad, y + th * 0.5 + Pt(label * 2.6), tw - 2 * pad, th * 0.22, w["sub"], label - 2, False,
                       mix(WHITE, t.primary, 0.25) if first else t.muted)

    def c_line_chart(self, s, box, categories, series, number_format="#,##0", size=11):
        """series: list of (name, values, color, dashed, width)."""
        k, t = self.k, self.t
        x, y, w, h = box
        cd = CategoryChartData()
        cd.categories = categories
        for name, vals, *_ in series:
            cd.add_series(name, [None if v is None else num(v) for v in vals])
        ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, int(x), int(y), int(w), int(h), cd).chart
        k.chart_style(ch, size)
        ch.has_title = False
        ch.has_legend = True
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.color.rgb = t.muted
        va = ch.value_axis
        va.has_major_gridlines = True
        va.major_gridlines.format.line.color.rgb = t.line
        va.format.line.fill.background()
        va.tick_labels.number_format = number_format
        va.tick_labels.number_format_is_linked = False
        va.tick_labels.font.color.rgb = t.muted
        ca = ch.category_axis
        ca.format.line.color.rgb = t.line
        ca.tick_labels.font.color.rgb = t.muted
        for ser, (name, vals, color, dashed, width) in zip(ch.plots[0].series, series):
            ser.smooth = False
            ser.format.line.color.rgb = color
            ser.format.line.width = Pt(width)
            if dashed:
                ser.format.line.dash_style = MSO_LINE_DASH_STYLE.DASH
                ser.marker.style = XL_MARKER_STYLE.NONE
            else:
                ser.marker.style = XL_MARKER_STYLE.CIRCLE
                ser.marker.size = 8
                ser.marker.format.fill.solid()
                ser.marker.format.fill.fore_color.rgb = color
                ser.marker.format.line.color.rgb = color
                dls = ser.data_labels
                dls.show_value = True
                dls.number_format = number_format
                dls.number_format_is_linked = False
                dls.position = XL_LABEL_POSITION.ABOVE
                dls.font.size = Pt(size)
                dls.font.bold = True
                dls.font.color.rgb = color
        return ch

    def c_bars(self, s, box, v, size=11):
        k, t = self.k, self.t
        x, y, w, h = box
        pages = [p for p in (v.get("pages") or []) if p][:5]
        if not pages:
            return
        cd = CategoryChartData()
        cd.categories = [p.get("label") or p.get("page", "") for p in pages]
        cd.add_series(v.get("before_label", "Before"), [num(p.get("before")) for p in pages])
        cd.add_series(v.get("now_label", "Now"), [num(p.get("now")) for p in pages])
        ch = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, int(x), int(y), int(w), int(h), cd).chart
        k.chart_style(ch, size)
        ch.font.color.rgb = t.ink
        ch.has_legend = True
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.color.rgb = t.muted
        ca = ch.category_axis
        ca.reverse_order = True
        ca.format.line.color.rgb = t.line
        ca.tick_labels.font.color.rgb = t.ink
        va = ch.value_axis
        va.visible = False
        va.has_major_gridlines = False
        plot = ch.plots[0]
        plot.gap_width = 55
        plot.overlap = -5
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = "#,##0"
        dl.number_format_is_linked = False
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.font.size = Pt(size - 1)
        dl.font.color.rgb = t.muted
        for ser, col in zip(plot.series, (t.before, t.primary)):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = col

    def c_change_list(self, s, box, pages, size=12):
        k, t = self.k, self.t
        x, y, w, h = box
        pages = [p for p in (pages or []) if p][:5]
        step = h / max(len(pages), 1)
        longest = max([len(str(p.get("change") or "")) for p in pages] + [0])
        off = max(Inches(1.15), Inches(0.35 + 0.0105 * size * longest) + Inches(0.15)) if longest else 0
        for i, p in enumerate(pages):
            yy = y + i * step
            if p.get("change"):
                k.pill(s, x, yy, p["change"], p.get("good", True), size)
            label = p.get("label", "")
            per_line = max(int((w - off) / Inches(0.0078 * size)), 1)
            lines = max(1, -(-len(label) // per_line))
            k.text(s, x + off, yy, w - off, Inches(0.3) * lines, label, size, True, t.ink)
            if p.get("detail"):
                k.text(s, x + off, yy + Pt(size * 1.35 * lines + size * 0.3), w - off, Inches(0.3), p["detail"], size - 1, False, t.muted)

    def c_dumbbells(self, s, box, queries, size=12):
        """Position movement: a track from #1 (left, best) to the worst position, before dot to now dot."""
        k, t = self.k, self.t
        x, y, w, h = box
        qs = [q for q in (queries or []) if q][:5]
        if not qs:
            return
        worst = max(max(num(q.get("before")), num(q.get("now"))) for q in qs)
        top = 10 if worst <= 10 else 20 if worst <= 20 else 30 if worst <= 30 else 50 if worst <= 50 else 100
        lw = Inches(3.3)
        tx, tw = x + lw, w - lw - Inches(0.3)
        row = h / (len(qs) + 1)
        pos = lambda p: tx + tw * (min(max(num(p), 1), top) - 1) / (top - 1)
        k.rect(s, tx, y, pos(10) - tx, row * len(qs) + Inches(0.2), t.soft)
        k.text(s, tx, y - Inches(0.32), Inches(3.4), Inches(0.3), "Shaded: Google's first page (1 to 10)", size - 2, True, t.primary)
        for p in (1, 10, top):
            k.text(s, pos(p) - Inches(0.4), y + row * len(qs) + Inches(0.25), Inches(0.8), Inches(0.3), f"#{p}", size - 2, False, t.muted, PP_ALIGN.CENTER)
        d = Inches(0.2)
        for i, q in enumerate(qs):
            cy = y + row * (i + 0.85)
            label = q.get("label", "")
            k.text(s, x, cy - Inches(0.17), lw - Inches(0.2), Inches(0.34), label, fit(label, [(28, size), (99, size - 2)]), True, t.ink, PP_ALIGN.RIGHT)
            b, n = pos(q.get("before")), pos(q.get("now"))
            k.line(s, min(b, n), cy, max(b, n), cy, t.secondary, 3)
            k.rect(s, b - d / 2, cy - d / 2, d, d, t.before, MSO_SHAPE.OVAL)
            k.rect(s, n - d / 2, cy - d / 2, d, d, t.primary, MSO_SHAPE.OVAL)
            k.text(s, b + Inches(0.12), cy - Inches(0.36), Inches(0.8), Inches(0.25), f'{num(q.get("before")):.1f}', size - 2, False, t.muted)
            k.text(s, n - Inches(0.9), cy - Inches(0.36), Inches(0.78), Inches(0.25), f'{num(q.get("now")):.1f}', size - 1, True, t.primary, PP_ALIGN.RIGHT)

    def c_shot(self, s, box, rel, caption=None):
        k, t = self.k, self.t
        x, y, w, h = box
        p = self.path(rel)
        ch = Inches(0.3) if caption else 0
        k.rect(s, x, y, w, Inches(0.22), t.tile, line=t.line)          # browser bar
        for i, col in enumerate(("FF5F57", "FEBC2E", "28C840")):
            k.rect(s, x + Inches(0.1 + i * 0.14), y + Inches(0.07), Inches(0.08), Inches(0.08), rgb(col), MSO_SHAPE.OVAL)
        k.picture(s, p, x, y + Inches(0.22), w, h - Inches(0.22) - ch)
        if caption:
            k.text(s, x, y + h - ch + Inches(0.05), w, ch, caption, 9, False, t.muted, PP_ALIGN.CENTER)

    def check_shot(self, rel):
        if rel and not self.has_file(rel):
            warn(f"Screenshot not found: {rel}. The slide was laid out without it.")
        return self.has_file(rel)

    # ---------------- slides ----------------
    def cover(self):
        d, k, t = self.d, self.k, self.t
        s = self.new_slide()
        p = d.get("period", {})
        k.rect(s, 0, H - Inches(2.3), W, Inches(2.3), t.soft)
        k.rect(s, 0, H - Inches(2.3), W, Inches(0.08), t.primary)
        self.logo(s, MX, Inches(0.75), Inches(0.55), Inches(4))
        tw = W * 0.85
        k.text(s, MX, Inches(2.05), tw, Inches(0.4), (d.get("report_title") or "SEO report").upper(), 15, True, t.primary)
        big = d.get("cover_title") or p.get("month") or p.get("end", "")
        k.text(s, MX, Inches(2.45), tw, Inches(1.2), big, fit(big, [(18, 54), (30, 40), (999, 32)]), True, t.ink)
        k.text(s, MX, Inches(3.55), tw, Inches(0.5), self.name, 26, False, t.ink)
        line = d.get("cover_subtitle") or (f'{p.get("start", "")} to {p.get("end", "")}' if p.get("start") else "")
        if p.get("compare_start") and not d.get("cover_subtitle"):
            line += f'  ·  compared with {p["compare_start"]} to {p.get("compare_end", "")}'
        k.text(s, MX, Inches(4.15), tw, Inches(0.4), line, 14, False, t.muted)
        yb = H - Inches(1.5)
        if d.get("agency"):
            k.text(s, MX, yb, Inches(9), Inches(0.4), f'Prepared by {d["agency"]}', 18, True, t.ink)
        k.text(s, MX, yb + Inches(0.45), Inches(9), Inches(0.4), "Data: " + (strip_brand(d.get("source", "Google Search Console and GA4")) if self.white else d.get("source", "Google Search Console and GA4 via CrawlRaven")), 11, False, t.muted)
        notes(s, d.get("cover_note"))

    def s_highlights(self, v):
        s = self.frame(v.get("eyebrow") or "This month's wins", v.get("headline"))
        self.c_tiles(s, self.box, v.get("wins"))
        notes(s, v.get("note"))

    def s_trend(self, v):
        k, t = self.k, self.t
        s = self.frame(v.get("eyebrow") or "Traffic from Google", v.get("headline"))
        x, y, w, h = self.box
        side = Inches(2.7)
        ch_h = h - (Inches(0.5) if v.get("callout") else 0)
        metric = v.get("metric_label", "Clicks per week")
        series = [(f'{metric}, {v.get("current_label", "this period")}', v.get("current"), t.primary, False, 3)]
        if v.get("previous"):
            series.append((f'{metric}, {v.get("previous_label", "previous period")}', v.get("previous"), t.before, True, 2.25))
        if not v.get("kpis"):
            side = 0
        self.c_line_chart(s, (x - Inches(0.1), y - Inches(0.05), w - side, ch_h), v.get("categories"), series)
        kx, ky = x + w - side + Inches(0.2), y + Inches(0.1)
        kps = (v.get("kpis") or [])[:3]
        step = min(Inches(1.45), (ch_h - Inches(0.1)) / max(len(kps), 1))
        for kp in kps:
            k.text(s, kx, ky, side - Inches(0.2), Inches(0.3), kp.get("label", ""), 12, True, t.muted)
            k.text(s, kx, ky + Inches(0.28), side - Inches(0.2), Inches(0.6), kp.get("now", ""), 30, True, t.ink)
            if kp.get("change"):
                k.pill(s, kx, ky + Inches(0.88), kp["change"], kp.get("good"), 11)
            ky += step
        if v.get("callout"):
            k.text(s, x, y + h - Inches(0.4), w, Inches(0.4), v["callout"], 12, False, t.muted)
        notes(s, v.get("note"))

    def s_goal(self, v):
        k, t = self.k, self.t
        start, now, goal = num(v.get("start_value")), num(v.get("now_value")), num(v.get("goal_value"))
        if not goal:
            warn("The goal slide has no goal_value, so it was skipped. Ask the user for the goal.")
            return
        pct = (now - start) / (goal - start) * 100 if goal > start else 0
        if pct < 0:
            warn("The goal slide's current value is below the start value, so progress shows 0%. Say so in the headline, or use a table of KPIs instead.")
            pct = 0
        s = self.frame(v.get("eyebrow") or "Goal progress", v.get("headline"))
        x, y, w, h = self.box
        cats = v.get("categories") or []
        series = [(v.get("actual_label") or "Clicks per 28 days", v.get("actual"), t.primary, False, 3.5)]
        if v.get("on_track"):
            series.append(("Straight line to the goal", v.get("on_track"), t.muted, True, 2))
        series.append((v.get("goal_label") or "Goal", [goal] * len(cats), t.good, True, 2))
        side = Inches(3.0)
        ch_h = h - (Inches(0.5) if v.get("caption") else 0)
        ch = self.c_line_chart(s, (x - Inches(0.1), y - Inches(0.05), w - side, ch_h), cats, series)
        ch.value_axis.minimum_scale = 0
        ch.value_axis.maximum_scale = max([goal] + [num(a) for a in (v.get("actual") or [])]) * 1.1
        sx, sw = x + w - side + Inches(0.2), side - Inches(0.2)
        yy = y + Inches(0.1)
        k.text(s, sx, yy, sw, Inches(0.3), "OF THE WAY TO THE GOAL", 11, True, t.primary)
        k.text(s, sx, yy + Inches(0.3), sw, Inches(1.0), f"{pct:.0f}%", 54, True, t.primary)
        yy += Inches(1.4)
        k.rect(s, sx, yy, sw, Inches(0.22), t.tile, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        k.rect(s, sx, yy, max(Inches(0.22), sw * min(max(pct, 0), 100) / 100), Inches(0.22), t.primary, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
        rows = [("Now", f"{now:,.0f}")]
        if v.get("on_track_value") not in (None, ""):
            rows.append(("On the straight line", f'{num(v["on_track_value"]):,.0f}'))
        rows.append(("Goal", f"{goal:,.0f} by {v.get('goal_date', '')}".strip()))
        yy += Inches(0.5)
        for lab, val in rows:
            k.text(s, sx, yy, sw, Inches(0.28), lab, 11, False, t.muted)
            k.text(s, sx, yy + Inches(0.24), sw, Inches(0.4), val, 18, True, t.ink)
            yy += Inches(0.72)
        if v.get("example"):
            k.pill(s, sx, yy + Inches(0.02), "Example goal, for this sample", None, 10)
        if v.get("caption"):
            k.text(s, x, y + h - Inches(0.4), w, Inches(0.4), v["caption"], 12, False, t.muted)
        notes(s, v.get("note"))

    def s_grew(self, v):
        s = self.frame(v.get("eyebrow") or "What grew", v.get("headline"))
        x, y, w, h = self.box
        has_shot = self.check_shot(v.get("screenshot"))
        rw = Inches(4.6) if has_shot else Inches(4.2)
        cw = w - rw - Inches(0.2)
        self.c_bars(s, (x - Inches(0.1), y - Inches(0.1), cw, h + Inches(0.05)), v)
        rx = x + cw + Inches(0.2)
        if has_shot:
            sh = min(Inches(2.75), h * 0.55)
            self.c_shot(s, (rx, y, rw, sh), v["screenshot"], v.get("screenshot_caption"))
            self.c_change_list(s, (rx, y + sh + Inches(0.2), rw, h - sh - Inches(0.2)), (v.get("pages") or [])[:3], 11)
        else:
            self.c_change_list(s, (rx, y + Inches(0.2), rw, h - Inches(0.2)), v.get("pages"), 12)
        notes(s, v.get("note"))

    def s_rankings(self, v):
        k, t = self.k, self.t
        st = v.get("stat") or {}
        s = self.frame(v.get("eyebrow") or "Rankings", v.get("headline"))
        x, y, w, h = self.box
        if st:
            lw = Inches(3.4)
            k.rect(s, x, y, lw, h, t.primary, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
            k.text(s, x + Inches(0.3), y + Inches(0.3), lw - Inches(0.6), Inches(1.3), st.get("big", ""), 72, True, WHITE)
            k.text(s, x + Inches(0.3), y + Inches(1.7), lw - Inches(0.6), Inches(1.0), st.get("label", ""), 17, True, WHITE)
            k.text(s, x + Inches(0.3), y + Inches(2.8), lw - Inches(0.6), Inches(1.6), st.get("sub", ""), 12, False, mix(WHITE, t.primary, 0.2))
            x, w = x + lw + Inches(0.4), w - lw - Inches(0.4)
        k.text(s, x, y, w, Inches(0.3), "AVERAGE POSITION IN GOOGLE, BEFORE AND NOW (LOWER IS BETTER)", 11, True, t.muted)
        self.c_dumbbells(s, (x, y + Inches(0.75), w, h - Inches(0.9)), v.get("queries"))
        notes(s, v.get("note"))

    def s_shipped(self, v):
        k, t = self.k, self.t
        s = self.frame(v.get("eyebrow") or "Work delivered", v.get("headline"))
        x, y, w, h = self.box
        stats = (v.get("stats") or [])[:2]
        allitems = v.get("items") or []
        if len(allitems) > 4:
            warn(f"shipped has {len(allitems)} items; the slide shows the first 4. Put the total in stats and list the rest in the note.")
        items = allitems[:4]
        shots = [i for i in items if self.check_shot(i.get("screenshot"))][:2]
        sx = x
        for st in stats:
            k.text(s, sx, y - Inches(0.05), Inches(1.5), Inches(0.7), st.get("big", ""), 36, True, t.primary)
            k.text(s, sx + Inches(1.45), y + Inches(0.07), Inches(2.7), Inches(0.6), st.get("label", ""), 12, False, t.ink)
            sx += Inches(4.4)
        y0 = y + (Inches(0.95) if stats else 0)
        foot = Inches(0.5) if v.get("source_note") else 0
        sw = Inches(4.3)
        lw = w - (sw + Inches(0.3) if shots else 0)
        rh = min(Inches(0.86), (h - (y0 - y) - foot) / max(len(items), 1))
        for i, it in enumerate(items):
            yy = y0 + i * rh
            k.rect(s, x, yy, lw, rh - Inches(0.1), t.tile, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.1)
            k.text(s, x + Inches(0.2), yy + Inches(0.12), Inches(0.95), Inches(0.5), it.get("date", ""), 12, True, t.primary)
            tw = (lw - Inches(1.3)) * 0.58
            k.text(s, x + Inches(1.15), yy + Inches(0.08), tw, Inches(0.3), it.get("title", ""), 14, True, t.ink)
            k.text(s, x + Inches(1.15), yy + Inches(0.38), tw, Inches(0.3), it.get("page", ""), 10, False, t.muted)
            if it.get("result"):
                k.text(s, x + Inches(1.15) + tw, yy + Inches(0.12), lw - Inches(1.35) - tw, Inches(0.5), it["result"], 12, True, t.good, PP_ALIGN.RIGHT)
        if shots:
            shx = x + w - sw
            shh = (rh * len(items) - Inches(0.25)) / len(shots)
            for j, it in enumerate(shots):
                self.c_shot(s, (shx, y0 + j * (shh + Inches(0.15)), sw, shh), it["screenshot"])
        if v.get("source_note"):
            k.text(s, x, y + h - Inches(0.42), w, Inches(0.42), v["source_note"], 10, False, t.muted)
        notes(s, v.get("note"))

    def s_fix(self, v):
        k, t = self.k, self.t
        s = self.frame(v.get("eyebrow") or "One thing to fix", v.get("headline"))
        x, y, w, h = self.box
        pr, ac = v.get("problem") or {}, v.get("action") or {}
        if not ac.get("when"):
            warn("The fix has no date (action.when). The setback must come with its fix and a date.")
        gap, pad, size = Inches(0.5), Inches(0.25), 14
        pw = (w - gap) * 0.45
        ax, aw = x + pw + gap, w - pw - gap
        k.rect(s, x, y, pw, h, t.tile, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
        k.rect(s, x, y, Inches(0.08), h, t.bad)
        k.text(s, x + pad, y + pad * 0.7, pw - 2 * pad, Inches(0.3), v.get("problem_label") or "THE SETBACK", size - 3, True, t.bad)
        k.text(s, x + pad, y + pad * 0.7 + Inches(0.3), pw - 2 * pad, Inches(0.35), pr.get("label", ""), size - 1, True, t.muted)
        k.text(s, x + pad, y + pad * 0.7 + Inches(0.62), pw * 0.55, Inches(0.8), pr.get("now", ""), 42, True, t.ink)
        if pr.get("change"):
            k.pill(s, x + pad + Inches(1.65), y + pad * 0.7 + Inches(0.85), pr["change"], False, size - 2)
        if pr.get("before"):
            k.text(s, x + pad, y + pad * 0.7 + Inches(1.45), pw - 2 * pad, Inches(0.3), f'was {pr["before"]}', size - 3, False, t.muted)
        if pr.get("why"):
            k.text(s, x + pad, y + Inches(2.35), pw - 2 * pad, h - Inches(2.5), pr["why"], fit(pr["why"], [(200, 12), (999, 11)]), False, t.ink)
        k.rect(s, x + pw + Inches(0.08), y + h / 2 - Inches(0.2), gap - Inches(0.16), Inches(0.4), t.primary, MSO_SHAPE.RIGHT_ARROW)
        k.rect(s, ax, y, aw, h, t.soft, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
        k.rect(s, ax, y, Inches(0.08), h, t.primary)
        k.text(s, ax + pad, y + pad * 0.7, aw - 2 * pad, Inches(0.3), v.get("action_label") or "THE FIX", size - 3, True, t.primary)
        if ac.get("when"):
            pl = k.pill(s, ax + aw - pad - Inches(1.8), y + pad * 0.6, ac["when"], True, size - 4)
            pl.left = int(ax + aw - pad - pl.width)
        what = ac.get("what", "")
        k.text(s, ax + pad, y + pad * 0.7 + Inches(0.35), aw - 2 * pad, h * 0.5, what, fit(what, [(140, 16), (220, 14), (999, 12)]), True, t.ink, spacing=1.0)
        if ac.get("measure"):
            k.text(s, ax + pad, y + h - Inches(1.0), aw - 2 * pad, Inches(0.8), [v.get("measure_label") or "HOW WE'LL KNOW IT WORKED", ac["measure"]], size - 3, False, t.muted)
        notes(s, v.get("note"))

    def s_next(self, v):
        k, t = self.k, self.t
        acts = [a if isinstance(a, dict) else {"title": a} for a in (v.get("actions") or [])][:4]
        if not acts:
            warn("The next slide has no actions, so it was skipped.")
            return
        s = self.frame(v.get("eyebrow") or "Next month", v.get("headline"))
        x, y, w, h = self.box
        y, h, size = y + Inches(0.2), h - Inches(0.4), 20
        step = h / len(acts)
        cd = Inches(0.62)
        for i, a in enumerate(acts, 1):
            yy = y + (i - 1) * step
            c = k.rect(s, x, yy, cd, cd, t.primary, MSO_SHAPE.OVAL)
            tf = c.text_frame
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf.margin_left = tf.margin_right = 0
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(i)
            r.font.size = Pt(size)
            r.font.bold = True
            r.font.color.rgb = WHITE
            r.font.name = t.font
            tx = x + cd + Inches(0.25)
            right = (Inches(0.5 + 0.0105 * 14 * len(str(a["when"])))) if a.get("when") else 0
            k.text(s, tx, yy - Inches(0.02), w - (tx - x) - right, Inches(0.4), a.get("title", ""), size, True, t.ink)
            if a.get("why"):
                k.text(s, tx, yy + Pt(size * 1.5), w - (tx - x) - right, Inches(0.4), a["why"], 15, False, t.muted)
            if a.get("when"):
                pl = k.pill(s, x + w - Inches(1.3), yy + Inches(0.05), a["when"], None, 14)
                pl.left = int(x + w - pl.width)
        notes(s, v.get("note"))


    # ================= NEW TYPES (shared by all report skills) =================
    STATUS = {"good": "good", "ok": "good", "pass": "good", "done": "good",
              "warn": None, "medium": None, "watch": None, "partial": None,
              "bad": "bad", "fail": "bad", "high": "bad", "critical": "bad", "missing": "bad"}

    def status_color(self, status):
        t = self.t
        k = self.STATUS.get(str(status or "").lower(), "x")
        return t.good if k == "good" else t.bad if k == "bad" else rgb("D97706") if k is None else t.muted

    def s_scorecard(self, v):
        """Scored areas. items: [{area, score (0-100), finding}] (max 6); overall: {big: score, sub}.
        Scores get a colour from their band (0-49 Poor, 50-79 Needs work, 80-100 Good) unless status is set.
        Letter grades still work (grade: "B" with a status)."""
        k, t = self.k, self.t
        items = (v.get("items") or [])[:6]
        if not items:
            warn("scorecard has no items, skipped.")
            return
        s = self.frame(v.get("eyebrow") or "Site health", v.get("headline"))
        x, y, w, h = self.box
        if v.get("overall"):
            ow = Inches(2.9)
            o = v["overall"]
            k.rect(s, x, y, ow, h, t.primary, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
            k.text(s, x + Inches(0.3), y + Inches(0.3), ow - Inches(0.6), Inches(0.3), (o.get("label") or "OVERALL SCORE").upper(), 12, True, WHITE)
            on = score_value(o.get("big"))
            if on is not None:
                band, _ = score_band(on)
                nb = k.text(s, x + Inches(0.3), y + Inches(0.6), ow - Inches(0.5), Inches(1.3), str(on), 72 if on < 100 else 60, True, WHITE, wrap=False)
                para = nb.text_frame.paragraphs[0]
                r2 = para.add_run()
                r2.text = " /100"
                r2.font.size, r2.font.bold, r2.font.name = Pt(18), True, t.head_font
                r2.font.color.rgb = mix(WHITE, t.primary, 0.35)
                pl = k.pill(s, x + Inches(0.3), y + Inches(1.95), band, None, 12)
                pl.fill.fore_color.rgb = WHITE
                pl.text_frame.paragraphs[0].runs[0].font.color.rgb = t.primary
                sub_y = y + Inches(2.5)
            else:
                k.text(s, x + Inches(0.3), y + Inches(0.65), ow - Inches(0.6), Inches(1.4), o.get("big", ""), 72, True, WHITE)
                sub_y = y + Inches(2.1)
            k.text(s, x + Inches(0.3), sub_y, ow - Inches(0.6), y + h - sub_y - Inches(0.2), o.get("sub", ""), 13, False, mix(WHITE, t.primary, 0.2))
            x, w = x + ow + Inches(0.35), w - ow - Inches(0.35)
        cols = 2 if len(items) > 3 else 1
        rows = (len(items) + cols - 1) // cols
        gap = Inches(0.18)
        cw = (w - gap * (cols - 1)) / cols
        rh = (h - gap * (rows - 1)) / rows
        for i, it in enumerate(items):
            cx = x + (i % cols) * (cw + gap)
            cy = y + (i // cols) * (rh + gap)
            sn = score_value(it.get("score", it.get("grade")))
            status = it.get("status") or (score_band(sn)[1] if sn is not None else None)
            col = self.status_color(status)
            k.rect(s, cx, cy, cw, rh, t.tile, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
            k.rect(s, cx, cy, Inches(0.08), rh, col)
            gw = Inches(1.0)
            if sn is not None:
                k.text(s, cx + cw - gw - Inches(0.15), cy + Inches(0.1), gw, Inches(0.6), str(sn), 30, True, col, PP_ALIGN.RIGHT)
                k.text(s, cx + cw - gw - Inches(0.15), cy + Inches(0.62), gw, Inches(0.25), "/100", 10, True, t.muted, PP_ALIGN.RIGHT)
            else:
                k.text(s, cx + cw - gw - Inches(0.15), cy + Inches(0.12), gw, Inches(0.7), str(it.get("grade", "")), 32, True, col, PP_ALIGN.RIGHT)
            aw = cw - gw - Inches(0.5)
            area = it.get("area", "")
            asz = 15 if k.est_lines(area, aw, 15 * 1.1) == 1 else 14
            al = k.est_lines(area, aw, asz * 1.1)
            k.text(s, cx + Inches(0.3), cy + Inches(0.15), aw, Inches(0.3 * al), area, asz, True, t.ink)
            fy = cy + Inches(0.2 + 0.27 * al)
            f = it.get("finding", "")
            k.text(s, cx + Inches(0.3), fy, cw - gw - Inches(0.4), cy + rh - fy - Inches(0.1), f, fit(f, [(70, 12), (120, 11), (999, 10)]), False, t.muted)
        notes(s, v.get("note"))

    def s_table(self, v):
        """columns: [str]; rows: [[cell, ...]] (max 8 rows); a cell may be {"text", "status"} to colour it.
        widths: optional relative widths. highlight_row: index of a row to tint (e.g. the client)."""
        k, t = self.k, self.t
        cols = v.get("columns") or []
        rows = (v.get("rows") or [])
        if not cols or not rows:
            warn("table needs columns and rows, skipped.")
            return
        if len(rows) > 8:
            warn(f"table has {len(rows)} rows; the slide shows 8. Put the rest in the note.")
            rows = rows[:8]
        s = self.frame(v.get("eyebrow") or "", v.get("headline"))
        x, y, w, h = self.box
        foot = Inches(0.45) if v.get("caption") else 0
        widths = v.get("widths") or [1] * len(cols)
        tot = float(sum(widths))
        xs, acc = [], 0
        for wd in widths:
            xs.append(x + w * acc / tot)
            acc += wd
        cws = [w * wd / tot for wd in widths]
        rh = min(Inches(0.62), (h - foot - Inches(0.45)) / len(rows))
        size = 13 if rh >= Inches(0.55) else 12 if rh >= Inches(0.45) else 11
        k.rect(s, x, y, w, Inches(0.42), t.primary)
        for c, name in enumerate(cols):
            k.text(s, xs[c] + Inches(0.12), y + Inches(0.07), cws[c] - Inches(0.2), Inches(0.3), name, 11, True, WHITE)
        def cell_text(cell):
            return str(cell.get("text", "")) if isinstance(cell, dict) else str(cell if cell is not None else "")
        # one size for the whole table: shrink every cell if any cell would need more than 2 lines
        for _ in range(3):
            too_long = any(len(cell_text(cell)) > 2 * cws[c] / Inches(0.0075 * size * 1.0) for row in rows for c, cell in enumerate(row[:len(cols)]))
            if not too_long or size <= 10:
                break
            size -= 1
        yy = y + Inches(0.42)
        for r, row in enumerate(rows):
            fill = t.soft if r == v.get("highlight_row") else (t.tile if r % 2 else WHITE)
            k.rect(s, x, yy, w, rh, fill)
            for c, cell in enumerate(row[:len(cols)]):
                if isinstance(cell, dict):
                    txt, st = str(cell.get("text", "")), cell.get("status")
                else:
                    txt, st = str(cell if cell is not None else ""), None
                col = self.status_color(st) if st else (t.ink if c == 0 else t.ink)
                k.text(s, xs[c] + Inches(0.12), yy + Inches(0.08), cws[c] - Inches(0.2), rh - Inches(0.1), txt,
                       size, bool(st) or c == 0, col)
            yy += rh
        k.rect(s, x, yy, w, Emu(9525), t.line)
        if v.get("caption"):
            k.text(s, x, y + h - foot + Inches(0.05), w, foot, v["caption"], 10, False, t.muted)
        notes(s, v.get("note"))

    def s_cards(self, v):
        """2 to 4 text cards side by side. cards: [{title, body, tag, status good|warn|bad, big}]."""
        k, t = self.k, self.t
        cards = (v.get("cards") or [])[:4]
        if not cards:
            warn("cards has no cards, skipped.")
            return
        s = self.frame(v.get("eyebrow") or "", v.get("headline"))
        x, y, w, h = self.box
        gap = Inches(0.25)
        cw = (w - gap * (len(cards) - 1)) / len(cards)
        for i, c in enumerate(cards):
            cx = x + i * (cw + gap)
            col = self.status_color(c.get("status")) if c.get("status") else t.primary
            k.rect(s, cx, y, cw, h, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, line=t.line, radius=0.04)
            k.rect(s, cx + Inches(0.25), y + Inches(0.22), Inches(0.5), Pt(3), col)
            yy = y + Inches(0.4)
            if any(q.get("tag") for q in cards):
                k.text(s, cx + Inches(0.25), yy, cw - Inches(0.5), Inches(0.3), (c.get("tag") or "").upper(), 11, True, col)
                yy += Inches(0.35)
            if any(q.get("big") for q in cards):
                if c.get("big"):
                    # Montserrat is wide: shrink until the number fits on one line
                    bs = 40
                    while bs > 18 and len(str(c["big"])) * Inches(0.0098 * bs) > cw - Inches(0.5):
                        bs -= 2
                    k.text(s, cx + Inches(0.25), yy, cw - Inches(0.5), Inches(0.8), c["big"], bs, True, col, wrap=False)
                yy += Inches(0.85)
            title = c.get("title", "")
            longest = max((len(q.get("title", "")) for q in cards), default=0)
            tsize = fit("x" * longest, [(40, 18), (70, 16), (999, 14)])
            tlines = max(max(1, -(-len(q.get("title", "")) // max(int((cw - Inches(0.5)) * 0.85 / Inches(0.0082 * tsize)), 1))) for q in cards)
            k.text(s, cx + Inches(0.25), yy, cw - Inches(0.5), Pt(tsize * 1.3 * tlines), title, tsize, True, t.ink)
            yy += Pt(tsize * 1.3 * tlines) + Inches(0.2)
            body = c.get("body", "")
            bw, bh = cw - Inches(0.5), y + h - yy - Inches(0.2)
            if isinstance(body, list):
                bs = 11
                for cand in (15, 14, 13, 12):
                    if k.list_height(body, bw, cand) <= bh:
                        bs = cand
                        break
                k.bullets(s, cx + Inches(0.25), yy, bw, bh, body, bs, t.ink)
            else:
                k.text(s, cx + Inches(0.25), yy, bw, bh, body, fit(body, [(90, 15), (160, 13), (280, 12), (999, 11)]), False, t.muted, spacing=1.1)
        notes(s, v.get("note"))

    def s_timeline(self, v):
        """Phases left to right. phases: [{when, title, items: [str], outcome}] (max 4).
        Layout: numbered markers on a track, the "when" label above each marker,
        one card per phase below the track (title, bullets, optional outcome)."""
        k, t = self.k, self.t
        ph = (v.get("phases") or [])[:4]
        if not ph:
            warn("timeline has no phases, skipped.")
            return
        s = self.frame(v.get("eyebrow") or "The plan", v.get("headline"))
        x, y, w, h = self.box
        n = len(ph)
        gap = Inches(0.3)
        cw = (w - gap * (n - 1)) / n
        d = Inches(0.42)                           # marker diameter
        label_y = y - Inches(0.05)
        track_y = y + Inches(0.55)                 # marker centre line
        card_y = track_y + d / 2 + Inches(0.3)
        card_h = y + h - card_y
        # the track runs between the first and last marker centres, behind the markers
        first_cx = x + d / 2
        last_cx = x + (n - 1) * (cw + gap) + d / 2
        if n > 1:
            k.rect(s, first_cx, track_y - Pt(1.5), last_cx - first_cx, Pt(3), t.line)
        pad = Inches(0.28)
        inner = cw - 2 * pad
        # one font size for every card: the largest that fits the fullest card
        outcome_h = Inches(0.75)
        size = 12
        for cand in (16, 15, 14, 13, 12):
            fits = True
            for p in ph:
                th = Pt(18 * 1.25) * k.est_lines(p.get("title", ""), inner * 0.85, 18 if n <= 3 else 16)
                need = th + Inches(0.35) + k.list_height(p.get("items") or [], inner, cand) + (outcome_h if p.get("outcome") else 0)
                if need > card_h - 2 * pad:
                    fits = False
                    break
            if fits:
                size = cand
                break
        for i, p in enumerate(ph):
            cx = x + i * (cw + gap)
            first = i == 0
            # when label above the marker, never on the track
            k.text(s, cx, label_y, cw, Inches(0.3), (p.get("when") or "").upper(), 12, True, t.primary)
            m = k.rect(s, cx, track_y - d / 2, d, d, t.primary if first else WHITE, MSO_SHAPE.OVAL, line=t.primary)
            m.line.width = Pt(2)
            tf = m.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
            para = tf.paragraphs[0]
            para.alignment = PP_ALIGN.CENTER
            r = para.add_run()
            r.text = str(i + 1)
            r.font.size = Pt(14)
            r.font.bold = True
            r.font.name = t.font
            r.font.color.rgb = WHITE if first else t.primary
            # card
            k.rect(s, cx, card_y, cw, card_h, t.soft if first else WHITE, MSO_SHAPE.ROUNDED_RECTANGLE,
                   line=mix(t.primary, WHITE, 0.6) if first else t.line, radius=0.04)
            title = p.get("title", "")
            ts = 18 if n <= 3 else 16
            tl = max(k.est_lines(q.get("title", ""), inner * 0.85, ts) for q in ph)
            k.text(s, cx + pad, card_y + pad, inner, Pt(ts * 1.25) * tl, title, ts, True, t.ink, spacing=0.95)
            ly = card_y + pad + Pt(ts * 1.25) * tl + Inches(0.14)
            k.rect(s, cx + pad, ly, Inches(0.5), Pt(2), t.primary)
            items = p.get("items") or []
            if items:
                k.bullets(s, cx + pad, ly + Inches(0.2), inner, card_y + card_h - ly - pad - (outcome_h if p.get("outcome") else 0), items, size)
            if p.get("outcome"):
                oy = card_y + card_h - pad - outcome_h + Inches(0.1)
                k.rect(s, cx + pad, oy, inner, Emu(9525), t.line)
                k.text(s, cx + pad, oy + Inches(0.08), inner, Inches(0.25), "OUTCOME", 10, True, t.primary)
                k.text(s, cx + pad, oy + Inches(0.3), inner, Inches(0.4), p["outcome"], 12, True, t.ink)
        notes(s, v.get("note"))

    def s_compare(self, v):
        """Clustered bars, several series. categories: [str]; series: [{name, values}] (max 4 series, 8 categories).
        The first series is the client and is drawn in the brand colour."""
        k, t = self.k, self.t
        cats = (v.get("categories") or [])[:8]
        series = (v.get("series") or [])[:4]
        if not cats or not series:
            warn("compare needs categories and series, skipped.")
            return
        s = self.frame(v.get("eyebrow") or "Compared", v.get("headline"))
        x, y, w, h = self.box
        side = Inches(3.6) if v.get("takeaways") else 0
        foot = Inches(0.45) if v.get("caption") else 0
        cd = CategoryChartData()
        cd.categories = cats
        for se in series:
            cd.add_series(se.get("name", ""), [num(a) for a in (se.get("values") or [])][:len(cats)])
        horizontal = v.get("horizontal", True)
        ch = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED if horizontal else XL_CHART_TYPE.COLUMN_CLUSTERED,
                                int(x - Inches(0.1)), int(y - Inches(0.1)), int(w - side), int(h - foot + Inches(0.05)), cd).chart
        k.chart_style(ch, 11)
        ch.has_title = False
        ch.has_legend = len(series) > 1
        if ch.has_legend:
            ch.legend.position = XL_LEGEND_POSITION.TOP
            ch.legend.include_in_layout = False
            ch.legend.font.color.rgb = t.muted
        ca = ch.category_axis
        if horizontal:
            ca.reverse_order = True
        ca.format.line.color.rgb = t.line
        ca.tick_labels.font.color.rgb = t.ink
        va = ch.value_axis
        va.visible = False
        va.has_major_gridlines = False
        plot = ch.plots[0]
        plot.gap_width = 60
        plot.overlap = -5
        plot.has_data_labels = True
        dl = plot.data_labels
        dl.number_format = v.get("number_format", "#,##0")
        dl.number_format_is_linked = False
        dl.position = XL_LABEL_POSITION.OUTSIDE_END
        dl.font.size = Pt(10)
        dl.font.color.rgb = t.muted
        palette = [t.primary, mix(t.ink, WHITE, 0.45), t.before, mix(t.ink, WHITE, 0.7)]
        for ser, col in zip(plot.series, palette):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = col
        if side:
            self.c_change_list(s, (x + w - side + Inches(0.2), y + Inches(0.2), side - Inches(0.2), h - foot - Inches(0.2)), v["takeaways"], 12)
        if v.get("caption"):
            k.text(s, x, y + h - foot + Inches(0.05), w, foot, v["caption"], 10, False, t.muted)
        notes(s, v.get("note"))

    def s_statement(self, v):
        """One big sentence for executives, optional tiles below. text, tiles: [{big, label, sub}] (max 4)."""
        k, t = self.k, self.t
        s = self.frame(v.get("eyebrow") or "In one line", v.get("headline"))
        x, y, w, h = self.box
        tiles = (v.get("tiles") or [])[:4]
        txt = v.get("text", "")
        th = Inches(1.4) if txt else 0
        if txt:
            k.rect(s, x, y, Inches(0.1), th - Inches(0.2), t.primary)
            k.text(s, x + Inches(0.35), y, w - Inches(0.35), th, txt, fit(txt, [(90, 26), (140, 22), (999, 18)]), True, t.ink)
        if tiles:
            self.c_tiles(s, (x, y + th, w, h - th), tiles, big=44, label=14, cols=len(tiles))
        notes(s, v.get("note"))

    def s_cta(self, v):
        """Closing slide: the ask. text, steps: [str], contact."""
        k, t = self.k, self.t
        s = self.frame(v.get("eyebrow") or "Next step", v.get("headline"))
        x, y, w, h = self.box
        k.rect(s, x, y, w, h, t.soft, MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
        yy = y + Inches(0.4)
        if v.get("text"):
            k.text(s, x + Inches(0.5), yy, w - Inches(1), Inches(1.2), v["text"], fit(v["text"], [(80, 24), (140, 20), (999, 17)]), True, t.ink)
            yy += Inches(1.3)
        for i, st in enumerate((v.get("steps") or [])[:4], 1):
            k.rect(s, x + Inches(0.5), yy, Inches(0.45), Inches(0.45), t.primary, MSO_SHAPE.OVAL)
            k.text(s, x + Inches(0.5), yy + Inches(0.06), Inches(0.45), Inches(0.35), str(i), 14, True, WHITE, PP_ALIGN.CENTER)
            k.text(s, x + Inches(1.15), yy + Inches(0.05), w - Inches(1.7), Inches(0.45), st, 16, False, t.ink)
            yy += Inches(0.65)
        if v.get("contact"):
            k.text(s, x + Inches(0.5), y + h - Inches(0.7), w - Inches(1), Inches(0.4), v["contact"], 15, True, t.primary)
        notes(s, v.get("note"))

    def s_bullets(self, v):
        """A plain list slide for plain-language reports. items: [{title, detail}] or [str] (max 5)."""
        k, t = self.k, self.t
        items = [i if isinstance(i, dict) else {"title": i} for i in (v.get("items") or [])][:5]
        if not items:
            warn("bullets has no items, skipped.")
            return
        s = self.frame(v.get("eyebrow") or "", v.get("headline"))
        x, y, w, h = self.box
        step = h / len(items)
        for i, it in enumerate(items):
            yy = y + i * step
            k.rect(s, x, yy + Inches(0.08), Inches(0.14), Inches(0.14), t.primary, MSO_SHAPE.OVAL)
            k.text(s, x + Inches(0.4), yy, w - Inches(0.4), Inches(0.4), it.get("title", ""), 18, True, t.ink)
            if it.get("detail"):
                k.text(s, x + Inches(0.4), yy + Inches(0.42), w - Inches(0.4), step - Inches(0.45), it["detail"], 13, False, t.muted)
        notes(s, v.get("note"))


    def s_closing(self, v=None):
        """The last slide: thank you, prepared by, data sources, the ask, powered by CrawlRaven.
        Added automatically at the end of every deck. JSON: "closing": {title, message, contact,
        website, sources: [str]} or "closing": false to leave it out."""
        d, k, t = self.d, self.k, self.t
        v = v or {}
        self.n += 1
        s = self.new_slide()
        split = W * 0.56
        k.rect(s, 0, 0, split, H, t.primary)
        k.rect(s, split, 0, W - split, H, WHITE)
        # left: the close
        lx, lw = MX + Inches(0.1), split - MX - Inches(0.7)
        k.text(s, lx, Inches(1.35), lw, Inches(0.4), (v.get("eyebrow") or "Thank you").upper(), 14, True, mix(WHITE, t.primary, 0.3))
        title = v.get("title") or "Questions?"
        k.text(s, lx, Inches(1.8), lw, Inches(1.3), title, fit(title, [(14, 60), (26, 46), (999, 36)]), True, WHITE)
        msg = v.get("message") or "Reach out to us for any questions you may have."
        k.text(s, lx, Inches(3.15), lw, Inches(1.0), msg, 20, False, WHITE, spacing=1.1)
        contact = [c for c in (v.get("contact"), v.get("website")) if c]
        if contact:
            k.text(s, lx, Inches(4.35), lw, Inches(0.8), contact, 16, True, WHITE)
        # right: prepared by + sources
        rx, rw = split + Inches(0.6), W - split - Inches(1.2)
        self.logo(s, rx, Inches(1.0), Inches(0.5), Inches(2.6))
        yy = Inches(1.95)
        if d.get("agency"):
            k.text(s, rx, yy, rw, Inches(0.3), "PREPARED BY", 11, True, t.primary)
            k.text(s, rx, yy + Inches(0.3), rw, Inches(0.5), d["agency"], 22, True, t.ink)
            yy += Inches(1.0)
        k.text(s, rx, yy, rw, Inches(0.3), "PREPARED FOR", 11, True, t.primary)
        k.text(s, rx, yy + Inches(0.3), rw, Inches(0.5), self.name, 18, True, t.ink)
        yy += Inches(1.0)
        sources = v.get("sources") or d.get("sources")
        if not sources:
            src = d.get("source") or "Google Search Console and Google Analytics 4 via CrawlRaven"
            sources = [x.strip() for x in str(src).split(";") if x.strip()]
        if self.white:
            sources = [strip_brand(x) for x in sources if strip_brand(x)]
        k.text(s, rx, yy, rw, Inches(0.3), "DATA SOURCES", 11, True, t.primary)
        k.bullets(s, rx, yy + Inches(0.32), rw, H - yy - Inches(1.6), sources, 13, t.ink, gap=4)
        # bottom: powered by CrawlRaven (left out for white-label reports on paid plans)
        if not self.white:
            by = H - Inches(1.05)
            k.rect(s, split, by - Inches(0.15), W - split, Emu(9525), t.line)
            k.text(s, rx, by, Inches(2.6), Inches(0.3), "This report is powered by", 11, False, t.muted, anchor=MSO_ANCHOR.MIDDLE)
            mark = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "crawlraven-logo.png")
            if os.path.exists(mark):
                from PIL import Image
                iw, ih = Image.open(mark).size
                mh = Inches(0.26)
                s.shapes.add_picture(mark, int(rx + Inches(1.95)), int(by + Inches(0.02)), int(mh * iw / ih), int(mh))
            else:
                k.text(s, rx + Inches(1.95), by, Inches(2), Inches(0.3), "CrawlRaven", 13, True, t.ink)
            k.text(s, rx, by + Inches(0.4), rw, Inches(0.3), "SEO reports from live Search Console and GA4 data · crawlraven.com", 9, False, t.muted)
        notes(s, v.get("note") or "Close: thank them, invite questions, confirm the next step and date.")

    def build(self, out):
        slides = self.d.get("slides") or []
        if isinstance(slides, dict):          # monthly-report shape: {"highlights": {...}, ...}
            order = ("highlights", "trend", "goal", "grew", "rankings", "shipped", "fix", "next")
            slides = [dict(slides[k], type=k) for k in order if slides.get(k)] + \
                     [dict(v, type=k) for k, v in slides.items() if v and k not in order]
            self.d.setdefault("report_title", "Monthly SEO report")
        fn = {name[2:]: getattr(self, name) for name in dir(self) if name.startswith("s_")}
        fn.update(ALIASES and {a: fn[b] for a, b in ALIASES.items() if b in fn})
        self.cover()
        for i, v in enumerate(slides, 1):
            typ = (v or {}).get("type")
            if typ not in fn:
                warn(f"Slide {i} has unknown type '{typ}', skipped. Types: {', '.join(sorted(fn))}.")
                continue
            fn[typ](v)
        if self.d.get("closing") is not False and not any((v or {}).get("type") == "closing" for v in slides):
            self.s_closing(self.d.get("closing") if isinstance(self.d.get("closing"), dict) else {})
        self.prs.save(out)
        return self.n + 1


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit("usage: build_deck.py report.json out.pptx")
    with open(args[0], encoding="utf-8") as f:
        data = json.load(f)
    n = Deck(data, os.path.dirname(os.path.abspath(args[0]))).build(args[1])
    print(f"Saved {args[1]} ({n} slides)")
    for w in WARNINGS:
        print(f"WARNING: {w}")


if __name__ == "__main__":
    main()
