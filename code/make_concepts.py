"""Concept diagrams (Persian SVG) of the chapters. Run: uv run python make_concepts.py

Every step drawn here is a step the chapter's code really runs; the facts are noted next to each.
"""
from pathlib import Path
from xml.sax.saxutils import escape

FIG = Path(__file__).resolve().parent.parent / "figures"
FONT = "Vazirmatn, Tahoma, sans-serif"
TEAL, TEAL_BG, ORANGE, ORANGE_BG, GREY, INK = "#0f766e", "#e6f4f1", "#e76f51", "#fdeee9", "#6b7280", "#1f2937"
W = 760


def text(x, y, s, size=15, color=INK, weight="normal", anchor="middle", ltr=False):
    # Base direction is always set (never "plaintext"), so a Persian line that starts with an English
    # word keeps Persian order. In RTL text-anchor start/end are mirrored, so callers pass the side
    # in screen terms ("start" = left edge at x) and it is flipped here.
    direction = "ltr" if ltr else "rtl"
    if not ltr and anchor in ("start", "end"):
        anchor = "end" if anchor == "start" else "start"
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{weight}" '
            f'text-anchor="{anchor}" direction="{direction}">{escape(s)}</text>')


def box(x, y, w, h, title, sub="", fill=TEAL_BG, stroke=TEAL, sub_ltr=False):
    out = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>']
    if sub:
        out.append(text(x + w / 2, y + h / 2 - 4, title, 15, INK, "bold"))
        out.append(text(x + w / 2, y + h / 2 + 17, sub, 12.5, GREY, ltr=sub_ltr))
    else:
        out.append(text(x + w / 2, y + h / 2 + 5, title, 15, INK, "bold"))
    return "".join(out)


def arrow(x1, y1, x2, y2, color=GREY, label="", label_dx=0):
    out = [f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="1.8" marker-end="url(#ah)"/>']
    if label:
        out.append(text((x1 + x2) / 2 + label_dx, (y1 + y2) / 2 + 4, label, 13, color, "bold", anchor="start" if label_dx else "middle"))
    return "".join(out)


def svg(name, height, body, title):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" '
            f'font-family="{FONT}" role="img" aria-label="{escape(title)}">'
            '<defs><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{GREY}"/></marker></defs>'
            f'<rect width="{W}" height="{height}" fill="#ffffff"/>')
    (FIG / name).write_text(head + "".join(body) + "</svg>\n", encoding="utf-8")
    print("saved", name)


def chain(x, y, w, h, gap, steps):
    """Vertical chain of boxes, top to bottom; returns the drawing and the y under the last box."""
    out = []
    for i, step in enumerate(steps):
        out.append(box(x, y, w, h, *step))
        if i < len(steps) - 1:
            out.append(arrow(x + w / 2, y + h, x + w / 2, y + h + gap - 2))
        y += h + gap
    return out, y - gap


def ch01_split():
    """Chapter 1, part D: random/stratified 60/20/20 split and the temporal split."""
    b = [text(W / 2, 34, "سه بخش داده و کار هرکدام", 18, INK, "bold")]
    # random split bar, drawn right to left as the text reads: train 60, validation 20, test 20
    x0, bw, y = 40, W - 80, 60
    parts = [("train ‏(60٪)", "مدل از این بخش یاد می‌گیرد", 0.6, TEAL_BG, TEAL),
             ("validation ‏(20٪)", "تنظیم مدل و threshold", 0.2, "#eef2ff", "#4f46e5"),
             ("test ‏(20٪)", "فقط یک بار، در پایان", 0.2, ORANGE_BG, ORANGE)]
    right = x0 + bw
    for title, sub, frac, fill, stroke in parts:
        w = bw * frac
        b.append(box(right - w, y, w - 4, 70, title, sub, fill, stroke))
        right -= w
    b.append(text(W / 2, y + 100, "split تصادفی (برای برچسب‌های نامتوازن: stratified تا نسبت کلاس‌ها در هر سه بخش یکی بماند)", 13, GREY))
    # temporal split
    y = 200
    b.append(text(W / 2, y, "split زمانی: وقتی داده زمان دارد", 18, INK, "bold"))
    y += 22
    right = x0 + bw
    for title, sub, frac, fill, stroke in [("train", "قدیمی‌ترین داده‌ها", 0.6, TEAL_BG, TEAL),
                                           ("validation", "بعد از train", 0.2, "#eef2ff", "#4f46e5"),
                                           ("test", "تازه‌ترین داده‌ها", 0.2, ORANGE_BG, ORANGE)]:
        w = bw * frac
        b.append(box(right - w, y, w - 4, 62, title, sub, fill, stroke))
        right -= w
    # time axis, right to left (Persian reading order: older on the right)
    ya = y + 86
    b.append(f'<line x1="{x0 + bw}" y1="{ya}" x2="{x0 + 6}" y2="{ya}" stroke="{GREY}" stroke-width="1.8" marker-end="url(#ah)"/>')
    b.append(text(x0 + bw, ya + 22, "گذشته", 13, GREY, anchor="end"))
    b.append(text(x0, ya + 22, "آینده", 13, GREY, anchor="start"))
    b.append(text(W / 2, ya + 22, "مدل فقط از گذشته یاد می‌گیرد و روی آینده‌ای که ندیده سنجیده می‌شود", 13, GREY))
    svg("ch01_split.svg", ya + 44, b, "train، validation و test؛ split تصادفی و زمانی")


