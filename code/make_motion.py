"""Motion graphics (animated Persian SVG) of the chapters. Run: uv run python code/make_motion.py

Every file is one self-contained SVG: CSS @keyframes inside a <style>, no JavaScript, so it works in an
<img> on the site and on GitHub. Same visual language as make_concepts.py (colors, fonts, bidi rules).

How the timeline works: all elements share one cycle of T seconds. An element's state at the end of the
cycle is its "final" state; it is also the state shown when the reader prefers reduced motion (the
animation is switched off and this static frame is shown). The whole drawing fades out in the last
0.7 s and back in at the start, so the loop restarts cleanly after a short pause.

Numbers drawn here are the chapters' own numbers (named in each function's docstring); values that are
toy values of a chapter's worked example say so.
"""
import math
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
# same constants as make_concepts.py (copied on purpose: that file is edited by other people)
FONT = "Vazirmatn, Tahoma, sans-serif"
TEAL, TEAL_BG, ORANGE, ORANGE_BG, GREY, INK = "#0f766e", "#e6f4f1", "#e76f51", "#fdeee9", "#6b7280", "#1f2937"
INDIGO, INDIGO_BG, AMBER, AMBER_BG = "#4f46e5", "#eef2ff", "#d97706", "#fff7e6"
LIGHT, LINE = "#f3f4f6", "#d1d5db"
W = 760


def text(x, y, s, size=15, color=INK, weight="normal", anchor="middle", ltr=False):
    """Same rule as make_concepts.text: the base direction is always set; in RTL text-anchor
    start/end are mirrored, so callers pass the side in screen terms and it is flipped here."""
    direction = "ltr" if ltr else "rtl"
    if not ltr and anchor in ("start", "end"):
        anchor = "end" if anchor == "start" else "start"
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}" direction="{direction}">{escape(s)}</text>')


def rect(x, y, w, h, fill="none", stroke="none", rx=8, sw=1.6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" '
            f'stroke-width="{sw}"{d}/>')


def line(x1, y1, x2, y2, color=GREY, sw=1.8, dash=None, arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    m = ' marker-end="url(#ah)"' if arrow else ""
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}{m}/>'


def circle(cx, cy, r, fill="none", stroke="none", sw=1.6, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'


def tf(dx=0, dy=0, sx=None, sy=None):
    """A CSS transform value; the same function list is always used so keyframes interpolate."""
    s = f" scale({sx},{sy})" if sx is not None else ""
    return f"translate({dx:g}px,{dy:g}px){s}"


class Anim:
    def __init__(self, name, height, title, aria, T=10.0):
        self.name, self.H, self.T, self.title, self.aria = name, height, T, title, aria
        self.parts, self.css, self.n = [], [], 0

    # ---- timeline primitives -------------------------------------------------------------
    def _pct(self, t):
        return f"{min(max(t / self.T * 100, 0), 100):.3f}".rstrip("0").rstrip(".")

    def track(self, content, pts, final=None, origin=None):
        """Wrap content in a group animated through pts = [(time_s, {css prop: value}), ...].
        Between two points values are interpolated linearly; use two close points for a jump.
        The last state (or `final`) is the base style, i.e. what reduced-motion readers see."""
        self.n += 1
        cid = f"k{self.n}"
        keys = []
        for _, p in pts:
            for k in p:
                if k not in keys:
                    keys.append(k)
        cur = {k: next(p[k] for _, p in pts if k in p) for k in keys}
        full = []
        for t, p in pts:
            cur = {**cur, **p}
            full.append((t, cur))
        if full[0][0] > 0:
            full.insert(0, (0, full[0][1]))
        if full[-1][0] < self.T:
            full.append((self.T, full[-1][1]))
        decl = lambda d: ";".join(f"{k}:{v}" for k, v in d.items())
        kf = "".join(f"{self._pct(t)}%{{{decl(p)}}}" for t, p in full)
        base = decl(final if final is not None else full[-1][1])
        org = ";transform-box:fill-box;transform-origin:%s" % origin if origin else ""
        self.css.append(f"@keyframes {cid}{{{kf}}}")
        self.css.append(f".{cid}{{{base}{org};animation:{cid} {self.T:g}s linear infinite}}")
        self.red = getattr(self, "red", [])
        self.red.append(f".{cid}{{animation:none}}")
        return f'<g class="{cid}">{content}</g>'

    def show(self, content, t_on, t_off=None, fade=0.4, rise=0, fade_out=None):
        """Fade an element in at t_on (optionally sliding up by `rise` px) and out at t_off."""
        pts = [(t_on, {"opacity": 0, "transform": tf(0, rise)}), (t_on + fade, {"opacity": 1, "transform": tf(0, 0)})]
        if t_off is not None:
            pts += [(t_off, {"opacity": 1}), (t_off + (fade if fade_out is None else fade_out), {"opacity": 0})]
        return self.track(content, pts)

    def add(self, s):
        self.parts.append(s)

    def captions(self, items):
        """Step captions at the bottom; each shows from its time until the next one starts."""
        y = self.H - 68
        self.add(rect(20, y, W - 40, 52, "#f8fafc", LINE, 10, 1.2))
        for i, (t, s) in enumerate(items):
            t_off = items[i + 1][0] - 0.15 if i + 1 < len(items) else None
            g = (circle(W - 48, y + 26, 15, TEAL) + text(W - 48, y + 31.5, str(i + 1), 15, "#ffffff", "bold", ltr=True)
                 + text(W / 2 - 22, y + 31, s, 15.5, INK, "bold"))
            self.add(self.show(g, t, t_off, 0.3, fade_out=0.15))

    # ---- output --------------------------------------------------------------------------
    def save(self):
        body = "".join(self.parts)
        root = self.track(body, [(0, {"opacity": 0}), (0.4, {"opacity": 1}), (self.T - 0.7, {"opacity": 1}),
                                 (self.T, {"opacity": 0})], final={"opacity": 1})
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {self.H}" width="{W}" height="{self.H}" '
                f'font-family="{FONT}" role="img" aria-label="{escape(self.aria)}">'
                f"<style>{''.join(self.css)}@media (prefers-reduced-motion: reduce){{{''.join(self.red)}}}</style>"
                '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                f'<path d="M0,0 L10,5 L0,10 z" fill="{GREY}"/></marker></defs>'
                f'<rect width="{W}" height="{self.H}" fill="#ffffff"/>'
                + text(W / 2, 30, self.title, 18, INK, "bold"))
        # write bytes so Windows does not turn the newline into CRLF (repository text is LF)
        (FIG / self.name).write_bytes((head + root + "</svg>\n").encode("utf-8"))
        print("saved", self.name)


