"""Convert the WhalePi diagram SVGs into native, editable PowerPoint shapes.

Every rectangle, circle, line, curve and label becomes its own PowerPoint shape or text box
(grouped to mirror the SVG's <g> elements), so the diagrams can be edited in PowerPoint.
It supports the SVG features these diagrams use: rect, circle, ellipse, line, path
(M L H V C S Q T A Z, absolute and relative), text/tspan, <g> with translate(),
CSS class rules, linear gradients, dashes, opacity and arrow markers.

    python svg_to_pptx.py out.pptx "Dark=diagram_dark.svg" "Light=diagram_light.svg"

1 SVG unit = 1 pt, so the slide is the diagram's size and font sizes carry over unchanged.
"""
import math
import re
import sys
from copy import deepcopy

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR, MSO_AUTO_SIZE
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

SVG = "{http://www.w3.org/2000/svg}"
EMU = 12700  # one SVG unit = one point
SANS, MONO = "Arial", "Consolas"
INHERITED = {"fill", "stroke", "stroke-width", "stroke-dasharray", "stroke-linecap",
             "font-family", "font-size", "font-weight", "text-anchor",
             "marker-start", "marker-end"}


def emu(v):
    return int(round(v * EMU))


# --------------------------------------------------------------------------- CSS / styles
def parse_decls(text):
    out = {}
    for decl in text.split(";"):
        if ":" not in decl:
            continue
        k, v = decl.split(":", 1)
        k, v = k.strip(), v.strip()
        if k == "font":  # font: [weight] size family
            m = re.match(r"(?:(\d{3}|bold|normal)\s+)?([\d.]+)px\s+(.*)", v)
            if m:
                if m.group(1):
                    out["font-weight"] = m.group(1)
                out["font-size"] = m.group(2)
                out["font-family"] = m.group(3)
            continue
        out[k] = v
    return out


def parse_css(root):
    rules = {}
    for st in root.iter(SVG + "style"):
        for sel, body in re.findall(r"([^{}]+)\{([^}]*)\}", st.text or ""):
            for s in sel.split(","):
                s = s.strip()
                if s.startswith("."):
                    rules.setdefault(s[1:], {}).update(parse_decls(body))
    return rules


def resolve(el, parent, css):
    """Computed style: inherited from the parent, then presentation attributes,
    then class rules (which beat attributes in CSS), then the style attribute."""
    st = {k: v for k, v in parent.items() if k in INHERITED}
    for k in ("fill", "stroke", "stroke-width", "stroke-dasharray", "stroke-linecap",
              "opacity", "text-anchor", "font-size", "font-weight", "font-family",
              "marker-start", "marker-end"):
        if el.get(k) is not None:
            st[k] = el.get(k)
    for c in (el.get("class") or "").split():
        st.update(css.get(c, {}))
    if el.get("style"):
        st.update(parse_decls(el.get("style")))
    return st


def color(v):
    if not v or v == "none":
        return None
    v = v.strip()
    if v.startswith("#") and len(v) == 4:
        v = "#" + "".join(c * 2 for c in v[1:])
    return v


def num(v, d=0.0):
    try:
        return float(re.match(r"-?[\d.]+", str(v)).group(0))
    except Exception:
        return d


# --------------------------------------------------------------------------- paths
def tokens(d):
    return re.findall(r"[A-Za-z]|-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", d)