def ch02_pipeline():
    """Chapter 2: normalize_fa -> char_wb 3-5 + word 1-2 grams -> hashing 2**18 -> SGDClassifier(log_loss) -> threshold."""
    b = [text(W / 2, 34, "از متن تا احتمال: مسیر مدل فصل ۲", 18, INK, "bold")]
    x, w, h, gap = 150, 460, 58, 26
    steps = [
        ("متن ورودی", "مثلاً عنوان یک خبر"),
        ("نرمال‌سازی (normalize_fa)", "ي/ك عربی ← ی/ک فارسی، ارقام ← لاتین، حذف اعراب، نیم‌فاصله ← فاصله"),
        ("تکه‌ها (n-gram)", "char_wb با طول ۳ تا ۵، و word با یک و دو کلمه"),
        ("hashing", "هر تکه ← یک خانه از 2^18 خانه؛ بدون واژه‌نامه"),
        ("مدل خطی", "نمره = b + Σ w·x   (SGDClassifier با log_loss)"),
        ("احتمال هر کلاس", "نمره ← احتمالی بین 0 و 1"),
    ]
    body, y_end = chain(x, 56, w, h, gap, steps)
    b += body
    # threshold decision
    yd = y_end + gap
    b.append(arrow(x + w / 2, y_end, x + w / 2, yd - 2))
    b.append(box(x, yd, w, h, "بیشترین احتمال ≥ threshold ؟", "", "#fff7e6", "#d97706"))
    yo = yd + h + 34
    b.append(arrow(x + w * 0.75, yd + h, x + w * 0.75 + 40, yo - 2, TEAL, "بله", 30))
    b.append(arrow(x + w * 0.25, yd + h, x + w * 0.25 - 40, yo - 2, ORANGE, "نه", -44))
    b.append(box(x + w * 0.75 - 60, yo, 200, 50, "جواب بده", "", TEAL_BG, TEAL))
    b.append(box(x + w * 0.25 - 140, yo, 200, 50, "abstain: «مطمئن نیستم»", "", ORANGE_BG, ORANGE))
    # side example of char_wb trigrams for «کتاب»
    ye = yo + 90
    b.append(text(W / 2, ye, "نمونه‌ی char_wb با طول ۳ برای «کتاب» (_ یعنی فاصله‌ای که char_wb اول و آخر کلمه می‌گذارد)", 13.5, INK))
    grams = ["_کت", "کتا", "تاب", "اب_"]
    gx = W / 2 + 1.5 * 110
    for g in grams:
        b.append(box(gx - 45, ye + 14, 90, 38, g))
        gx -= 110
    svg("ch02_pipeline.svg", ye + 70, b, "مسیر متن تا احتمال در مدل فصل ۲")