# =========================================================================================
def ch02_ngram_window():
    """Chapter 2: char_wb 3-grams of the word «کتاب»: _کت, کتا, تاب, اب_ (the chapter's own example)."""
    a = Anim("ch02_ngram_window_anim.svg", 400, "پنجره‌ی سه‌حرفی روی «کتاب» در حالت char_wb",
             "پنجره‌ی سه‌حرفی روی کلمه‌ی کتاب با فاصله‌ی دو سر چهار تکه می‌سازد", T=10)
    cw, gap, y = 76, 8, 90
    xs = [552 - i * 84 for i in range(6)]          # left edge of cell i; cell 0 is the rightmost (Persian order)
    letters = ["_", "ک", "ت", "ا", "ب", "_"]
    cells = ""
    for i, ch in enumerate(letters):
        pad = ch == "_"
        cells += rect(xs[i], y, cw, cw, LIGHT if pad else "#ffffff", GREY if pad else TEAL, 10, 1.6, "5 4" if pad else None)
        cells += text(xs[i] + cw / 2, y + 52, ch, 36, GREY if pad else INK, "bold")
    a.add(a.show(text(W / 2, 72, "کلمه با یک فاصله در هر سر (در شکل با _ نشان داده شده)", 14, GREY), 0.4))
    a.add(a.show(cells, 0.5, fade=0.6))
    grams = ["_کت", "کتا", "تاب", "اب_"]
    arrive = [2.0, 3.5, 5.0, 6.5]
    # window: its left edge at position p is xs[p+2]-6, i.e. 378 - 84 p
    win = rect(378, y - 10, 256, cw + 20, "none", ORANGE, 12, 3.2)
    pts = [(arrive[0], {"opacity": 0, "transform": tf(0, 0)}), (arrive[0] + 0.3, {"opacity": 1, "transform": tf(0, 0)})]
    for p in range(1, 4):
        pts += [(arrive[p] - 0.4, {"transform": tf(-84 * (p - 1), 0)}), (arrive[p], {"transform": tf(-84 * p, 0)})]
    pts += [(8.0, {"opacity": 1}), (8.4, {"opacity": 0})]
    a.add(a.track(win, pts))
    a.add(a.show(text(W / 2, 222, "تکه‌های ساخته‌شده", 14, GREY), 2.0))
    for i, g in enumerate(grams):
        cx = 380 + (1.5 - i) * 116
        chip = rect(cx - 50, 236, 100, 54, TEAL_BG, TEAL, 10) + text(cx, 272, g, 24, INK, "bold")
        a.add(a.show(chip, arrive[i] + 0.1, rise=-12))
    a.captions([(0.4, "کلمه را وسط دو فاصله می‌گذاریم؛ در شکل فاصله با _ نشان داده شده است"),
                (2.0, "پنجره‌ی سه‌حرفی از ابتدای کلمه شروع می‌کند و اولین تکه را می‌سازد"),
                (3.5, "هر بار یک حرف جلو می‌رود و تکه‌ی تازه‌ای ساخته می‌شود"),
                (7.0, "چهار تکه ساخته شد؛ هر تکه یک ویژگی (feature) برای مدل است")])
    a.save()


# =========================================================================================
def ch03_edit_distance():
    """Chapter 3: «تهران» to «طهران» (one substitution) and «ایران» to «ایرن» (one deletion); both distance 1."""
    a = Anim("ch03_edit_distance_anim.svg", 440, "فاصله‌ی ویرایش حرف به حرف",
             "دو مثال فاصله‌ی ویرایش: جایگزینی یک حرف در تهران و طهران، و حذف یک حرف در ایران و ایرن؛ فاصله‌ی هر دو 1", T=10)
    cs, step = 54, 62
    lx = lambda j: 500 - j * step            # left edge of column j (column 0 is the rightmost)

    def row(y, letters, tag, skip=None):
        out, ids = "", []
        for j, ch in enumerate(letters):
            if ch is None:
                out += rect(lx(j), y, cs, cs, "none", LINE, 8, 1.4, "4 4")
                continue
            out += rect(lx(j), y, cs, cs, "#ffffff", GREY, 8, 1.6) + text(lx(j) + cs / 2, y + 38, ch, 26, INK, "bold")
        return out

    def hilite(y, j, color, bg, t):
        """Colored overlay of one cell pair (source row y and target row y+68)."""
        r = rect(lx(j) - 3, y - 3, cs + 6, 2 * cs + 14 + 6, bg, color, 10, 2.2)
        return a.track(r, [(t, {"opacity": 0}), (t + 0.25, {"opacity": 1})])

    # label column on the right edge
    for y0, label_t in ((60, 0.5), (230, 4.3)):
        a.add(a.show(text(612, y0 + 36, "رشته‌ی اول", 14, GREY, anchor="start") + text(612, y0 + 36 + 68, "رشته‌ی دوم", 14, GREY, anchor="start"), label_t))
    # example A
    yA = 60
    a.add(a.show(row(yA, ["ت", "ه", "ر", "ا", "ن"][::1], "A") + row(yA + 68, ["ط", "ه", "ر", "ا", "ن"], "A"), 0.6, fade=0.5))
    a.add(hilite(yA, 0, ORANGE, "rgba(231,111,81,0.22)", 1.7))
    for j in range(1, 5):
        a.add(hilite(yA, j, TEAL, "rgba(15,118,110,0.16)", 2.3 + 0.25 * j))
    a.add(a.show(text(150, yA + 72, "جایگزینی", 17, ORANGE, "bold") + text(150, yA + 96, "«ت» به «ط»", 14, GREY), 1.9))
    a.add(a.show(text(150, yA + 36 - 6, "distance = 1", 18, INK, "bold", ltr=True), 3.6))
    # example B: the 4th letter of the source is extra (deleted); target has an empty slot there
    yB = 230
    a.add(a.show(row(yB, ["ا", "ی", "ر", "ا", "ن"], "B") + row(yB + 68, ["ا", "ی", "ر", None, "ن"], "B"), 4.6, fade=0.5))
    for j in (0, 1, 2):
        a.add(hilite(yB, j, TEAL, "rgba(15,118,110,0.16)", 5.2 + 0.25 * j))
    a.add(hilite(yB, 3, ORANGE, "rgba(231,111,81,0.22)", 6.1))
    a.add(hilite(yB, 4, TEAL, "rgba(15,118,110,0.16)", 6.6))
    a.add(a.show(text(150, yB + 72, "حذف", 17, ORANGE, "bold") + text(150, yB + 96, "یک «ا» اضافه است", 14, GREY), 6.2))
    a.add(a.show(text(150, yB + 30, "distance = 1", 18, INK, "bold", ltr=True), 7.2))
    a.captions([(0.4, "دو رشته را کنار هم می‌گذاریم و ستون به ستون از راست به چپ می‌خوانیم"),
                (1.6, "ستون اول فرق دارد: یک جایگزینی، و بقیه‌ی حرف‌ها یکی‌اند"),
                (4.5, "مثال دوم: «ایران» با «ایرن»؛ یک حرف اضافه باید حذف شود"),
                (7.2, "هر ویرایش (جایگزینی، حذف یا درج) یک واحد هزینه دارد؛ فاصله‌ی هر دو مثال 1 است")])
    a.save()