def arc_to_cubics(p0, rx, ry, phi, fa, fs, p):
    """SVG elliptical arc to cubic Bezier segments."""
    x1, y1 = p0
    x2, y2 = p
    if rx == 0 or ry == 0:
        return [("L", p)]
    phi = math.radians(phi)
    cp, sp = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = cp * dx + sp * dy, -sp * dx + cp * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num_ = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0, num_ / den)) * (-1 if fa == fs else 1)
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx = cp * cxp - sp * cyp + (x1 + x2) / 2
    cy = sp * cxp + cp * cyp + (y1 + y2) / 2

    def ang(u, v):
        a = math.atan2(u[0] * v[1] - u[1] * v[0], u[0] * v[0] + u[1] * v[1])
        return a

    t1 = ang((1, 0), ((x1p - cxp) / rx, (y1p - cyp) / ry))
    dt = ang(((x1p - cxp) / rx, (y1p - cyp) / ry), ((-x1p - cxp) / rx, (-y1p - cyp) / ry))
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    n = max(1, int(math.ceil(abs(dt) / (math.pi / 2))))
    seg, out = dt / n, []
    k = 4 / 3 * math.tan(seg / 4)

    def pt(t):
        x, y = rx * math.cos(t), ry * math.sin(t)
        return (cp * x - sp * y + cx, sp * x + cp * y + cy)

    def der(t):
        x, y = -rx * math.sin(t), ry * math.cos(t)
        return (cp * x - sp * y, sp * x + cp * y)

    t = t1
    for _ in range(n):
        a, b = pt(t), pt(t + seg)
        da, db = der(t), der(t + seg)
        out.append(("C", (a[0] + k * da[0], a[1] + k * da[1]),
                    (b[0] - k * db[0], b[1] - k * db[1]), b))
        t += seg
    return out


def parse_path(d):
    """Absolute segments: ('M', p) ('L', p) ('C', c1, c2, p) ('Z',)."""
    tk, i = tokens(d), 0
    segs, cur, start, cmd = [], (0.0, 0.0), (0.0, 0.0), None
    last_c2 = last_q = None

    def take(n):
        nonlocal i
        vals = [float(x) for x in tk[i:i + n]]
        i += n
        return vals

    while i < len(tk):
        if re.match(r"[A-Za-z]", tk[i]):
            cmd = tk[i]
            i += 1
            if cmd in "Zz":
                segs.append(("Z",))
                cur = start
                last_c2 = last_q = None
                continue
        rel = cmd.islower()
        C = cmd.upper()
        ox, oy = cur if rel else (0, 0)
        if C == "M":
            x, y = take(2)
            cur = start = (ox + x, oy + y)
            segs.append(("M", cur))
            cmd = "l" if rel else "L"  # implicit lineto after moveto
            last_c2 = last_q = None
        elif C == "L":
            x, y = take(2)
            cur = (ox + x, oy + y)
            segs.append(("L", cur))
            last_c2 = last_q = None
        elif C == "H":
            (x,) = take(1)
            cur = ((cur[0] if rel else 0) + x, cur[1])
            segs.append(("L", cur))
        elif C == "V":
            (y,) = take(1)
            cur = (cur[0], (cur[1] if rel else 0) + y)
            segs.append(("L", cur))
        elif C == "C":
            a = take(6)
            c1, c2, p = (ox + a[0], oy + a[1]), (ox + a[2], oy + a[3]), (ox + a[4], oy + a[5])
            segs.append(("C", c1, c2, p))
            cur, last_c2, last_q = p, c2, None
        elif C == "S":
            a = take(4)
            c1 = (2 * cur[0] - last_c2[0], 2 * cur[1] - last_c2[1]) if last_c2 else cur
            c2, p = (ox + a[0], oy + a[1]), (ox + a[2], oy + a[3])
            segs.append(("C", c1, c2, p))
            cur, last_c2, last_q = p, c2, None
        elif C in "QT":
            if C == "Q":
                a = take(4)
                q, p = (ox + a[0], oy + a[1]), (ox + a[2], oy + a[3])
            else:
                a = take(2)
                q = (2 * cur[0] - last_q[0], 2 * cur[1] - last_q[1]) if last_q else cur
                p = (ox + a[0], oy + a[1])
            c1 = (cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1]))
            c2 = (p[0] + 2 / 3 * (q[0] - p[0]), p[1] + 2 / 3 * (q[1] - p[1]))
            segs.append(("C", c1, c2, p))
            cur, last_q, last_c2 = p, q, None
        elif C == "A":
            rx, ry, phi, fa, fs, x, y = take(7)
            p = (ox + x, oy + y)
            segs.extend(arc_to_cubics(cur, rx, ry, phi, int(fa), int(fs), p))
            cur, last_c2, last_q = p, None, None
        else:
            raise ValueError(f"path command {cmd} not supported")
    return segs