def ch03_pipeline():
    """Chapter 3: normalize -> (blocking for large data) -> scorer against master -> best >= threshold -> link; dedupe -> clusters."""
    b = [text(W / 2, 34, "وصل کردن اسم‌های کثیف به فهرست درست", 18, INK, "bold")]
    x, w, h, gap = 150, 460, 58, 26
    steps = [
        ("اسم ورودی (query)", "مثلاً «فروشگاه  كتاب» با ك عربی و فاصله‌ی اضافه"),
        ("نرمال‌سازی", "همان متن روی query و روی فهرست master"),
        ("blocking (برای داده‌ی بزرگ)", "فیلتر ارزان: فقط جفت‌های احتمالی می‌مانند"),
        ("امتیاز شباهت با هر اسم master", "rapidfuzz (ratio، token_set …)، Jaccard یا cosine روی n-gram"),
        ("بهترین امتیاز ≥ threshold ؟", ""),
    ]
    body, y_end = chain(x, 56, w, h, gap, steps)
    b += body
    yo = y_end + 34
    b.append(arrow(x + w * 0.75, y_end, x + w * 0.75 + 40, yo - 2, TEAL, "بله", 30))
    b.append(arrow(x + w * 0.25, y_end, x + w * 0.25 - 40, yo - 2, ORANGE, "نه", -44))
    b.append(box(x + w * 0.75 - 60, yo, 200, 50, "وصل به همان اسم", "", TEAL_BG, TEAL))
    b.append(box(x + w * 0.25 - 140, yo, 200, 50, "بدون جفت / بررسی", "", ORANGE_BG, ORANGE))
    # clustering and the chaining risk
    yc = yo + 96
    b.append(text(W / 2, yc, "dedupe یک ستون: جفت‌های بالای threshold به هم وصل و خوشه می‌شوند", 15, INK, "bold"))
    names = ["الف", "ب", "ج", "د"]
    cx = [W / 2 + 225, W / 2 + 75, W / 2 - 75, W / 2 - 225]
    cy = yc + 50
    for i, n in enumerate(names):
        b.append(f'<circle cx="{cx[i]}" cy="{cy}" r="22" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.6"/>')
        b.append(text(cx[i], cy + 5, n, 15, INK, "bold"))
        if i < 3:
            b.append(f'<line x1="{cx[i] - 22}" y1="{cy}" x2="{cx[i + 1] + 22}" y2="{cy}" stroke="{TEAL}" stroke-width="2"/>')
            b.append(text((cx[i] + cx[i + 1]) / 2, cy - 10, "شبیه", 12, GREY))
    b.append(text(W / 2, cy + 50, "خطر زنجیره (chaining): «الف» فقط شبیه «ب» است و «د» فقط شبیه «ج»؛", 13, ORANGE))
    b.append(text(W / 2, cy + 72, "ولی وصل‌های پشت‌سرهم «الف» و «د» را در یک خوشه می‌گذارند، با اینکه شبیه هم نیستند.", 13, ORANGE))
    svg("ch03_pipeline.svg", cy + 92, b, "مسیر fuzzy matching و خطر زنجیره در خوشه‌بندی")


def ch09_lifecycle():
    """Chapter 9: versioning -> temporal split + frozen benchmark -> champion/challenger -> shadow -> drift; privacy; export + golden test."""
    b = [text(W / 2, 34, "چرخه‌ی عمر مدل در فصل ۹", 18, INK, "bold")]
    x, w, h, gap = 90, 470, 58, 24
    steps = [
        ("۱. نسخه‌بندی داده", "shard‌های immutable، manifest و checksum"),
        ("۲. split زمانی و benchmark منجمد", "test همیشه آینده است و دیگر عوض نمی‌شود"),
        ("۳. champion / challenger", "مدل جدید فقط با قانون promotion جای قبلی را می‌گیرد"),
        ("۴. shadow", "مدل جدید کنار مدل فعلی اجرا می‌شود، جوابش به کاربر نمی‌رسد"),
        ("۵. مانیتورینگ drift", "PSI، KS و ADWIN روی داده‌ی تازه"),
    ]
    body, y_end = chain(x, 56, w, h, gap, steps)
    b += body
    # loop back: drift -> retrain on new data (back to step 1)
    xr = x + w + 40
    b.append(f'<path d="M{x + w},{y_end - h / 2} H{xr} V{56 + h / 2} H{x + w + 4}" fill="none" stroke="{ORANGE}" '
             f'stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#ah)"/>')
    b.append(text(xr + 12, (56 + y_end) / 2, "drift دیدی؟", 12.5, ORANGE, anchor="start"))
    b.append(text(xr + 12, (56 + y_end) / 2 + 18, "داده‌ی تازه، دور بعد", 12.5, ORANGE, anchor="start"))
    # side concerns
    ys = y_end + 40
    b.append(box(40, ys, 330, 62, "۶. حریم خصوصی", "masking و k-anonymity قبل از خروج داده", "#f3f4f6", GREY))
    b.append(box(W - 370, ys, 330, 62, "۷. export به TypeScript / ONNX", "golden test: همان ورودی، همان خروجی", "#f3f4f6", GREY))
    svg("ch09_lifecycle.svg", ys + 84, b, "چرخه‌ی عمر مدل: نسخه‌بندی تا drift")


if __name__ == "__main__":
    ch01_split()
    ch02_pipeline()
    ch03_pipeline()
    ch09_lifecycle()