# =========================================================================================
def ch04_robust_z():
    """Chapter 4: x = [10,11,9,10,12,10,11] then 95 arrives. mean 10.4 -> 21.0, std 0.98 -> 29.9,
    median 10 -> 10.5, MAD 0.5; classic z of 95 = 2.47, robust z = 114.0 (all from the chapter text)."""
    a = Anim("ch04_robust_z_anim.svg", 495, "وقتی یک نقطه‌ی پرت می‌آید: z کلاسیک در برابر robust z",
             "هفت عدد نزدیک 10، سپس عدد 95 می‌آید؛ میانگین و std جابه‌جا می‌شوند و z کلاسیک فقط 2.47 می‌شود، ولی robust z برابر 114.0 است", T=11)
    X = lambda v: 60 + v * 6.4
    ya = 250
    ax = line(50, ya, 710, ya, GREY, 1.8)
    for v in range(0, 101, 10):
        ax += line(X(v), ya, X(v), ya + 6, GREY, 1.4) + text(X(v), ya + 22, str(v), 11.5, GREY, ltr=True)
    a.add(ax)
    vals = [10, 11, 9, 10, 12, 10, 11]
    seen, dots = {}, ""
    for v in vals:
        k = seen.get(v, 0)
        seen[v] = k + 1
        dots += circle(X(v), ya - 6 - 9 * k, 4.2, TEAL)
    a.add(a.show(dots, 0.5))
    # classic: mean line + std band (final geometry at mean 21.0, std 29.9; starts as 10.4 / 0.98)
    mean0, mean1, sd0, sd1 = 10.4, 21.0, 0.98, 29.9
    bw = 2 * sd1 * 6.4
    band = rect(X(mean1) - bw / 2, 116, bw, 22, "rgba(15,118,110,0.22)", "none", 4)
    a.add(a.track(band, [(1.2, {"opacity": 0, "transform": tf(X(mean0) - X(mean1), 0, sd0 / sd1, 1)}),
                         (1.7, {"opacity": 1}), (4.4, {"transform": tf(X(mean0) - X(mean1), 0, sd0 / sd1, 1)}),
                         (5.6, {"transform": tf(0, 0, 1, 1)})], origin="50% 50%"))
    mline = line(X(mean1), 100, X(mean1), ya, TEAL, 2.4)
    a.add(a.track(mline, [(1.2, {"opacity": 0, "transform": tf(X(mean0) - X(mean1), 0)}), (1.7, {"opacity": 1}),
                          (4.4, {"transform": tf(X(mean0) - X(mean1), 0)}), (5.6, {"transform": tf(0, 0)})]))
    a.add(a.show(text(X(mean0) + 8, 94, "mean = 10.4", 13, TEAL, "bold", anchor="start", ltr=True) +
                 text(X(mean0) + 8, 150, "std = 0.98", 13, TEAL, "bold", anchor="start", ltr=True), 1.5, 4.9, 0.3))
    a.add(a.show(text(X(mean1) + 8, 94, "mean = 21.0", 13, TEAL, "bold", anchor="start", ltr=True) +
                 text(X(mean1) + 8, 166, "std = 29.9", 13, TEAL, "bold", anchor="start", ltr=True), 5.0))
    # median marker below the axis
    med = f'<path d="M{X(10.5)},{ya + 30} l-7,12 l14,0 z" fill="{ORANGE}"/>'
    a.add(a.show(med, 1.7))
    a.add(a.show(text(X(10) + 2, ya + 62, "median = 10", 13, ORANGE, "bold", anchor="start", ltr=True), 1.7, 4.9, 0.3))
    a.add(a.show(text(X(10.5) + 2, ya + 62, "median = 10.5", 13, ORANGE, "bold", anchor="start", ltr=True) +
                 text(X(10.5) + 2, ya + 78, "MAD = 0.5", 13, ORANGE, "bold", anchor="start", ltr=True), 5.0))
    # the outlier falls in
    out = circle(X(95), 0, 6.5, ORANGE) + text(X(95), -14, "95", 14, ORANGE, "bold", ltr=True)
    a.add(a.track(out, [(3.0, {"opacity": 0, "transform": tf(0, 70)}), (3.2, {"opacity": 1, "transform": tf(0, 70)}),
                        (3.9, {"transform": tf(0, ya - 8)})]))
    # result cards
    card = lambda x, col, bg, head, f, val, note: (rect(x, 336, 330, 72, bg, col, 10) + text(x + 165, 358, head, 15, INK, "bold") +
                                                   text(x + 12, 384, f, 12.5, GREY, anchor="start", ltr=True) +
                                                   text(x + 318, 386, val, 22, col, "bold", anchor="end", ltr=True) +
                                                   text(x + 165, 402, note, 12.5, col, "bold"))
    a.add(a.show(card(40, ORANGE, ORANGE_BG, "z کلاسیک", "(95 - 21.0) / 29.9", "2.47", "کمتر از 3؛ پرت دیده نمی‌شود"), 6.3))
    a.add(a.show(card(390, TEAL, TEAL_BG, "robust z", "(95 - 10.5) / (1.4826 * 0.5)", "114.0", "خیلی بیشتر از 3؛ پرت دیده می‌شود"), 7.3))
    a.captions([(0.4, "هفت عدد نزدیک 10: میانگین و median تقریباً یکی‌اند"),
                (3.0, "یک عدد پرت می‌آید: 95"),
                (4.3, "میانگین و std به سمت 95 کشیده می‌شوند؛ median و MAD تقریباً تکان نمی‌خورند"),
                (6.2, "z کلاسیک نقطه‌ی پرت را گم می‌کند؛ robust z آن را واضح می‌بیند")])
    a.save()


# =========================================================================================
def ch05_rolling_origin():
    """Chapter 5: rolling-origin backtest, horizon 7 days, step 7 days, 120 origins -> 840 forecast points,
    first cutoff 2019-12-01. One cell = one week (a schematic of the chapter's setup)."""
    a = Anim("ch05_rolling_origin_anim.svg", 470, "backtest زمانی با origin متحرک",
             "origin اول با داده‌ی تا cutoff آموزش می‌بیند و 7 روز بعد را پیش‌بینی می‌کند؛ origin هر بار یک هفته جلو می‌رود تا 120 origin و 840 نقطه‌ی پیش‌بینی", T=11.5)
    cw, x0 = 34, 130
    cx = lambda c: x0 + c * 37
    # legend
    for x, col, bg, s in ((150, TEAL, TEAL_BG, "گذشته‌ی در دسترس"), (340, ORANGE, ORANGE_BG, "7 روز پیش‌بینی"), (520, LINE, LIGHT, "آینده‌ی دیده‌نشده")):
        a.add(rect(x, 44, 16, 16, bg, col, 4, 1.4) + text(x + 24, 57, s, 13, GREY, anchor="start"))

    def rowdraw(y, n, label):
        g = text(x0 - 12, y + 23, label, 13, GREY, anchor="end", ltr=True)
        for c in range(16):
            if c < n:
                g += rect(cx(c), y, cw, cw, TEAL_BG, TEAL, 5, 1.3)
            elif c == n:
                g += rect(cx(c), y, cw, cw, ORANGE_BG, ORANGE, 5, 1.6)
            else:
                g += rect(cx(c), y, cw, cw, LIGHT, LINE, 5, 1.2)
        g += line(cx(n) - 1.5, y - 6, cx(n) - 1.5, y + cw + 6, INK, 2, "4 3")
        return g
    rows = [(88, 8, "origin 1", 1.0), (138, 9, "origin 2", 3.0), (188, 10, "origin 3", 4.6), (270, 14, "origin 120", 6.6)]
    for y, n, lab, t in rows:
        a.add(a.show(rowdraw(y, n, lab), t, fade=0.6))
    a.add(a.show(text(W / 2, 244, "· · ·", 24, GREY, ltr=True), 5.8))
    a.add(a.show(text(cx(8) - 1.5, 80, "cutoff 2019-12-01", 12, INK, "bold", ltr=True), 1.3))
    # time axis
    a.add(line(x0, 330, x0 + 16 * 37, 330, GREY, 1.8, arrow=True) + text(x0 + 16 * 37 + 4, 351, "زمان", 13, GREY, anchor="end"))
    # running count of forecast points
    labels = [("7", 1.8, 3.6), ("14", 3.6, 5.2), ("21", 5.2, 7.4)]
    for s, t0, t1 in labels:
        a.add(a.show(text(W / 2, 372, s, 24, ORANGE, "bold", ltr=True), t0, t1, 0.25))
    a.add(a.show(text(W / 2, 372, "120 * 7 = 840", 24, ORANGE, "bold", ltr=True), 7.6))
    a.add(text(W - 50, 372, "نقطه‌ی پیش‌بینی", 13, GREY, anchor="end"))
    a.captions([(0.4, "گام اول: origin را انتخاب می‌کنیم؛ مدل فقط داده‌ی تا cutoff را می‌بیند"),
                (1.8, "7 روز بعد (نارنجی) پیش‌بینی و با واقعیت سنجیده می‌شود"),
                (3.0, "origin یک هفته جلو می‌رود و همین کار با داده‌ی بیشتر تکرار می‌شود"),
                (5.8, "این کار تا origin شماره‌ی 120 ادامه دارد"),
                (7.6, "در مجموع 120 origin با 7 روز هرکدام، یعنی 840 نقطه‌ی پیش‌بینی")])
    a.save()