# --------------------------------------------------------------------------- DrawingML helpers
A = "http://schemas.openxmlformats.org/drawingml/2006/main"


def E(tag, **attrs):
    el = etree.Element(qn(tag))
    for k, v in attrs.items():
        el.set(k, str(v))
    return el


def srgb(hexcol, alpha=None):
    c = E("a:srgbClr", val=hexcol.lstrip("#").upper())
    if alpha is not None and alpha < 1:
        c.append(E("a:alpha", val=int(alpha * 100000)))
    return c


def fill_el(st, grads):
    f = st.get("fill", "#000000")
    alpha = num(st.get("opacity", 1), 1) * num(st.get("fill-opacity", 1), 1)
    if f == "none":
        return E("a:noFill")
    m = re.match(r"url\(#([^)]+)\)", f)
    if m and m.group(1) in grads:
        g = grads[m.group(1)]
        gf = E("a:gradFill", rotWithShape="1")
        lst = E("a:gsLst")
        for off, col in g["stops"]:
            gs = E("a:gs", pos=int(off * 100000))
            gs.append(srgb(col, alpha))
            lst.append(gs)
        gf.append(lst)
        gf.append(E("a:lin", ang=int(g["angle"] * 60000), scaled="0"))
        return gf
    sf = E("a:solidFill")
    sf.append(srgb(color(f), alpha))
    return sf


def line_el(st):
    s = color(st.get("stroke"))
    ln = E("a:ln", w=emu(num(st.get("stroke-width", 1), 1)))
    if not s:
        ln.append(E("a:noFill"))
        return ln
    if st.get("stroke-linecap") == "round":
        ln.set("cap", "rnd")
    sf = E("a:solidFill")
    sf.append(srgb(s, num(st.get("opacity", 1), 1)))
    ln.append(sf)
    if st.get("stroke-dasharray") and st["stroke-dasharray"] not in ("0", "none"):
        parts = [num(x) for x in re.split(r"[ ,]+", st["stroke-dasharray"].strip())]
        sw = max(num(st.get("stroke-width", 1), 1), 0.1)
        if len(parts) == 1:
            parts *= 2
        cd = E("a:custDash")
        for d_, sp_ in zip(parts[0::2], parts[1::2]):
            cd.append(E("a:ds", d=int(d_ / sw * 100000), sp=int(sp_ / sw * 100000)))
        ln.append(cd)
    ln.append(E("a:round"))
    if st.get("marker-start", "none") != "none":
        ln.append(E("a:headEnd", type="triangle", w="med", len="med"))
    if st.get("marker-end", "none") != "none":
        ln.append(E("a:tailEnd", type="triangle", w="med", len="med"))
    return ln


def style_shape(shape, st, grads, has_fill=True):
    spPr = shape._element.spPr
    for tag in ("a:noFill", "a:solidFill", "a:gradFill", "a:ln"):
        for e in spPr.findall(qn(tag)):
            spPr.remove(e)
    geom = spPr.find(qn("a:prstGeom"))
    if geom is None:
        geom = spPr.find(qn("a:custGeom"))
    idx = list(spPr).index(geom) + 1
    spPr.insert(idx, fill_el(st, grads) if has_fill else E("a:noFill"))
    spPr.insert(idx + 1, line_el(st))
    style = shape._element.find(qn("p:style"))
    if style is not None:
        shape._element.remove(style)