# =========================================================================================
def ch06_gaps_next_date():
    """Chapter 6 (MAD prerequisite example): gaps [7,7,7,8,6,7,20]; median 7, MAD 0, tolerance = floor 2
    days (on time = 5 to 9 days); next date = last purchase + median gap."""
    a = Anim("ch06_gaps_next_date_anim.svg", 470, "از فاصله‌ی خریدها تا تاریخ بعدی",
             "خریدها در روزهای 0 و 7 و 14 و 21 و 29 و 35 و 42 و 62؛ فاصله‌ها مرتب می‌شوند و median برابر 7 است، تلورانس 2 روز است و تاریخ بعدی روز 69 پیش‌بینی می‌شود", T=12)
    X = lambda d: 60 + d * 8.6
    ya = 150
    days = [0, 7, 14, 21, 29, 35, 42, 62]
    ax = line(50, ya, 730, ya, GREY, 1.8)
    for d in range(0, 71, 10):
        ax += line(X(d), ya, X(d), ya + 6, GREY, 1.4) + text(X(d), ya + 22, str(d), 11.5, GREY, ltr=True)
    ax += text(722, ya + 40, "روز", 12, GREY, anchor="end")
    a.add(ax)
    gaps = [days[i + 1] - days[i] for i in range(7)]
    for i, d in enumerate(days):
        t = 0.6 + 0.45 * i
        a.add(a.show(circle(X(d), ya, 7, TEAL, "#ffffff", 2), t, fade=0.3))
        if i:
            mx = (X(days[i - 1]) + X(d)) / 2
            gl = lambda col: line(X(days[i - 1]) + 9, ya - 20, X(d) - 9, ya - 20, col, 2) + text(mx, ya - 28, str(gaps[i - 1]), 14, col, "bold", ltr=True)
            recol = ORANGE if gaps[i - 1] == 20 else TEAL
            a.add(a.show(a.track(gl(GREY), [(6.4, {"opacity": 1}), (6.6, {"opacity": 0})]) +
                         a.track(gl(recol), [(6.4, {"opacity": 0}), (6.6, {"opacity": 1})]), t + 0.15, fade=0.3))
    a.add(a.show(text(60, ya - 62, "فاصله‌ی بین خریدها (روز)", 13, GREY, anchor="start"), 0.6))
    # sorted gaps -> median
    srt = sorted(gaps)
    y2 = 250
    a.add(a.show(text(W / 2, y2 - 14, "فاصله‌ها مرتب‌شده", 14, GREY), 4.2))
    for i, g in enumerate(srt):
        cx = 380 - 3 * 66 + i * 66
        base = rect(cx - 27, y2, 54, 38, "#ffffff", GREY, 8, 1.6)
        color = ORANGE if g == 20 else TEAL
        base_t = a.track(rect(cx - 27, y2, 54, 38, TEAL_BG if g != 20 else ORANGE_BG, color, 8, 1.8), [(6.4, {"opacity": 0}), (6.6, {"opacity": 1})])
        med = a.track(rect(cx - 31, y2 - 4, 62, 46, "none", INDIGO, 10, 3), [(4.9, {"opacity": 0}), (5.2, {"opacity": 1})]) if i == 3 else ""
        a.add(a.show(base + base_t + med + text(cx, y2 + 27, str(g), 18, INK, "bold", ltr=True), 4.4 + 0.1 * i, fade=0.3))
    a.add(a.show(text(W / 2, y2 + 72, "median برابر 7 است؛ همین، دوره‌ی مشتری است", 14.5, INDIGO, "bold"), 5.1))
    a.add(a.show(text(W / 2, y2 + 100, "تلورانس 2 روز: فاصله‌ی 5 تا 9 روز سر وقت است و 6 از 7 فاصله سر وقت است", 14.5, TEAL, "bold"), 6.7))
    # next date
    nx = X(69)
    band = rect(X(67), ya - 14, X(71) - X(67), 28, "rgba(231,111,81,0.20)", ORANGE, 6, 1.4, "4 3")
    ghost = circle(nx, ya, 7, "#ffffff", ORANGE, 2.4, "3 2")
    nxt = (line(X(62) + 10, ya + 34, nx - 8, ya + 34, ORANGE, 2, arrow=True) +
           text((X(62) + nx) / 2, ya + 54, "median", 12, ORANGE, "bold", ltr=True) +
           text(nx, ya - 30, "next = 62 + 7 = 69", 13, ORANGE, "bold", ltr=True))
    a.add(a.show(band + ghost + nxt, 9.0))
    a.captions([(0.4, "خریدهای یک مشتری روی محور روز؛ بالای هر فاصله تعداد روزش نوشته شده"),
                (4.2, "فاصله‌ها را مرتب می‌کنیم؛ median همان دوره‌ی مشتری است"),
                (6.5, "MAD صفر است، پس تلورانس کف 2 روز می‌ماند؛ فاصله‌ی 20 روزه سر وقت نیست"),
                (8.9, "تاریخ بعدی: آخرین خرید به‌علاوه‌ی دوره، با بازه‌ی تلورانس دور آن")])
    a.save()


# =========================================================================================
def ch07_quantile_p80():
    """Chapter 7: weekly kWh [52,48,55,50,4,51,49,53,47,54] (5th = holiday week). P80 = 53.2,
    mean + 2*std = 76.47 (chapter's printed output)."""
    a = Anim("ch07_quantile_p80_anim.svg", 470, "سقف P80 در برابر میانگین به‌علاوه‌ی دو انحراف معیار",
             "ده هفته مصرف با یک هفته‌ی تعطیل مرتب می‌شوند؛ خط P80 در 53.2 دو هفته را بالای خود می‌گذارد و میانگین به‌علاوه‌ی دو انحراف معیار 76.47 است که هیچ هفته‌ای به آن نمی‌رسد", T=11)
    weeks = [52, 48, 55, 50, 4, 51, 49, 53, 47, 54]
    order = sorted(range(10), key=lambda i: weeks[i])
    slot_sorted = {i: s for s, i in enumerate(order)}
    base, sc, bw, pitch, x0 = 330, 2.5, 40, 62, 90
    sx = lambda s: x0 + s * pitch
    a.add(line(70, base, 710, base, GREY, 1.8))
    for i, v in enumerate(weeks):
        h = v * sc
        hol = i == 4
        col, bg = (AMBER, AMBER_BG) if hol else (TEAL, TEAL_BG)
        # the bar: grows when it appears, then slides to its sorted slot; bars above P80 turn orange
        bar = rect(sx(i), base - h, bw, h, bg, col, 4, 1.6)
        over = rect(sx(i), base - h, bw, h, ORANGE_BG, ORANGE, 4, 1.8)
        lab = text(sx(i) + bw / 2, base + 18, str(v), 13, INK, "bold", ltr=True)
        if hol:
            lab = text(sx(i) + bw / 2, base - h - 8, "هفته‌ی تعطیل", 12, AMBER, "bold") + lab
        content = bar + (a.track(over, [(5.8, {"opacity": 0}), (6.1, {"opacity": 1})]) if v > 53.2 else "") + lab
        dx = (slot_sorted[i] - i) * pitch
        a.add(a.track(content, [(0.5 + 0.15 * i, {"opacity": 0, "transform": tf(0, 14)}), (0.9 + 0.15 * i, {"opacity": 1, "transform": tf(0, 0)}),
                                (3.0, {"transform": tf(0, 0)}), (4.1, {"transform": tf(dx, 0)})]))
    p80 = base - 53.2 * sc
    pl = line(70, p80, 710, p80, ORANGE, 2.4, "7 4") + text(72, p80 - 7, "P80 = 53.2", 14, ORANGE, "bold", anchor="start", ltr=True)
    a.add(a.track(pl, [(5.0, {"opacity": 0, "transform": tf(0, 70)}), (5.6, {"opacity": 1, "transform": tf(0, 0)})]))
    a.add(a.show(text(W / 2 + 90, 80, "8 از 10 هفته زیر خط، 2 هفته بالای خط (نرخ عبور 20٪)", 14, ORANGE, "bold"), 6.2))
    ml = base - 76.47 * sc
    a.add(a.show(line(70, ml, 710, ml, INDIGO, 2.4, "7 4") + text(72, ml - 7, "mean + 2 * std = 76.47", 14, INDIGO, "bold", anchor="start", ltr=True), 7.3))
    a.add(a.show(text(W / 2 + 90, 106, "هیچ هفته‌ای به این سقف نمی‌رسد؛ هفته‌ی تعطیل آن را گشاد کرده است", 14, INDIGO, "bold"), 8.0))
    a.captions([(0.3, "مصرف هفتگی ده هفته؛ هفته‌ی پنجم تعطیل بود و فقط 4 مصرف شد"),
                (3.0, "مقدارها را مرتب می‌کنیم"),
                (5.0, "P80 جایی است که 80٪ مقدارها زیر آن‌اند و برابر 53.2 است"),
                (7.3, "میانگین به‌علاوه‌ی دو انحراف معیار 76.47 می‌شود؛ خیلی گشاد است")])
    a.save()