def set_custgeom(shape, segs, x0, y0, w, h, closed_fill):
    spPr = shape._element.spPr
    old = spPr.find(qn("a:prstGeom"))
    cg = E("a:custGeom")
    for t in ("a:avLst", "a:gdLst", "a:ahLst", "a:cxnLst"):
        cg.append(E(t))
    cg.append(E("a:rect", l="0", t="0", r="r", b="b"))
    pl = E("a:pathLst")
    W, H = max(emu(w), 1), max(emu(h), 1)
    path = E("a:path", w=W, h=H)
    if not closed_fill:
        path.set("fill", "none")

    def P(p):
        return E("a:pt", x=emu(p[0] - x0), y=emu(p[1] - y0))

    for s in segs:
        if s[0] == "M":
            e = E("a:moveTo"); e.append(P(s[1]))
        elif s[0] == "L":
            e = E("a:lnTo"); e.append(P(s[1]))
        elif s[0] == "C":
            e = E("a:cubicBezTo")
            for p in s[1:]:
                e.append(P(p))
        else:
            e = E("a:close")
        path.append(e)
    pl.append(path)
    cg.append(pl)
    spPr.replace(old, cg)


# --------------------------------------------------------------------------- converter
class Converter:
    def __init__(self, svg_path):
        self.root = etree.parse(svg_path).getroot()
        self.css = parse_css(self.root)
        self.grads = {}
        for g in self.root.iter(SVG + "linearGradient"):
            x1, y1 = num(g.get("x1", 0)), num(g.get("y1", 0))
            x2, y2 = num(g.get("x2", 1)), num(g.get("y2", 0))
            angle = math.degrees(math.atan2(y2 - y1, x2 - x1)) % 360
            stops = [(num(s.get("offset", 0)), color(s.get("stop-color")))
                     for s in g.iter(SVG + "stop")]
            self.grads[g.get("id")] = {"angle": angle, "stops": stops}
        vb = [float(v) for v in self.root.get("viewBox").split()]
        self.width, self.height = vb[2], vb[3]

    def draw(self, shapes):
        group = shapes.add_group_shape()
        group.name = "Diagram"
        self._children(self.root, group.shapes, {}, (0, 0))
        return group

    def _children(self, el, shapes, st, off):
        for ch in el:
            if not isinstance(ch.tag, str):
                continue
            tag = ch.tag.replace(SVG, "")
            if tag in ("defs", "title", "desc", "style", "marker", "linearGradient"):
                continue
            cst = resolve(ch, st, self.css)
            if tag == "g":
                o = off
                m = re.match(r"translate\(\s*([-\d.]+)[ ,]+([-\d.]+)\s*\)", ch.get("transform", ""))
                if m:
                    o = (off[0] + float(m.group(1)), off[1] + float(m.group(2)))
                sub = shapes.add_group_shape()
                sub.name = "Group"
                self._children(ch, sub.shapes, cst, o)
                if len(sub.shapes) == 0:
                    sub._element.getparent().remove(sub._element)
            elif tag == "rect":
                self.rect(ch, shapes, cst, off)
            elif tag in ("circle", "ellipse"):
                self.ellipse(ch, shapes, cst, off, tag)
            elif tag == "line":
                p = [(num(ch.get("x1")), num(ch.get("y1"))), (num(ch.get("x2")), num(ch.get("y2")))]
                self.path(shapes, [("M", p[0]), ("L", p[1])], cst, off, "Line")
            elif tag == "path":
                self.path(shapes, parse_path(ch.get("d")), cst, off, "Path")
            elif tag == "text":
                self.text(ch, shapes, cst, off)

    def rect(self, el, shapes, st, off):
        x, y = num(el.get("x")) + off[0], num(el.get("y")) + off[1]
        w, h = num(el.get("width")), num(el.get("height"))
        rx = num(el.get("rx", el.get("ry", 0)))
        kind = MSO_SHAPE.ROUNDED_RECTANGLE if rx else MSO_SHAPE.RECTANGLE
        shp = shapes.add_shape(kind, Emu(emu(x)), Emu(emu(y)), Emu(emu(w)), Emu(emu(h)))
        if rx:
            shp.adjustments[0] = min(0.5, rx / max(min(w, h), 0.01))
        shp.name = "Box"
        style_shape(shp, st, self.grads)

    def ellipse(self, el, shapes, st, off, tag):
        cx, cy = num(el.get("cx")) + off[0], num(el.get("cy")) + off[1]
        rx = num(el.get("r")) if tag == "circle" else num(el.get("rx"))
        ry = num(el.get("r")) if tag == "circle" else num(el.get("ry"))
        shp = shapes.add_shape(MSO_SHAPE.OVAL, Emu(emu(cx - rx)), Emu(emu(cy - ry)),
                               Emu(emu(2 * rx)), Emu(emu(2 * ry)))
        shp.name = "Circle"
        style_shape(shp, st, self.grads)

    def path(self, shapes, segs, st, off, name):
        segs = [(s[0],) + tuple((p[0] + off[0], p[1] + off[1]) for p in s[1:]) for s in segs]
        pts = [p for s in segs for p in s[1:]]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]
        x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)
        shp = shapes.add_shape(MSO_SHAPE.RECTANGLE, Emu(emu(x0)), Emu(emu(y0)),
                               Emu(max(emu(x1 - x0), 1)), Emu(max(emu(y1 - y0), 1)))
        filled = st.get("fill", "#000000") != "none" and any(s[0] == "Z" for s in segs)
        set_custgeom(shp, segs, x0, y0, x1 - x0, y1 - y0, filled)
        shp.name = name
        style_shape(shp, st, self.grads, has_fill=filled)

    def text(self, el, shapes, st, off):
        runs = []

        def add(txt, s):
            if txt:
                runs.append((re.sub(r"\s+", " ", txt), s))

        add(el.text, st)
        for t in el:
            if isinstance(t.tag, str) and t.tag == SVG + "tspan":
                add(t.text, resolve(t, st, self.css))
                add(t.tail, st)
        if not runs:
            return
        runs[0] = (runs[0][0].lstrip(), runs[0][1])
        runs[-1] = (runs[-1][0].rstrip(), runs[-1][1])
        size = num(st.get("font-size", 16), 16)
        x, y = num(el.get("x")) + off[0], num(el.get("y")) + off[1]

        def is_mono(s):
            return bool(re.search(r"mono|menlo|consolas|courier", s.get("font-family", ""), re.I))

        def cw(s):  # rough average character width, as a fraction of the font size
            bold = num(s.get("font-weight", 400), 400) >= 600
            return 0.6 if is_mono(s) else (0.62 if bold else 0.56)

        est = sum(len(t) * num(s.get("font-size", size), size) * cw(s) for t, s in runs) * 1.1 + 10
        anchor = st.get("text-anchor", "start")
        left = {"start": x, "middle": x - est / 2, "end": x - est}.get(anchor, x)
        top = y - size * 0.93
        tb = shapes.add_textbox(Emu(emu(left)), Emu(emu(top)), Emu(emu(est)), Emu(emu(size * 1.25)))
        tb.name = "Label: " + "".join(t for t, _ in runs)[:40]
        tf = tb.text_frame
        tf.word_wrap = False
        tf.auto_size = MSO_AUTO_SIZE.NONE
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = MSO_ANCHOR.TOP
        para = tf.paragraphs[0]
        para.alignment = {"start": PP_ALIGN.LEFT, "middle": PP_ALIGN.CENTER,
                          "end": PP_ALIGN.RIGHT}.get(anchor, PP_ALIGN.LEFT)
        for txt, s in runs:
            r = para.add_run()
            r.text = txt
            f = r.font
            f.size = Pt(num(s.get("font-size", size), size))
            f.bold = num(s.get("font-weight", 400), 400) >= 600 or s.get("font-weight") == "bold"
            f.name = MONO if is_mono(s) else SANS
            c = color(s.get("fill", "#000000"))
            if c:
                f.color.rgb = RGBColor.from_string(c.lstrip("#").upper())


def build(out, slides):
    prs = Presentation()
    blank = prs.slide_layouts[6]
    for i, (label, path) in enumerate(slides):
        conv = Converter(path)
        if i == 0:
            prs.slide_width, prs.slide_height = Emu(emu(conv.width)), Emu(emu(conv.height))
        slide = prs.slides.add_slide(blank)
        grp = conv.draw(slide.shapes)
        grp.name = f"{label} diagram"
    prs.save(out)


if __name__ == "__main__":
    out = sys.argv[1]
    build(out, [a.split("=", 1) for a in sys.argv[2:]])