# =========================================================================================
def ch08_calibration_bins():
    """Chapter 8: the ten hand-made reviews, three bins; (0.175, 0.250), (0.500, 0.333), (0.867, 0.667); ECE 0.140."""
    a = Anim("ch08_calibration_bins_anim.svg", 520, "ساختن نمودار reliability از ده نظر",
             "ده نظر در سه سطل کم و متوسط و زیاد می‌افتند؛ میانگین پیش‌بینی هر سطل با سهم واقعی ناراضی‌ها مقایسه می‌شود، دو سطل بالا زیر خط قطری‌اند و ECE برابر 0.14 است", T=11)
    bins = [("سطل کم", [0.1, 0.1, 0.2, 0.3], [0, 0, 0, 1]), ("سطل متوسط", [0.4, 0.5, 0.6], [0, 1, 0]), ("سطل زیاد", [0.8, 0.9, 0.9], [1, 1, 0])]
    # plot frame
    px0, py0, ps = 450, 330, 250
    PX = lambda p: px0 + p * ps
    PY = lambda q: py0 - q * ps
    plot = rect(px0, py0 - ps, ps, ps, "#ffffff", LINE, 4, 1.4) + line(px0, py0, px0 + ps, py0 - ps, GREY, 1.6, "6 4")
    for v in (0, 0.5, 1):
        plot += text(PX(v), py0 + 16, f"{v:g}", 11.5, GREY, ltr=True) + text(px0 - 8, PY(v) + 4, f"{v:g}", 11.5, GREY, anchor="end", ltr=True)
    plot += text(px0 + ps / 2, py0 + 36, "احتمال پیش‌بینی‌شده", 13, GREY) + text(px0 + ps / 2, py0 - ps - 10, "سهم واقعی ناراضی‌ها", 13, GREY)
    a.add(a.show(plot, 0.4))
    row_y = [72, 167, 262]
    for r, (name, ps_, ys) in enumerate(bins):
        y = row_y[r]
        t0 = 0.7 + 0.7 * r
        g = text(40, y + 4, name, 14, INK, "bold", anchor="start")
        for k, (p, yy) in enumerate(zip(ps_, ys)):
            cx = 70 + k * 56
            col = ORANGE if yy else TEAL
            g += circle(cx, y + 34, 19, col) + text(cx, y + 39, f"{p:g}", 13, "#ffffff", "bold", ltr=True)
        a.add(a.show(g, t0, fade=0.5))
        mp, act = sum(ps_) / len(ps_), sum(ys) / len(ys)
        t1 = 3.0 + 1.3 * r
        vals = (text(40, y + 72, f"predicted = {mp:.3f}", 13, INK, "bold", anchor="start", ltr=True) +
                text(215, y + 72, f"actual = {sum(ys)}/{len(ys)} = {act:.3f}", 13, INK, "bold", anchor="start", ltr=True))
        a.add(a.show(vals, t1))
        pt = (line(PX(mp), PY(mp), PX(mp), PY(act), ORANGE, 2.4) + circle(PX(mp), PY(act), 8, ORANGE, "#ffffff", 2))
        a.add(a.show(pt, t1 + 0.4, fade=0.4))
    a.add(rect(40, 368, 12, 12, TEAL, "none", 6) + text(60, 379, "y = 0 (راضی)", 12, GREY, anchor="start") +
          rect(180, 368, 12, 12, ORANGE, "none", 6) + text(200, 379, "y = 1 (ناراضی)", 12, GREY, anchor="start"))
    a.add(a.show(text(W / 2, 412, "ECE = 0.4*0.075 + 0.3*0.167 + 0.3*0.200 = 0.140", 15, ORANGE, "bold", ltr=True), 7.4))
    a.captions([(0.4, "ده نظر را بر اساس احتمال پیش‌بینی‌شده در سه سطل می‌گذاریم"),
                (3.0, "در هر سطل، میانگین پیش‌بینی را با سهم واقعی ناراضی‌ها مقایسه می‌کنیم"),
                (7.2, "دو سطل بالایی زیر خط قطری‌اند: مدل بیش‌ازحد مطمئن است")])
    a.save()


# =========================================================================================
def ch09_shadow_deploy():
    """Chapter 9: shadow deployment, then the promotion decision. The real outcome of the chapter: the 95%
    interval of the recall difference is [-0.129, -0.034], entirely negative, so the challenger is NOT promoted."""
    a = Anim("ch09_shadow_deploy_anim.svg", 600, "استقرار سایه‌ای و تصمیم promotion",
             "درخواست کاربر به champion می‌رسد و کپی آن به challenger؛ کاربر فقط جواب champion را می‌بیند، جواب challenger لاگ می‌شود، و بعد از رسیدن برچسب‌ها قانون می‌گوید challenger promote نمی‌شود", T=12)

    def box(x, y, w, h, title, sub, fill, stroke):
        return rect(x, y, w, h, fill, stroke, 10, 1.8) + text(x + w / 2, y + (22 if sub else h / 2 + 5), title, 15, INK, "bold") + \
            (text(x + w / 2, y + 42, sub, 12.5, GREY) if sub else "")
    a.add(a.show(box(290, 52, 180, 40, "درخواست واقعی کاربر", "", AMBER_BG, AMBER), 0.3))
    a.add(a.show(box(80, 150, 220, 58, "مدل فعلی (Champion)", "جواب کاربر را می‌دهد", TEAL_BG, TEAL) +
                 box(460, 150, 220, 58, "مدل جدید (Challenger)", "فقط روی کپی ترافیک اجرا می‌شود", INDIGO_BG, INDIGO), 0.6))
    a.add(a.show(box(80, 256, 220, 44, "پاسخ به کاربر", "", TEAL_BG, TEAL) + box(460, 256, 220, 44, "لاگ (فقط append)", "", INDIGO_BG, INDIGO) +
                 line(190, 208, 190, 254, GREY, 1.8, arrow=True) + line(570, 208, 570, 254, INDIGO, 1.8, "5 4", arrow=True) +
                 line(350, 92, 235, 148, GREY, 1.8, arrow=True) + line(410, 92, 520, 148, INDIGO, 1.8, "5 4", arrow=True), 0.9))
    # packets: the real request (teal) and its copy (indigo)
    pk = lambda col: circle(0, 0, 8, col, "#ffffff", 2)
    a.add(a.track(pk(TEAL), [(1.4, {"opacity": 0, "transform": tf(380, 72)}), (1.6, {"opacity": 1, "transform": tf(380, 72)}),
                             (2.4, {"transform": tf(230, 156)}), (3.2, {"transform": tf(190, 278)}), (3.7, {"opacity": 1}), (4.0, {"opacity": 0})]))
    a.add(a.track(pk(INDIGO), [(1.4, {"opacity": 0, "transform": tf(380, 72)}), (1.6, {"opacity": 1, "transform": tf(380, 72)}),
                               (2.4, {"transform": tf(525, 156)}), (3.2, {"transform": tf(570, 278)}), (3.7, {"opacity": 1}), (4.0, {"opacity": 0})]))
    a.add(a.show(text(190, 318, "کاربر فقط این نتیجه را می‌بیند", 13, TEAL, "bold"), 3.4))
    a.add(a.show(text(570, 318, "اگر challenger خطا بدهد، پاسخ کاربر خراب نمی‌شود", 13, INDIGO, "bold"), 3.6))
    # later: labels arrive, compare, decide
    a.add(a.show(box(150, 376, 460, 46, "برچسب واقعی رسید و موردهای اختلاف مقایسه می‌شود", "", AMBER_BG, AMBER) +
                 line(570, 332, 490, 374, GREY, 1.8, arrow=True) + line(190, 332, 270, 374, GREY, 1.8, "5 4", arrow=True), 5.0))
    dec = (rect(110, 452, 540, 70, ORANGE_BG, ORANGE, 12, 2.2) + line(380, 422, 380, 450, GREY, 1.8, arrow=True) +
           text(380, 476, "بازه‌ی 95٪ تفاوت recall (challenger منهای champion)", 14, INK, "bold") +
           text(380, 504, "[-0.129, -0.034]   lower bound -0.129 < -0.01", 16, ORANGE, "bold", ltr=True))
    a.add(a.show(dec, 7.0))
    a.captions([(0.3, "هر درخواست واقعی به champion می‌رسد و یک کپی از آن برای challenger می‌رود"),
                (3.0, "کاربر فقط جواب champion را می‌بیند؛ جواب challenger فقط ثبت می‌شود"),
                (5.0, "بعداً که برچسب واقعی رسید، موردهایی که دو مدل اختلاف داشتند مقایسه می‌شود"),
                (7.3, "کل بازه منفی است؛ طبق قانون قبلی promote نمی‌شود و champion می‌ماند")])
    a.save()


# =========================================================================================
def psi(ref, new):
    return sum((c - r) * math.log(c / r) for r, c in zip(ref, new))


def ch09_psi_drift():
    """Chapter 9: PSI = sum (c - r) * ln(c / r); 10 quantile bins with r = 0.1 each. The new-data shares are
    TOY values chosen to walk through the three zones (below 0.1, 0.1 to 0.25, above 0.25)."""
    ref = [0.1] * 10
    stA = ref
    stB = [0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.11, 0.13, 0.15, 0.16]
    stC = [0.04, 0.05, 0.06, 0.07, 0.08, 0.09, 0.10, 0.12, 0.16, 0.23]
    assert abs(sum(stB) - 1) < 1e-9 and abs(sum(stC) - 1) < 1e-9
    pA, pB, pC = psi(ref, stA), psi(ref, stB), psi(ref, stC)
    print("PSI toy values", round(pA, 3), round(pB, 3), round(pC, 3))
    assert pA < 0.1 <= pB < 0.25 <= pC
    a = Anim("ch09_psi_drift_anim.svg", 480, "PSI وقتی توزیع امتیازها جابه‌جا می‌شود",
             f"ده بازه‌ی هم‌سهم در مرجع؛ با رسیدن داده‌ی تازه سهم بازه‌های بالا زیاد می‌شود و PSI از {pA:.3f} به {pB:.3f} و بعد {pC:.3f} می‌رسد", T=11)
    base, k, bw, pitch, x0 = 330, 800, 44, 58, 100
    a.add(text(20, 54, "سهم‌ها نمونه‌ی ساختگی برای نمایش‌اند", 12, GREY, anchor="start"))
    a.add(line(80, base, 700, base, GREY, 1.8))
    a.add(text(80, base + 20, "امتیاز پایین", 12.5, GREY, anchor="start") + text(700, base + 20, "امتیاز بالا", 12.5, GREY, anchor="end"))
    ry = base - 0.1 * k
    a.add(a.show(line(80, ry, 700, ry, GREY, 1.6, "6 4") + text(702, ry + 4, "r = 0.10", 12, GREY, anchor="start", ltr=True), 0.4))
    hmax = max(stC) * k
    for i in range(10):
        bar = rect(x0 + i * pitch, base - hmax, bw, hmax, TEAL_BG, TEAL, 4, 1.6)
        over = rect(x0 + i * pitch, base - hmax, bw, hmax, ORANGE_BG, ORANGE, 4, 1.8)
        s = lambda v: v / max(stC)
        pts = [(0.6, {"transform": tf(0, 0, 1, 0.001)}), (1.4, {"transform": tf(0, 0, 1, s(stA[i]))}),
               (3.4, {"transform": tf(0, 0, 1, s(stA[i]))}), (4.2, {"transform": tf(0, 0, 1, s(stB[i]))}),
               (6.0, {"transform": tf(0, 0, 1, s(stB[i]))}), (7.0, {"transform": tf(0, 0, 1, s(stC[i]))})]
        content = bar + (a.track(over, [(6.0, {"opacity": 0}), (7.0, {"opacity": 1})]) if stC[i] > 0.1 else "")
        a.add(a.track(content, pts, origin="50% 100%"))
    # PSI readouts and status chips
    def readout(val, status, col, bg):
        return (rect(230, 62, 300, 48, bg, col, 12, 2) + text(335, 94, f"PSI = {val:.3f}", 22, col, "bold", ltr=True) +
                text(465, 93, status, 16, col, "bold"))
    a.add(a.show(readout(pA, "پایدار", TEAL, TEAL_BG), 1.5, 4.4, 0.25))
    a.add(a.show(readout(pB, "زیر نظر", AMBER, AMBER_BG), 4.4, 7.2, 0.25))
    a.add(a.show(readout(pC, "بررسی شود", ORANGE, ORANGE_BG), 7.2))
    a.add(a.show(text(W / 2, 378, "قاعده‌ی سرانگشتی: کمتر از 0.1 پایدار، 0.1 تا 0.25 زیر نظر، بیشتر از 0.25 بررسی", 13.5, GREY), 0.8))
    a.captions([(0.4, "مرجع: امتیازهای val را به 10 بازه می‌شکنیم؛ هر بازه 10٪ داده دارد"),
                (3.2, "داده‌ی تازه که می‌رسد، سهم بازه‌ها کم‌کم جابه‌جا می‌شود"),
                (6.0, "با یک کمپین اسپم سهم امتیازهای بالا زیاد می‌شود و PSI از آستانه می‌گذرد")])
    a.save()


# =========================================================================================
def ch10_router():
    """Chapter 10: the review router, tau = 0.61 (the project's real value). The three reviews and their
    confidences are toy samples to show the three destinations."""
    a = Anim("ch10_router_anim.svg", 535, "مسیر چند نظر در مسیریاب",
             "سه نظر نمونه از نرمال‌سازی و مدل و calibration می‌گذرند؛ اگر اطمینان دست‌کم tau باشد خودکار مسیرشان تعیین می‌شود وگرنه به human_review می‌روند", T=12)
    def box(x, y, w, h, title, sub="", fill=TEAL_BG, stroke=TEAL):
        g = rect(x, y, w, h, fill, stroke, 10, 1.8)
        return g + (text(x + w / 2, y + h / 2 - 3, title, 14.5, INK, "bold") + text(x + w / 2, y + h / 2 + 15, sub, 12, GREY) if sub else text(x + w / 2, y + h / 2 + 5, title, 14.5, INK, "bold"))
    stages = [(64, "نرمال‌سازی و n-gram هش‌شده"), (122, "logistic regression چندکلاسه"), (180, "calibration با temperature")]
    g = ""
    for i, (y, s) in enumerate(stages):
        g += box(230, y, 300, 40, s)
        g += line(380, y + 40, 380, y + 56 if i < 2 else y + 56, GREY, 1.8, arrow=True)
    g += box(220, 238, 320, 54, "آیا بیشترین احتمال دست‌کم tau است؟", "tau = 0.61", AMBER_BG, AMBER)
    dests = [(130, "human_review", "بررسی انسانی", ORANGE_BG, ORANGE), (380, "صف پشتیبانی", "نظر منفی", TEAL_BG, TEAL), (630, "بسته‌شدن خودکار", "نظر مثبت یا خنثی", TEAL_BG, TEAL)]
    for cx, t, s, bg, st in dests:
        g += rect(cx - 100, 346, 200, 100, bg, st, 10, 1.8) + text(cx, 370, t, 14.5, INK, "bold") + text(cx, 388, s, 12, GREY)
        g += line(380 + (cx - 380) * 0.18, 292, cx, 344, GREY if cx == 380 else st, 1.8, arrow=True)
    labels = text(180, 316, "نه، اطمینان کم", 12.5, ORANGE, "bold") + text(590, 312, "بله", 12.5, TEAL, "bold") + text(392, 322, "بله", 12.5, TEAL, "bold")
    a.add(a.show(g + labels, 0.3, fade=0.8))
    # three sample reviews travel through
    samples = [("«ممنون، عالی بود»", "positive 0.92", 2, 1.2), ("«بسته خراب رسید»", "negative 0.88", 1, 3.4), ("«بد نیست ولی...»", "neutral 0.47", 0, 5.6)]
    for txt, meta, d, t0 in samples:
        dx = dests[d][0] - 380
        chip = (rect(-78, -20, 156, 40, "#ffffff", INK, 10, 1.6) + text(0, -3, txt, 12.5, INK, "bold") + text(0, 13, meta, 11.5, GREY, ltr=True))
        yend = 418
        # the chip travels beside the stages (x = 640) so it never hides their text
        pts = [(t0, {"opacity": 0, "transform": tf(640, 40)}), (t0 + 0.25, {"opacity": 1, "transform": tf(640, 40)}),
               (t0 + 0.8, {"transform": tf(640, 84)}), (t0 + 1.3, {"transform": tf(640, 142)}), (t0 + 1.8, {"transform": tf(640, 200)}),
               (t0 + 2.3, {"transform": tf(640, 264)}), (t0 + 3.0, {"transform": tf(640, 264)}), (t0 + 3.8, {"transform": tf(380 + dx, yend)})]
        a.add(a.track(chip, pts))
    a.captions([(0.3, "هر نظر خام از چند مرحله می‌گذرد: n-gram، مدل و calibration"),
                (1.2, "نظر مثبت با اطمینان زیاد از tau رد می‌شود و خودکار بسته می‌شود"),
                (3.4, "نظر منفی با اطمینان زیاد به صف پشتیبانی می‌رود"),
                (5.6, "نظر مبهم اطمینان کمتر از tau دارد و به human_review می‌رود")])
    a.save()


# =========================================================================================
def ch10_tau_sweep():
    """Chapter 10: the ten-review example of choosing tau (confidence 0.95 ... 0.45, correct 1 1 1 1 1 0 1 0 0 1).
    tau 0.70: 5 accepted, 5/5; 0.65: 6, 5/6 = 0.833; 0.60: 7, 6/7 = 0.857; 0.55: 8, 6/8 = 0.750. Target 0.85."""
    a = Anim("ch10_tau_sweep_anim.svg", 480, "انتخاب tau روی ده نظر نمونه",
             "tau از 0.70 به 0.65 و 0.60 و 0.55 پایین می‌آید؛ در 0.60 دقت پذیرفته‌شده‌ها 0.857 و بالای هدف 0.85 است و این کمترین tau قابل قبول است", T=12)
    conf = [0.95, 0.90, 0.85, 0.80, 0.70, 0.65, 0.60, 0.55, 0.50, 0.45]
    ok = [1, 1, 1, 1, 1, 0, 1, 0, 0, 1]
    X = lambda c: 60 + (c - 0.4) / 0.6 * 640
    yd = 150
    a.add(line(50, yd + 44, 720, yd + 44, GREY, 1.6) + text(W - 40, yd + 92, "اطمینان مدل", 13, GREY, anchor="end"))
    seq = [(1.6, 0.70), (3.4, 0.65), (5.2, 0.60), (7.0, 0.55), (8.8, 0.60)]
    for c, o in zip(conf, ok):
        col = TEAL if o else ORANGE
        mark = (f'<path d="M-5,0 l4,5 l7,-9" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>' if o else
                '<path d="M-5,-5 l10,10 M5,-5 l-10,10" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>')
        d = f'<g transform="translate({X(c)},{yd})">' + circle(0, 0, 14, col) + mark + "</g>" + text(X(c), yd + 66 - 0, f"{c:.2f}", 11.5, GREY, ltr=True)
        pts = [(0.5, {"opacity": 0})]
        pts.append((1.0, {"opacity": 1}))
        for t, tau in seq:
            pts.append((t + 0.1, {"opacity": 1 if c >= tau - 1e-9 else 0.28}))
        a.add(a.track(d, pts))
    # moving tau line
    tl = line(0, 98, 0, yd + 34, INK, 2.4, "6 4")
    x70 = X(0.70)
    tp = [(1.2, {"opacity": 0, "transform": tf(X(0.70) - X(0.70) + 0, 0)}), (1.6, {"opacity": 1, "transform": tf(0, 0)})]
    # base position is x70 (line drawn at x=0 inside a translated group)
    pts = [(1.2, {"opacity": 0, "transform": tf(x70, 0)}), (1.6, {"opacity": 1, "transform": tf(x70, 0)})]
    prev = 0.70
    for t, tau in seq[1:]:
        pts += [(t - 0.5, {"transform": tf(X(prev), 0)}), (t, {"transform": tf(X(tau), 0)})]
        prev = tau
    a.add(a.track(tl, pts))
    for i, (t, tau) in enumerate(seq):
        t_off = seq[i + 1][0] - 0.5 if i + 1 < len(seq) else None
        lab = text(0, 90, f"tau = {tau:.2f}", 15, INK, "bold", ltr=True)
        pts = [(t - 0.15 if i else 1.4, {"opacity": 0, "transform": tf(X(tau), 0)}), (t if i else 1.6, {"opacity": 1})]
        if t_off:
            pts += [(t_off - 0.15, {"opacity": 1}), (t_off, {"opacity": 0})]
        a.add(a.track(lab, pts))
    # readout boxes per state
    info = {0.70: (5, "0.50", "5/5 = 1.000", True), 0.65: (6, "0.60", "5/6 = 0.833", False),
            0.60: (7, "0.70", "6/7 = 0.857", True), 0.55: (8, "0.80", "6/8 = 0.750", False)}

    def readout(tau, final=False):
        n, cov, acc, good = info[tau]
        col, bg = (TEAL, TEAL_BG) if good else (ORANGE, ORANGE_BG)
        g = (rect(70, 262, 180, 62, LIGHT, LINE, 10) + text(160, 284, "پذیرفته‌شده‌ها", 13, GREY) + text(160, 312, str(n), 22, INK, "bold", ltr=True) +
             rect(290, 262, 180, 62, LIGHT, LINE, 10) + text(380, 284, "coverage", 13, GREY, ltr=True) + text(380, 312, cov, 22, INK, "bold", ltr=True) +
             rect(510, 262, 190, 62, bg, col, 10, 2.2) + text(605, 284, "دقت پذیرفته‌شده‌ها", 13, GREY) + text(605, 312, acc, 22, col, "bold", ltr=True))
        note = ("پایین‌تر از هدف 0.85" if not good else "بالاتر از هدف 0.85")
        g += text(605, 346, note, 13.5, col, "bold")
        if final:
            g += text(W / 2 - 100, 346, "کمترین tau قابل قبول", 14.5, TEAL, "bold")
        return g
    for i, (t, tau) in enumerate(seq):
        t_off = seq[i + 1][0] - 0.1 if i + 1 < len(seq) else None
        a.add(a.show(readout(tau, final=(i == 4)), t + 0.2, t_off, 0.2))
    a.add(a.show(text(W / 2, 376, "هدف: دقت جواب‌های پذیرفته‌شده دست‌کم 0.85", 13.5, GREY), 1.0))
    a.captions([(0.3, "ده نظر با اطمینان مدل؛ دایره‌ی سبزآبی جواب درست و دایره‌ی نارنجی جواب غلط است"),
                (1.6, "tau را پایین می‌آوریم؛ نظرهای سمت راست خط خودکار پذیرفته می‌شوند"),
                (4.0, "در 0.65 دقت 0.833 شد و در 0.60 دوباره از 0.85 بالاتر رفت"),
                (8.7, "کمترین tau که دقت را به 0.85 می‌رساند 0.60 است، با پوشش 0.70")])
    a.save()


# =========================================================================================
def ch05_enbpi():
    """Chapter 5, EnbPI as in ch05_mapie_enbpi.py: BlockBootstrap(n_resamplings=20, n_blocks=10, overlapping=False).
    The series (20 days in 10 blocks) and the residuals are a toy; a model is out-of-bag (OOB) for a day when
    its bootstrap sample did not draw the day's block. Each of the 20 days gets ONE residual: the actual value minus
    the mean (agg_function="mean") of the predictions of its OOB models. The interval is forecast +- the 80%
    quantile of these 20 absolute residuals (confidence_level = 0.8)."""
    import random
    rnd = random.Random(11)
    NM, NB = 20, 10
    counts = []                                     # counts[m][b] = how often model m drew block b
    for _ in range(NM):
        c = [0] * NB
        for _ in range(NB):
            c[rnd.randrange(NB)] += 1
        counts.append(c)
    tb = max(range(NB), key=lambda b: (sum(1 for m in range(NM) if counts[m][b] == 0) in (7, 8), -abs(b - 5)))
    oob = [m for m in range(NM) if counts[m][tb] == 0]
    res = [max(-185.0, min(185.0, rnd.gauss(0, 1) * 85)) for _ in range(20)]  # toy residual of each of the 20 days
    srt = sorted(abs(r) for r in res)
    q = srt[min(len(srt) - 1, math.ceil(0.8 * len(srt)) - 1)]
    a = Anim("ch05_enbpi_anim.svg", 580, "EnbPI: بازه از خطای مدل‌هایی که آن روز را ندیده‌اند",
             "از سری ساختگی 20 نمونه‌ی بلوکی با جایگذاری می‌گیریم، روی هر نمونه یک مدل آموزش می‌دهیم، برای هر روز فقط خطای مدل‌هایی را نگه می‌داریم که بلوک آن روز را ندیده‌اند و بازه را از آن خطاها می‌سازیم",
             T=12)
    x0, ys, rh = 180, 152, 11
    cx = lambda b: x0 + b * 40
    ry = lambda m: ys + m * rh
    a.add(a.show(text(W / 2, 54, "نمونه‌ی ساختگی؛ 20 روز در 10 بلوک", 13.5, GREY), 0.3))
    # the series: 10 blocks of 2 days, toy values
    vals = [52, 47, 58, 61, 55, 49, 44, 50, 63, 68, 60, 56, 51, 46, 53, 59, 66, 62, 57, 54]
    px = lambda d: x0 + d * 20 + 10 - (1 if d % 2 == 0 else -1)
    py = lambda v: 136 - (v - 40) * 2.2
    strip = ""
    for b in range(NB):
        strip += rect(cx(b), 66, 38, 72, LIGHT, "none", 5) + text(cx(b) + 19, 150, str(b + 1), 10.5, GREY, ltr=True)
    pts = " ".join(f"{px(d)},{py(v):.1f}" for d, v in enumerate(vals))
    strip += f'<polyline points="{pts}" fill="none" stroke="{TEAL}" stroke-width="2.2" stroke-linejoin="round"/>'
    for d, v in enumerate(vals):
        strip += circle(px(d), f"{py(v):.1f}", 2.6, TEAL)
    a.add(a.show(strip, 0.5, fade=0.6))
    a.add(a.show(text(x0 - 12, 100, "سری", 13, GREY, anchor="end"), 0.6))
    # step 1: one row per model, cells = how many times the block was drawn
    for m in range(NM):
        row = text(x0 - 10, ry(m) + 9, str(m + 1), 9.5, GREY, anchor="end", ltr=True)
        for b in range(NB):
            n = counts[m][b]
            if n:
                row += rect(cx(b), ry(m), 38, 10, TEAL_BG, TEAL, 2, 1) + text(cx(b) + 19, ry(m) + 8.5, str(n), 9, INK, "bold", ltr=True)
            else:
                row += rect(cx(b), ry(m), 38, 10, "#ffffff", LINE, 2, 1, "3 2")
        a.add(a.show(row, 1.0 + m * 0.09, fade=0.25))
    a.add(a.show(text(x0 - 12, ys - 4, "نمونه", 12, GREY, anchor="end"), 1.0))
    # step 2: a small model per sample
    a.add(a.show(text(600, ys - 4, "مدل", 12, GREY), 3.4))
    for m in range(NM):
        a.add(a.show(circle(600, ry(m) + 5, 4.2, INDIGO), 3.4 + m * 0.07, fade=0.2))
    # step 3: target day (block tb); OOB rows get an outline, the others are dimmed
    a.add(a.show(rect(cx(tb) - 2, 64, 42, 312, "none", ORANGE, 6, 2.6), 5.4, fade=0.3))
    dim = "".join(f'<rect x="{x0 - 4}" y="{ry(m) - 0.5}" width="440" height="11" fill="#ffffff" fill-opacity="0.78"/>'
                  for m in range(NM) if m not in oob)
    a.add(a.show(dim, 5.9, fade=0.5))
    a.add(a.show("".join(rect(x0 - 4, ry(m) - 0.5, 440, 11, "none", ORANGE, 3, 1.5) for m in oob), 5.9, fade=0.5))
    a.add(a.show(text(660, 200, "OOB", 13, ORANGE, "bold", ltr=True) + text(660, 220, f"{len(oob)} مدل", 13, ORANGE, "bold"), 6.2, fade=0.4))
    # step 4: residuals of the OOB models, then the interval
    X0, Y = 380, 442
    a.add(a.show(text(W / 2, 402, "خطای هر یک از 20 روز: مقدار واقعی منهای میانگین پیش‌بینی مدل‌های OOB همان روز (ساختگی)", 13, GREY), 8.0))
    a.add(a.show(line(180, Y, 580, Y, LINE, 1.6), 8.0))
    band = f'<rect x="{X0 - q:.1f}" y="414" width="{2 * q:.1f}" height="56" rx="8" fill="{TEAL_BG}" fill-opacity="0.7" stroke="{TEAL}" stroke-width="2"/>'
    a.add(a.track(band, [(9.6, {"opacity": 0, "transform": tf(0, 0, 0.001, 1)}), (10.3, {"opacity": 1, "transform": tf(0, 0, 1, 1)})], origin="50% 50%"))
    for i, r in enumerate(res):
        a.add(a.show(circle(X0 + r, Y + (i % 3 - 1) * 9, 4.5, ORANGE_BG, ORANGE, 1.6), 8.2 + i * 0.07, fade=0.2, rise=-8))
    a.add(a.show(line(X0, 410, X0, 474, INK, 2) + text(X0, 488, "forecast", 12, INK, "bold", ltr=True)
                 + text(X0 - q, 488, "forecast - q", 12, TEAL, "bold", ltr=True)
                 + text(X0 + q, 488, "forecast + q", 12, TEAL, "bold", ltr=True), 9.6, fade=0.5))
    a.add(a.show(text(W / 2 + 232, 436, "بازه‌ی 80٪", 14, TEAL, "bold"), 10.2))
    a.captions([(0.4, "20 بار 10 بلوک پیوسته با جایگذاری برمی‌داریم؛ عدد هر خانه یعنی چند بار آمده"),
                (3.4, "روی هر نمونه یک مدل کوچک آموزش می‌دهیم؛ جمعاً 20 مدل"),
                (5.4, "هر روز فقط مدل‌هایی می‌ماند که بلوکش را ندیده‌اند (خانه‌ی خالی)؛ اینجا یک روز نمونه"),
                (8.0, "همین کار را برای هر 20 روز می‌کنیم؛ صدک 80٪ این 20 خطا نیم‌پهنای بازه می‌شود")])
    a.save()


if __name__ == "__main__":
    FIG.mkdir(exist_ok=True)
    for f in (ch02_ngram_window, ch03_edit_distance, ch04_robust_z, ch05_rolling_origin, ch06_gaps_next_date,
              ch07_quantile_p80, ch08_calibration_bins, ch09_shadow_deploy, ch09_psi_drift, ch10_router, ch10_tau_sweep, ch05_enbpi):
        f()
