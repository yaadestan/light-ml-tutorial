"""Concept diagrams (Persian SVG) of the chapters. Run: uv run python make_concepts.py

Every step drawn here is a step the chapter's code really runs; the facts are noted next to each.
"""
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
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
    # write bytes so Windows does not turn the newline into CRLF (repository text is LF)
    (FIG / name).write_bytes((head + "".join(body) + "</svg>\n").encode("utf-8"))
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
    b = [text(W / 2, 34, "از متن تا احتمال: مسیر مدل فصل 2", 18, INK, "bold")]
    x, w, h, gap = 150, 460, 58, 26
    steps = [
        ("متن ورودی", "مثلاً عنوان یک خبر"),
        ("نرمال‌سازی (normalize_fa)", "ي/ك عربی ← ی/ک فارسی، ارقام ← لاتین، حذف اعراب، نیم‌فاصله ← فاصله"),
        ("تکه‌ها (n-gram)", "char_wb با طول 3 تا 5، و word با یک و دو کلمه"),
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
    b.append(text(W / 2, ye, "نمونه‌ی char_wb با طول 3 برای «کتاب» (_ یعنی فاصله‌ای که char_wb اول و آخر کلمه می‌گذارد)", 13.5, INK))
    grams = ["_کت", "کتا", "تاب", "اب_"]
    gx = W / 2 + 1.5 * 110
    for g in grams:
        b.append(box(gx - 45, ye + 14, 90, 38, g))
        gx -= 110
    svg("ch02_pipeline.svg", ye + 70, b, "مسیر متن تا احتمال در مدل فصل 2")


def ch03_pipeline():
    """Chapter 3: normalize -> (blocking for large data) -> scorer against master -> best >= threshold -> link; dedupe -> clusters."""
    b = [text(W / 2, 34, "وصل کردن اسم‌های کثیف به فهرست درست", 18, INK, "bold")]
    x, w, h, gap = 150, 460, 58, 26
    steps = [
        ("اسم ورودی (query)", "مثلاً «فروشگاه  كتاب» با ك عربی و فاصله‌ی اضافه"),
        ("نرمال‌سازی", "همان تبدیل روی query و روی فهرست master"),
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
    b = [text(W / 2, 34, "چرخه‌ی عمر مدل در فصل 9", 18, INK, "bold")]
    x, w, h, gap = 90, 470, 58, 24
    steps = [
        ("1. نسخه‌بندی داده", "shard‌های immutable، manifest و checksum"),
        ("2. split زمانی و benchmark منجمد", "test همیشه آینده است و دیگر عوض نمی‌شود"),
        ("3. champion / challenger", "مدل جدید فقط با قانون promotion جای قبلی را می‌گیرد"),
        ("4. shadow", "مدل جدید کنار مدل فعلی اجرا می‌شود، جوابش به کاربر نمی‌رسد"),
        ("5. مانیتورینگ drift", "PSI، KS و ADWIN روی داده‌ی تازه"),
    ]
    body, y_end = chain(x, 56, w, h, gap, steps)
    b += body
    # loop back: drift -> retrain on new data (back to step 1)
    xr = x + w + 40
    b.append(f'<path d="M{x + w},{y_end - h / 2} H{xr} V{56 + h / 2} H{x + w + 4}" fill="none" stroke="{ORANGE}" '
             f'stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#ah)"/>')
    b.append(text(xr + 12, (56 + y_end) / 2, "drift دیدی؟", 12.5, ORANGE, anchor="start"))
    b.append(text(xr + 12, (56 + y_end) / 2 + 18, "داده‌ی تازه، دور بعد", 12.5, ORANGE, anchor="start"))
    # side concerns connected to the lifecycle
    ys = y_end + 48
    b.append(f'<path d="M{x},{56 + h / 2} H30 V{ys + 31} H40" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#ah)"/>')
    b.append(f'<path d="M{x + w / 2},{y_end} V{ys - 18} H{W - 205} V{ys - 2}" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#ah)"/>')
    b.append(box(40, ys, 330, 62, "6. حریم خصوصی", "masking و k-anonymity قبل از خروج داده", "#f3f4f6", GREY))
    b.append(box(W - 370, ys, 330, 62, "7. export به TypeScript / ONNX", "golden test: همان ورودی، همان خروجی", "#f3f4f6", GREY))
    svg("ch09_lifecycle.svg", ys + 84, b, "چرخه‌ی عمر مدل: نسخه‌بندی تا drift")


def ch02_ngram_overlap():
    """Chapter 2: char_wb 3-grams of related words and their Jaccard with the first word (the numbers of the text)."""
    from sklearn.feature_extraction.text import CountVectorizer

    base = "کتاب"
    words = ["کتاب‌ها", "کتابی", "دفتر"]

    def grams(w):
        padded = f" {w} "
        return [padded[i:i + 3] for i in range(len(padded) - 2)]

    for w in [base] + words:  # same set as scikit-learn's char_wb
        v = CountVectorizer(analyzer="char_wb", ngram_range=(3, 3)).fit([w])
        assert set(v.get_feature_names_out()) == set(grams(w))
    ga = set(grams(base))
    jac = {w: len(ga & set(grams(w))) / len(ga | set(grams(w))) for w in words}
    assert [round(jac[w], 2) for w in words] == [0.38, 0.5, 0.0]  # the numbers in the chapter
    b = [text(W / 2, 34, "هر کلمه چند تکه‌ی سه‌حرفی دارد، و چند تا از آن‌ها مشترک است؟", 18, INK, "bold")]
    y = 62
    cw, gap = 64, 8

    def row(label, items, shared, y):
        out = [text(W - 30, y, label, 15, INK, "bold", anchor="start" if False else "end")]
        x = W - 30
        for g in items:
            ok = g in shared
            out.append(box(x - cw, y + 12, cw, 38, g.replace(" ", "_"), "", TEAL_BG if ok else "#f3f4f6", TEAL if ok else GREY))
            x -= cw + gap
        return out

    b += row(f"«{base}»", grams(base), ga, y)
    y += 88
    for w in words:
        inter, union = len(ga & set(grams(w))), len(ga | set(grams(w)))
        b += row(f"«{w}» در برابر «{base}»: مشترک {inter} از {union} تکه‌ی متمایز، Jaccard = {jac[w]:.2f}", grams(w), ga, y)
        y += 88
    b.append(text(W / 2, y + 6, "سبز: تکه‌ای که در «کتاب» هم هست. در سطح کلمه این چهار رشته کاملاً متفاوت‌اند، در سطح تکه‌ها شباهتشان دیده می‌شود.", 13, GREY))
    b.append(text(W / 2, y + 28, "(در «کتاب‌ها» نیم‌فاصله‌ی نامرئی هم جزو تکه‌هاست؛ پس «اب‌» و «ب‌ه» از آن می‌آیند.)", 12.5, GREY))
    svg("ch02_ngram_overlap.svg", y + 52, b, "تکه‌های سه‌حرفی کلمه‌های مرتبط و شباهت Jaccard آن‌ها با «کتاب»")


def ch02_hashing():
    """Chapter 2: hashing trick: bucket = abs(murmurhash3_32(gram)) % n_features; sparse vector; collisions vs n_features."""
    from sklearn.utils import murmurhash3_32

    n = 2 ** 18
    padded = " کتاب "
    gr = [padded[i:i + 3] for i in range(len(padded) - 2)]
    buckets = [abs(murmurhash3_32(g)) % n for g in gr]
    words = ["کتاب", "کتابی", "کتاب‌ها", "دفتر", "مدرسه", "خبر", "ورزش", "اقتصاد", "فرهنگ", "سیاست", "دانشگاه", "بازار"]
    allg = sorted({f" {w} "[i:i + 3] for w in words for i in range(len(w) + 2 - 2)})

    def collisions(nf):
        return len(allg) - len({abs(murmurhash3_32(g)) % nf for g in allg})

    c_big, c_small = collisions(2 ** 18), collisions(2 ** 6)
    assert c_small > c_big
    b = [text(W / 2, 34, "hashing trick: هر تکه یک شماره‌ی خانه می‌شود، بدون واژه‌نامه", 18, INK, "bold")]
    x0, bw = 80, W - 160
    for i, (g, k) in enumerate(zip(gr, buckets)):
        cx = W / 2 + (1.5 - i) * 150
        b.append(box(cx - 55, 62, 110, 40, g.replace(" ", "_"), ""))
        px = x0 + bw * (1 - k / n)  # right end is bucket 0, as the text reads
        b.append(f'<line x1="{cx}" y1="102" x2="{px}" y2="176" stroke="{GREY}" stroke-width="1.4" marker-end="url(#ah)"/>')
        b.append(text(px, 214 + (i % 2) * 18, str(k), 12, ORANGE, "bold", ltr=True))
        b.append(f'<rect x="{px - 2}" y="178" width="4" height="22" fill="{ORANGE}"/>')
    b.append(f'<rect x="{x0}" y="178" width="{bw}" height="22" fill="none" stroke="{GREY}" stroke-width="1.6"/>')
    b.append(text(x0 + bw, 168, "خانه‌ی 0", 12, GREY, anchor="end"))
    b.append(text(x0, 168, f"خانه‌ی {n - 1}", 12, GREY, anchor="start"))
    b.append(text(W / 2, 262, f"بردار {n:,} خانه‌ای: فقط {len(set(buckets))} خانه‌ی غیرصفر، بقیه صفرند (sparse)", 14, INK, "bold"))
    b.append(text(W / 2, 286, "bucket = abs(murmurhash3_32(gram)) % n_features", 13, GREY, ltr=True))
    b.append(text(W / 2, 318, f"برخورد (collision): {len(allg)} تکه‌ی متمایز از دوازده کلمه را در نظر بگیر.", 13.5, INK))
    b.append(text(W / 2, 342, f"با {n:,} خانه فقط {c_big} برخورد پیدا می‌شود؛ با 64 خانه {c_small} برخورد. خانه‌ی بیشتر یعنی برخورد کمتر.", 13.5, ORANGE))
    svg("ch02_hashing.svg", 366, b, "hashing trick: تبدیل تکه‌های متن به شماره‌ی خانه در یک بردار تُنُک")


def ch03_edit_distance():
    """Chapter 3: the Levenshtein table for «تهران» and «طهران» (distance 1)."""
    from rapidfuzz import fuzz
    from rapidfuzz.distance import Levenshtein

    a, c = "تهران", "طهران"
    m, n = len(a), len(c)
    d = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        d[i][0] = i
    for j in range(n + 1):
        d[0][j] = j
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            d[i][j] = min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] != c[j - 1]))
    assert d[m][n] == Levenshtein.distance(a, c) == 1
    ratio = fuzz.ratio(a, c)
    b = [text(W / 2, 34, "فاصله‌ی ویرایش: «تهران» تا «طهران»", 18, INK, "bold")]
    cell, x_right, y0 = 56, 560, 110
    # columns run right to left like the Persian text: column j sits at x_right - j * cell
    b.append(text(W / 2, 58, "سطرها: حرف‌های «تهران» (مبدأ)، ستون‌ها: حرف‌های «طهران» (مقصد)", 13, GREY))
    for j in range(n + 1):
        cx = x_right - j * cell
        if j:
            b.append(text(cx - cell / 2, y0 - 16, c[j - 1], 18, INK, "bold"))
    for i in range(m + 1):
        cy = y0 + i * cell
        if i:
            b.append(text(x_right + 40, cy + cell / 2 + 6, a[i - 1], 18, INK, "bold"))
        for j in range(n + 1):
            cx = x_right - j * cell
            on_path = (i == j) or False
            fill = ORANGE_BG if (i == j and i >= 0) else "#ffffff"
            if i == m and j == n:
                fill = TEAL_BG
            b.append(f'<rect x="{cx - cell}" y="{cy}" width="{cell}" height="{cell}" fill="{fill}" stroke="{GREY}" stroke-width="1"/>')
            b.append(text(cx - cell / 2, cy + cell / 2 + 6, str(d[i][j]), 16, TEAL if (i, j) == (m, n) else INK, "bold" if (i, j) == (m, n) else "normal", ltr=True))
    b.append(text(x_right + 40, y0 - 16, "", 12))
    yb = y0 + (m + 1) * cell + 30
    b.append(text(W / 2, yb - 6, "هر خانه = کمترین تعداد ویرایش برای تبدیل پیشوند سطر به پیشوند ستون (درج، حذف یا جایگزینی، هرکدام 1)", 13, GREY))
    yb += 30
    b.append(text(W / 2, yb, f"خانه‌ی سبز پایین سمت چپ = فاصله = {d[m][n]} (یک جایگزینی: ت ← ط)", 15, INK, "bold"))
    b.append(text(W / 2, yb + 26, f"fuzz.ratio همین دو اسم را {ratio:.0f} از 100 می‌دهد (جایگزینی در ratio یک حذف و یک درج حساب می‌شود)", 13, GREY))
    svg("ch03_edit_distance.svg", yb + 50, b, "جدول فاصله‌ی ویرایش بین تهران و طهران")


def ch09_versioning():
    """Chapter 9: immutable shards, a manifest with sha256 per shard, version id = hash of the manifest, tamper detection."""
    import hashlib

    def h(s):
        return hashlib.sha256(s.encode()).hexdigest()

    shards = {f"shard-{i}": f"rows of shard {i}" for i in range(1, 5)}
    sh = {k: h(v) for k, v in shards.items()}
    v1 = h("\n".join(sh[f"shard-{i}"] for i in (1, 2, 3)))
    v2 = h("\n".join(sh[f"shard-{i}"] for i in (1, 2, 3, 4)))
    assert v1 != v2
    bad = h(shards["shard-2"] + " ")
    assert bad != sh["shard-2"]
    b = [text(W / 2, 34, "نسخه‌بندی داده: shard‌های ثابت و manifest", 18, INK, "bold")]
    bw, bh = 122, 60

    def version(y, name, vid, items, new=()):
        out = [box(16, y, 150, 70, f"manifest {name}", f"sha256: {vid[:6]}…", "#eef2ff", "#4f46e5", sub_ltr=True)]
        x = W - 24 - bw
        for k in items:
            fresh = k in new
            out.append(box(x, y + 5, bw, bh, k, f"sha256: {sh[k][:6]}…", ORANGE_BG if fresh else TEAL_BG, ORANGE if fresh else TEAL, sub_ltr=True))
            out.append(f'<line x1="{x}" y1="{y + 5 + bh / 2}" x2="168" y2="{y + 35}" stroke="{GREY}" stroke-width="1" stroke-dasharray="3 3"/>')
            x -= bw + 10
        return out

    b += version(60, "v1", v1, ["shard-1", "shard-2", "shard-3"])
    b += version(160, "v2", v2, ["shard-1", "shard-2", "shard-3", "shard-4"], new=("shard-4",))
    b.append(text(W / 2, 262, "در v2 سه shard قبلی دست‌نخورده می‌مانند، یک shard تازه می‌آید و یک manifest تازه نوشته می‌شود؛ manifest v1 عوض نمی‌شود.", 13.5, INK))
    y = 300
    b.append(box(60, y, 300, 70, "یک بایت در shard-2 عوض شد", f"sha256: {bad[:6]}… (قبلاً {sh['shard-2'][:6]}…)", ORANGE_BG, ORANGE, sub_ltr=True))
    b.append(arrow(360, y + 35, 410, y + 35))
    b.append(box(410, y, 290, 70, "checksum نمی‌خواند", "خطای صریح، آموزش اصلاً شروع نمی‌شود", "#fff7e6", "#d97706"))
    svg("ch09_versioning.svg", y + 100, b, "shardهای immutable، manifest با sha256 و تشخیص دست‌کاری")


def ch10_router():
    """Chapter 10: the review router: comment -> model -> calibrated confidence -> route or human review."""
    b = [text(W / 2, 34, "مسیریاب نظرها در پروژه‌ی پایانی", 18, INK, "bold")]
    x, w, h, gap = 150, 460, 52, 22
    steps = [("نظر مشتری", "متن خام فارسی"),
             ("نرمال‌سازی + n-gram هش‌شده", "char_wb و word؛ 65536 خانه و پس از هرس 12937"),
             ("logistic regression چندکلاسه", "امتیاز سه کلاس: negative، positive، neutral"),
             ("calibration با temperature", "softmax با ضریب beta؛ beta از نیمه‌ی A داده‌ی val"),
             ("قانون کلمه‌های منفی (اگر ruleWins=true)", "با کلمه‌ی منفی، برچسب منفی با احتمال خودش"),
             ("آیا بیشترین احتمال دست‌کم tau است؟", "")]
    body, y_end = chain(x, 56, w, h, gap, steps)
    b += body
    yo = y_end + 36
    b.append(arrow(x + w * 0.78, y_end, x + w * 0.78 + 20, yo - 2, TEAL, "بله", 24))
    b.append(arrow(x + w * 0.22, y_end, x + w * 0.22 - 20, yo - 2, ORANGE, "نه", -34))
    b.append(box(x + w * 0.78 - 130, yo, 300, 56, "نتیجه‌ی کلاس را بپذیر", "", TEAL_BG, TEAL))
    b.append(box(x + w * 0.22 - 140, yo, 160, 56, "human_review", "", ORANGE_BG, ORANGE))
    y2 = yo + 56 + 28
    b.append(arrow(x + w * 0.78 + 20, yo + 56, x + w * 0.78 + 20, y2 - 2))
    b.append(box(x + w * 0.78 - 190, y2, 150, 50, "negative", "صف پشتیبانی", "#fef2f2", "#dc2626"))
    b.append(box(x + w * 0.78 - 30, y2, 190, 50, "positive / neutral", "بسته‌شدن خودکار", TEAL_BG, TEAL))
    b.append(text(W / 2, y2 + 82, "tau روی نیمه‌ی B از val انتخاب می‌شود: کمترین confidence که دقت جواب‌های پذیرفته‌شده را به دست‌کم 0.85 برساند.", 13, GREY))
    svg("ch10_router.svg", y2 + 102, b, "مسیر یک نظر: مدل، calibration، آستانه‌ی abstain و مقصد نهایی")


def p02_leakage():
    """Project 2: the same text on both sides of a random split vs a group split decided by a hash of the text."""
    import hashlib

    rows = [("غذا سرد رسید", "train", "train"), ("عالی بود ممنون", "train", "train"), ("غذا سرد رسید", "test", "train"),
            ("بسته‌بندی خراب بود", "test", "test"), ("عالی بود ممنون", "train", "train"), ("غذا سرد رسید", "train", "train")]
    group = {}
    for t, _, _ in rows:
        group[t] = "test" if int(hashlib.sha256(t.encode()).hexdigest(), 16) % 10 >= 8 else "train"
    b = [text(W / 2, 34, "یک متن، دو سمت split: چرا نشت می‌کند و تقسیم گروهی چه می‌کند", 18, INK, "bold")]
    cols = {"text": 710, "rand": 360, "grp": 120}
    y = 70
    b.append(text(cols["text"], y, "متن نظر", 14, INK, "bold", anchor="end"))
    b.append(text(cols["rand"] + 80, y, "split تصادفی ردیف‌ها", 14, ORANGE, "bold"))
    b.append(text(cols["grp"] + 70, y, "split گروهی (hash متن)", 14, TEAL, "bold"))
    for i, (t, rnd, _) in enumerate(rows):
        yy = y + 18 + i * 44
        g = group[t]
        dup = [r[0] for r in rows].count(t) > 1
        b.append(f'<rect x="40" y="{yy}" width="{W - 80}" height="38" rx="6" fill="{"#fdf6f3" if dup and t == "غذا سرد رسید" else "#ffffff"}" stroke="#e5e7eb"/>')
        b.append(text(cols["text"], yy + 25, f"{i + 1}. {t}", 14, INK, anchor="end"))
        b.append(box(cols["rand"], yy + 5, 160, 28, rnd, "", ORANGE_BG if rnd == "test" else "#f3f4f6", ORANGE if rnd == "test" else GREY))
        b.append(box(cols["grp"], yy + 5, 140, 28, g, "", ORANGE_BG if g == "test" else TEAL_BG, ORANGE if g == "test" else TEAL))
    # visual teal bracket linking the 3 duplicate rows (1, 3, 6) in the group-split column
    y_r1 = y + 18 + 0 * 44 + 19
    y_r3 = y + 18 + 2 * 44 + 19
    y_r6 = y + 18 + 5 * 44 + 19
    bx = cols["grp"] - 14
    b.append(f'<path d="M{cols["grp"]},{y_r1} H{bx} V{y_r6} H{cols["grp"]} M{bx},{y_r3} H{cols["grp"]}" fill="none" stroke="{TEAL}" stroke-width="2"/>')
    b.append(text(bx - 6, (y_r1 + y_r6) / 2 + 4, "یک hash", 11, TEAL, "bold", anchor="end"))
    ye = y + 18 + len(rows) * 44 + 24
    # the chosen duplicates land on both sides at random, never when split by group
    assert {rows[0][1], rows[2][1]} == {"train", "test"} and len({group[t] for t, _, _ in rows if t == "غذا سرد رسید"}) == 1
    b.append(text(W / 2, ye, "ردیف‌های 1 و 3 و 6 همان متن‌اند: در split تصادفی ردیف 3 به test رفته و مدل جوابش را از ردیف‌های 1 و 6 حفظ کرده.", 13, ORANGE))
    b.append(text(W / 2, ye + 24, "در split گروهی همه‌ی نسخه‌های یک متن، چون hash یکسان دارند، همیشه به یک سمت می‌روند. (ستون‌ها مثال‌اند.)", 13, TEAL))
    svg("p02_leakage.svg", ye + 50, b, "متن تکراری در train و test در split تصادفی، و split گروهی با hash")


def ch00a_broadcasting_axis():
    """Chapter 00a: axis=0 vs axis=1 collapse directions, and (2, 3) - (3,) broadcasting."""
    b = [text(W / 2, 32, "تفاوت axis=0 و axis=1، و شکلِ کار broadcasting در NumPy", 17, INK, "bold")]
    mat = [[1, 2, 3], [4, 5, 6]]
    cw, ch = 48, 36
    # Right panel (RTL first): axis=0 collapses rows -> [5, 7, 9]
    rx, ry = 460, 82
    b.append(text(rx + 1.5 * cw, 64, "axis=0 : جمع روی سطرها (نتیجه به ازای هر ستون)", 13, TEAL, "bold"))
    for r in range(2):
        for c in range(3):
            x0, y0 = rx + c * cw, ry + r * ch
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.3"/>')
            b.append(text(x0 + cw / 2, y0 + 23, str(mat[r][c]), 14, INK, "bold", ltr=True))
    for c, s in enumerate([5, 7, 9]):
        cx = rx + c * cw + cw / 2
        b.append(arrow(cx, ry + 2 * ch + 2, cx, ry + 2 * ch + 26, TEAL))
        b.append(f'<rect x="{rx + c * cw}" y="{ry + 2 * ch + 28}" width="{cw}" height="{ch}" fill="#ffffff" stroke="{TEAL}" stroke-width="1.6"/>')
        b.append(text(cx, ry + 2 * ch + 51, str(s), 14, TEAL, "bold", ltr=True))

    # Left panel: axis=1 collapses columns -> [6, 15]
    lx, ly = 140, 82
    b.append(text(lx + 1.1 * cw, 64, "axis=1 : جمع روی ستون‌ها (نتیجه به ازای هر سطر)", 13, ORANGE, "bold"))
    for r in range(2):
        for c in range(3):
            x0, y0 = lx + c * cw, ly + r * ch
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.3"/>')
            b.append(text(x0 + cw / 2, y0 + 23, str(mat[r][c]), 14, INK, "bold", ltr=True))
        row_sum = sum(mat[r])
        ym = ly + r * ch + ch / 2
        b.append(arrow(lx - 2, ym, lx - 28, ym, ORANGE))
        b.append(f'<rect x="{lx - 78}" y="{ly + r * ch}" width="{cw}" height="{ch}" fill="#ffffff" stroke="{ORANGE}" stroke-width="1.6"/>')
        b.append(text(lx - 54, ly + r * ch + 23, str(row_sum), 14, ORANGE, "bold", ltr=True))

    # Bottom section: (2, 3) - (3,) broadcasting (left-to-right for non-commutative subtraction)
    by = 236
    b.append(f'<line x1="40" y1="{by - 18}" x2="{W - 40}" y2="{by - 18}" stroke="#e5e7eb" stroke-width="1.4"/>')
    b.append(text(W / 2, by + 6, "broadcasting: بردار سطری به‌صورت مجازی روی هر دو سطر ماتریس کش می‌آید", 14, INK, "bold"))
    y_mat = by + 28
    # Matrix A (2x3) on left
    ax0 = 96
    for r in range(2):
        for c in range(3):
            x0, y0 = ax0 + c * cw, y_mat + r * ch
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.2"/>')
            b.append(text(x0 + cw / 2, y0 + 23, str(mat[r][c]), 13, INK, "bold", ltr=True))
    b.append(text(ax0 + 1.5 * cw, y_mat + 2 * ch + 20, "m: shape (2, 3)", 12, GREY, ltr=True))
    b.append(text(ax0 + 3 * cw + 22, y_mat + ch + 5, "-", 20, INK, "bold", ltr=True))
    # Broadcasted B (3,) -> (2, 3) in middle
    bx0 = 286
    vec = ["2.5", "3.5", "4.5"]
    for r in range(2):
        for c in range(3):
            x0, y0 = bx0 + c * cw, y_mat + r * ch
            dash = ' stroke-dasharray="4 3"' if r == 1 else ""
            fill = ORANGE_BG if r == 0 else "#fff8f6"
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{fill}" stroke="{ORANGE}" stroke-width="1.2"{dash}/>')
            b.append(text(x0 + cw / 2, y0 + 23, vec[c], 12.5, ORANGE if r == 0 else GREY, "bold" if r == 0 else "normal", ltr=True))
    b.append(text(bx0 + 1.5 * cw, y_mat + 2 * ch + 20, "(3,) -> stretched to (2, 3)", 11.5, ORANGE, ltr=True))
    b.append(text(bx0 + 3 * cw + 22, y_mat + ch + 5, "=", 20, INK, "bold", ltr=True))
    # Result (2x3) on right
    cx0 = 476
    res = [["-1.5", "-1.5", "-1.5"], ["+1.5", "+1.5", "+1.5"]]
    for r in range(2):
        for c in range(3):
            x0, y0 = cx0 + c * cw, y_mat + r * ch
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="#f3f4f6" stroke="{GREY}" stroke-width="1.2"/>')
            b.append(text(x0 + cw / 2, y0 + 23, res[r][c], 12.5, INK, "bold", ltr=True))
    b.append(text(cx0 + 1.5 * cw, y_mat + 2 * ch + 20, "result (2, 3)", 12, GREY, ltr=True))
    svg("ch00a_broadcasting_axis.svg", y_mat + 2 * ch + 46, b, "تفاوت axis=0 و axis=1 و نحوه‌ی کار broadcasting در NumPy")


def ch01_cv_folds():
    """Chapter 1: KFold (k=5) vs TimeSeriesSplit (5 splits), both aligned left -> right (past -> future)."""
    b = [text(W / 2, 32, "تفاوت KFold (5 تکه) با TimeSeriesSplit در داده‌ی زمانی", 17, INK, "bold")]
    x0, total_w, rh, gap = 70, 560, 24, 8
    # Top: KFold (left -> right)
    b.append(text(W - 60, 64, "KFold (k=5): هر بار یک تکه test است؛ برای داده‌ی زمانی آینده به گذشته نشت می‌کند", 13.5, ORANGE, "bold", anchor="end"))
    y = 78
    bw = total_w / 5
    for fold in range(5):
        b.append(text(W - 60, y + 17, f"دور {fold + 1}", 12, GREY, anchor="end"))
        for k in range(5):
            bx = x0 + k * bw
            is_test = k == fold
            b.append(f'<rect x="{bx + 2}" y="{y}" width="{bw - 4}" height="{rh}" rx="4" fill="{ORANGE if is_test else TEAL}" opacity="{0.9 if is_test else 0.78}"/>')
            b.append(text(bx + bw / 2, y + 16, "test" if is_test else "train", 11, "#ffffff", "bold", ltr=True))
        y += rh + gap
    # Bottom: TimeSeriesSplit (left -> right: past -> future)
    y += 22
    b.append(text(W - 60, y, "TimeSeriesSplit (5): آموزش همیشه گذشته است و آزمون همیشه آینده (بدون نشت زمانی)", 13.5, TEAL, "bold", anchor="end"))
    y += 16
    seg = total_w / 6
    for fold in range(5):
        b.append(text(W - 60, y + 17, f"دور {fold + 1}", 12, GREY, anchor="end"))
        train_w = (fold + 1) * seg
        b.append(f'<rect x="{x0}" y="{y}" width="{train_w - 3}" height="{rh}" rx="4" fill="{TEAL}" opacity="0.82"/>')
        b.append(text(x0 + train_w / 2, y + 16, "train", 11, "#ffffff", "bold", ltr=True))
        b.append(f'<rect x="{x0 + train_w + 1}" y="{y}" width="{seg - 4}" height="{rh}" rx="4" fill="{ORANGE}" opacity="0.92"/>')
        b.append(text(x0 + train_w + seg / 2, y + 16, "test", 11, "#ffffff", "bold", ltr=True))
        rem_x = x0 + (fold + 2) * seg + 1
        rem_w = x0 + total_w - rem_x
        if rem_w > 6:
            b.append(f'<rect x="{rem_x}" y="{y}" width="{rem_w}" height="{rh}" rx="4" fill="#e5e7eb"/>')
            if rem_w > 70:
                b.append(text(rem_x + rem_w / 2, y + 16, "آینده‌ی دیده‌نشده", 10.5, GREY))
        y += rh + gap
    b.append(text(x0, y + 20, "گذشته", 12.5, GREY, "bold", anchor="start"))
    b.append(arrow(x0 + 52, y + 15, x0 + total_w - 52, y + 15, GREY))
    b.append(text(x0 + total_w, y + 20, "آینده", 12.5, GREY, "bold", anchor="end"))
    svg("ch01_cv_folds.svg", y + 40, b, "مقایسه‌ی KFold با TimeSeriesSplit برای جلوگیری از نشت زمانی")


def ch11_decision():
    """Chapter 11: Persian RTL decision flowchart replacing the English ASCII tree."""
    b = [text(W / 2, 32, "نمودار تصمیم: کی و چطور از مدل سبک فراتر برویم؟", 17.5, INK, "bold")]
    # The question boxes sit a little right of centre so the "no/yes" exits on the left have room.
    cx = W / 2 + 25
    b.append(box(cx - 210, 52, 420, 44, "شروع: مدل سبک فعلی به هدف محصول نمی‌رسد", "", ORANGE_BG, ORANGE))
    b.append(arrow(cx, 96, cx, 120))
    # Gate 1
    b.append(box(cx - 210, 122, 420, 48, "1. آیا روی test منجمد و در برابر baseline سنجیده شده؟", "", "#fff7e6", "#d97706"))
    b.append(arrow(cx - 210, 146, 160, 146, ORANGE))
    b.append(text((cx - 210 + 160) / 2, 138, "نه", 13, ORANGE, "bold"))
    b.append(box(12, 122, 146, 48, "اول اندازه بگیر", "فصل‌های 1 و 9", ORANGE_BG, ORANGE))
    b.append(arrow(cx, 170, cx, 196, TEAL, "بله", 22))
    # Gate 2
    b.append(box(cx - 210, 198, 420, 48, "2. آیا بیشتر خطاها از داده، برچسب، نشت یا drift است؟", "", "#fff7e6", "#d97706"))
    b.append(arrow(cx - 210, 222, 160, 222, ORANGE))
    b.append(text((cx - 210 + 160) / 2, 214, "بله", 13, ORANGE, "bold"))
    b.append(box(12, 198, 146, 48, "داده را درست کن", "پروژه و فصل 9", ORANGE_BG, ORANGE))
    b.append(arrow(cx, 246, cx, 276, TEAL, "نه", 18))
    # 4 problem branches
    cx = W / 2
    b.append(text(cx, 294, "3. بر اساس نوع خطا و داده، قدم بعدی را انتخاب کن:", 13.5, INK, "bold"))
    branches = [
        ("داده‌ی جدولی غیرخطی", "HistGradientBoosting"),
        ("معنا، نفی یا کنایه", "Embedding → Transformer"),
        ("برچسب کم، متن زیاد", "LLM معلم + تقطیر به سبک"),
        ("سری زمانی چندتایی", "Backtest با Naive/ETS/Ridge"),
    ]
    bw, bh, gap = 178, 64, 8
    x_start = (W - (4 * bw + 3 * gap)) / 2
    yb = 310
    for i, (t1, t2) in enumerate(branches):
        bx = x_start + (3 - i) * (bw + gap)
        # The Embedding -> Transformer step is drawn left to right so the arrow reads in order.
        b.append(box(bx, yb, bw, bh, t1, t2, TEAL_BG, TEAL, sub_ltr="→" in t2))
        b.append(arrow(bx + bw / 2, yb + bh, bx + bw / 2, yb + bh + 26, GREY))
    # Final gate
    yg = yb + bh + 28
    b.append(box(cx - 245, yg, 490, 52, "4. روی همان test منجمد، همان معیار و داخل بودجه‌ی هزینه/تأخیر بهتر شد؟", "", "#fff7e6", "#d97706"))
    yo = yg + 82
    b.append(arrow(cx + 120, yg + 52, cx + 150, yo - 2, TEAL, "بله", 26))
    b.append(arrow(cx - 120, yg + 52, cx - 150, yo - 2, ORANGE, "نه", -34))
    b.append(box(cx + 35, yo, 250, 50, "انتشار با shadow + rollback", "طبق چرخه‌ی عمر فصل 9", TEAL_BG, TEAL))
    b.append(box(cx - 285, yo, 250, 50, "یک پله برگرد عقب", "مدل ساده‌تر برنده است", ORANGE_BG, ORANGE))
    svg("ch11_decision.svg", yo + 72, b, "نمودار تصمیم برای رفتن از مدل سبک به مدل سنگین‌تر")


def ch03_chaining_vs_average():
    """Chapter 3: 3-node triangle comparing connected components (chaining) vs average linkage."""
    from rapidfuzz import fuzz

    n1, n2, n3 = "شرکت نفت ایران", "شرکت نفت و گاز ایران", "شرکت گاز ایران"
    s12 = fuzz.token_sort_ratio(n1, n2)
    s23 = fuzz.token_sort_ratio(n2, n3)
    s13 = fuzz.token_sort_ratio(n1, n3)
    avg = (s23 + s13) / 2
    b = [text(W / 2, 32, "تفاوت connected components (زنجیره) با average linkage (آستانه = 82)", 16.5, INK, "bold")]

    def triangle(cx, cy, title, title_col, chained):
        out = [text(cx, 66, title, 14, title_col, "bold")]
        p1, p2, p3 = (cx, cy), (cx + 110, cy + 125), (cx - 110, cy + 125)
        if chained:
            out.append(f'<ellipse cx="{cx}" cy="{cy + 74}" rx="160" ry="102" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.5" stroke-dasharray="5 4"/>')
        else:
            out.append(f'<ellipse cx="{cx + 55}" cy="{cy + 62}" rx="96" ry="82" transform="rotate(36 {cx + 55} {cy + 62})" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.5"/>')
        # Edges
        out.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p2[0]}" y2="{p2[1]}" stroke="{TEAL}" stroke-width="2.2"/>')
        out.append(f'<line x1="{p2[0]}" y1="{p2[1]}" x2="{p3[0]}" y2="{p3[1]}" stroke="{TEAL}" stroke-width="2.2"/>')
        out.append(f'<line x1="{p1[0]}" y1="{p1[1]}" x2="{p3[0]}" y2="{p3[1]}" stroke="{ORANGE}" stroke-width="1.8" stroke-dasharray="5 4"/>')
        # Edge labels
        out.append(text((p1[0] + p2[0]) / 2 + 26, (p1[1] + p2[1]) / 2, f"{s12:.1f}", 12, TEAL, "bold", ltr=True))
        out.append(text((p2[0] + p3[0]) / 2, p2[1] + 20, f"{s23:.1f}", 12, TEAL, "bold", ltr=True))
        out.append(text((p1[0] + p3[0]) / 2 - 28, (p1[1] + p3[1]) / 2, f"{s13:.1f}", 12, ORANGE, "bold", ltr=True))
        # Nodes
        for (px, py), lbl, sub in ((p1, "1", n1), (p2, "2", n2), (p3, "3", n3)):
            out.append(f'<circle cx="{px}" cy="{py}" r="18" fill="#ffffff" stroke="{INK}" stroke-width="1.8"/>')
            out.append(text(px, py + 5, lbl, 14, INK, "bold"))
        return out

    assert s12 >= 82 and s23 >= 82 and s13 < 82 and avg < 82, (s12, s23, s13, avg)
    b += triangle(W * 0.72, 118, "connected components: هر سه در یک خوشه", ORANGE, True)
    b += triangle(W * 0.28, 118, "average linkage: خوشه‌ی 1 و 2، و 3 تنها", TEAL, False)
    # Plain sentences only: an operator between numbers inside RTL text is reordered by bidi.
    y = 304
    b.append(text(W / 2, y, f"1: «{n1}»   |   2: «{n2}»   |   3: «{n3}»", 13, INK, "bold"))
    b.append(text(W / 2, y + 26, f"زنجیره: دو یال {s12:.1f} کافی است تا 3 هم به خوشه بپیوندد، با اینکه امتیاز 1 و 3 فقط {s13:.1f} است.", 12.5, GREY))
    b.append(text(W / 2, y + 48, f"در average linkage اول 1 و 2 یکی می‌شوند؛ میانگین امتیاز 3 با آن‌ها {avg:.1f} است و از 82 کمتر، پس ادغام می‌ایستد.", 12.5, GREY))
    svg("ch03_chaining_vs_average.svg", y + 70, b, "مقایسه‌ی connected components و average linkage روی سه نام شرکت")


def p03_temporal_split():
    """Project 3: RTL temporal split timeline (2020-2022 train -> 2023 val -> 2024-2025 frozen test)."""
    b = [text(W / 2, 32, "تقسیم زمانی پروژه‌ی اسنپ‌فود: اول آموزش، بعد اعتبارسنجی، در آخر آزمون منجمد", 16, INK, "bold")]
    y, h = 72, 86
    # Timeline left -> right (past -> future)
    b.append(box(30, y, 270, h, "آموزش (train)", "2020 تا 2022، 150,000 نظر، بدون امتیاز 6", TEAL_BG, TEAL))
    b.append(arrow(300, y + h / 2, 336, y + h / 2, GREY))
    b.append(box(338, y, 180, h, "اعتبارسنجی (val)", "2023، 50,000 نظر", "#fff7e6", "#d97706"))
    b.append(arrow(518, y + h / 2, 554, y + h / 2, GREY))
    b.append(box(556, y, 174, h, "آزمون منجمد (test)", "2024 به بعد، 60,000 نظر", ORANGE_BG, ORANGE))
    b.append(arrow(60, y + h + 28, W - 60, y + h + 28, GREY))
    b.append(text(W / 2, y + h + 50, "زمان از چپ (گذشته) به راست (آینده) پیش می‌رود.", 13, GREY))
    b.append(text(W / 2, y + h + 72, "آستانه روی val انتخاب می‌شود و test فقط یک بار، در گزارش نهایی، دیده می‌شود.", 13, GREY))
    svg("p03_temporal_split.svg", y + h + 92, b, "تقسیم زمانی داده‌های پروژه‌ی اسنپ‌فود به train، val و test")


def p06_export_architecture():
    """Project 6: Python -> model.json (81 KB) -> Node/TS router.ts + server.ts + router.test.ts."""
    b = [text(W / 2, 32, "معماری بسته‌بندی و سرویس‌دهی: از پایتون تا سرویس TypeScript", 17, INK, "bold")]
    # Top row: Python export (right to left)
    y1, h1 = 62, 62
    b.append(box(510, y1, 210, h1, "مدل پایتون (sklearn)", "210,682 وزن، 2.10 مگابایت", TEAL_BG, TEAL))
    b.append(arrow(510, y1 + h1 / 2, 476, y1 + h1 / 2, TEAL))
    b.append(box(270, y1, 204, h1, "هرس و int8", "8,805 وزن می‌ماند (آستانه‌ی 0.3)", "#fff7e6", "#d97706"))
    b.append(arrow(270, y1 + h1 / 2, 236, y1 + h1 / 2, ORANGE))
    b.append(box(36, y1, 198, h1, "model.json (81 KB)", "و golden.json با 315 نمونه", ORANGE_BG, ORANGE))
    # Down arrow from model.json to Node/TS
    b.append(arrow(135, y1 + h1, 135, y1 + h1 + 36, ORANGE, "بارگذاری بدون پایتون", 76))
    # Bottom row: Node/TS service (left to right)
    y2 = y1 + h1 + 38
    b.append(box(36, y2, 220, 68, "router.ts (موتور امتیازدهی)", "normalize → murmur3 → sigmoid", TEAL_BG, TEAL, sub_ltr=True))
    b.append(arrow(256, y2 + 34, 290, y2 + 34, TEAL))
    b.append(box(292, y2, 206, 68, "server.ts (سرویس HTTP)", "POST /route · 400/405/413/415", TEAL_BG, TEAL, sub_ltr=True))
    b.append(arrow(498, y2 + 34, 532, y2 + 34, TEAL))
    b.append(box(534, y2, 186, 68, "router.test.ts (13 تست)", "اختلاف با پایتون کمتر از 1e-9", "#eef2ff", "#4f46e5"))
    b.append(text(W / 2, y2 + 96, "یک فایل JSON ثابت 81 کیلوبایتی پل بین آموزش پایتون و سرویس بدون وابستگی Node/TypeScript است.", 13, GREY))
    svg("p06_export_architecture.svg", y2 + 118, b, "معماری بسته‌بندی مدل در پایتون و اجرای سرویس در Node/TypeScript")


def ch01_leakage():
    """Chapter 1: Wrong (preprocess/select before split -> leakage) vs Right (split -> Pipeline.fit(train))."""
    b = [text(W / 2, 32, "نشت داده (Data Leakage): چرا پیش‌پردازش باید داخل Pipeline باشد؟", 17, INK, "bold")]
    # The two accuracies are the ones printed by the chapter's own code run; read them from the chapter text.
    chapter = (ROOT / "01-stats-ml-fundamentals.md").read_text(encoding="utf-8")
    m = re.search(r"leaky selection accuracy=([\d.]+)\s+honest pipeline accuracy=([\d.]+)", chapter)
    assert m, "leakage output line not found in chapter 1"
    leaky, honest = m.group(1), m.group(2)
    # Wrong path (right column)
    rx, rw = 400, 320
    b.append(text(rx + rw / 2, 66, "غلط: پیش‌پردازش قبل از split (نشت!)", 14.5, ORANGE, "bold"))
    b.append(box(rx, 80, rw, 46, "کل داده (train + test)", "", "#f3f4f6", GREY))
    b.append(arrow(rx + rw / 2, 126, rx + rw / 2, 150, ORANGE))
    b.append(box(rx, 152, rw, 54, "Scaler / SelectKBest روی کل داده", "آمار test هم وارد انتخاب ویژگی شد!", ORANGE_BG, ORANGE))
    b.append(arrow(rx + rw / 2, 206, rx + rw / 2, 230, ORANGE))
    b.append(box(rx, 232, rw, 46, "split به train و test", f"عدد test مصنوعی و خوش‌بینانه ({leaky})", "#fef2f2", "#dc2626"))
    # Right path (left column)
    lx, lw = 40, 320
    b.append(text(lx + lw / 2, 66, "درست: اول split، بعد Pipeline روی train", 14.5, TEAL, "bold"))
    b.append(box(lx, 80, lw, 46, "اول split به train و test", "test کاملاً قفل و کنار گذاشته می‌شود", TEAL_BG, TEAL))
    b.append(arrow(lx + lw / 2, 126, lx + lw / 2, 150, TEAL))
    b.append(box(lx, 152, lw, 54, "Pipeline.fit(train)", "میانگین و انتخاب ویژگی فقط از train", TEAL_BG, TEAL))
    b.append(arrow(lx + lw / 2, 206, lx + lw / 2, 230, TEAL))
    b.append(box(lx, 232, lw, 46, "Pipeline.transform(test)", f"ارزیابی صادقانه روی داده‌ی ندیده ({honest})", "#e6f4f1", TEAL))
    b.append(text(W / 2, 314, "قانون طلایی: هر تبدیلی که از داده چیزی یاد می‌گیرد (میانگین، IDF، انتخاب ویژگی) فقط روی train fit می‌شود.", 13, GREY))
    svg("ch01_leakage.svg", 336, b, "مقایسه‌ی مسیر غلط (نشت داده قبل از split) و مسیر درست (Pipeline بعد از split)")


def ch01_bayes_area():
    """Chapter 1: 3Blue1Brown-style 'shrinking the universe' area diagram for the 5,574 SMS example."""
    b = [text(W / 2, 30, "شهود هندسی قضیه‌ی Bayes: کوچک‌کردن دنیا پس از دیدن کلمه‌ی «free»", 16.5, INK, "bold")]
    # Counts of the chapter's SMS example (5,574 messages); the identities below keep the drawing consistent.
    total, spam, free, spam_free = 5574, 747, 265, 199
    ham, ham_free = total - spam, free - spam_free
    assert (ham, ham_free, spam - spam_free, ham - ham_free) == (4827, 66, 548, 4761)
    assert round(100 * spam_free / free, 1) == 75.1 and round(100 * ham_free / free, 1) == 24.9
    # Full population rectangle on the right (RTL start)
    rx, ry, rw, rh = 410, 74, 300, 190
    b.append(text(rx + rw / 2, 60, "1. کل دنیا: 5,574 پیامک", 13.5, INK, "bold"))
    # Top strip: spam (747 = 13.4%, drawn slightly taller at 54px for readability)
    sh = 56
    # Within spam: 199/747 = 26.6% have "free"
    sw_free = round(rw * (199 / 747))
    b.append(f'<rect x="{rx}" y="{ry}" width="{sw_free}" height="{sh}" fill="{ORANGE}" opacity="0.88" stroke="#fff" stroke-width="1.5"/>')
    b.append(text(rx + sw_free / 2, ry + 24, "199", 13, "#fff", "bold", ltr=True))
    b.append(text(rx + sw_free / 2, ry + 42, "spam + free", 10.5, "#fff", ltr=True))
    b.append(f'<rect x="{rx + sw_free}" y="{ry}" width="{rw - sw_free}" height="{sh}" fill="#fdeee9" stroke="#fff" stroke-width="1.5"/>')
    b.append(text(rx + sw_free + (rw - sw_free) / 2, ry + 33, "548 spam بدون free", 12, ORANGE))
    # Bottom block: ham (4,827 = 86.6%)
    hh = rh - sh
    # Within ham: 66/4827 = 1.4% (drawn at 32px min width so label fits)
    hw_free = 44
    b.append(f'<rect x="{rx}" y="{ry + sh}" width="{hw_free}" height="{hh}" fill="#f59e0b" opacity="0.78" stroke="#fff" stroke-width="1.5"/>')
    b.append(text(rx + hw_free / 2, ry + sh + hh / 2 + 4, "66", 12.5, "#fff", "bold", ltr=True))
    b.append(f'<rect x="{rx + hw_free}" y="{ry + sh}" width="{rw - hw_free}" height="{hh}" fill="{TEAL_BG}" stroke="#fff" stroke-width="1.5"/>')
    b.append(text(rx + hw_free + (rw - hw_free) / 2, ry + sh + hh / 2 + 4, "4,761 ham بدون free", 13, TEAL, "bold"))
    b.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="none" stroke="{GREY}" stroke-width="1.4"/>')

    # Arrow right -> left: shrink universe to only the 265 "free" messages
    b.append(arrow(rx - 10, ry + rh / 2, 290, ry + rh / 2, ORANGE))
    b.append(text(345, ry + rh / 2 - 14, "«free» دیده شد", 12, ORANGE, "bold"))
    b.append(text(345, ry + rh / 2 + 18, "بقیه را دور بریز!", 11.5, GREY))

    # Shrunk universe on the left: 265 messages (199 spam vs 66 ham)
    lx, lw = 48, 224
    b.append(text(lx + lw / 2, 60, "2. دنیای جدید: فقط 265 پیامک با free", 13.5, ORANGE, "bold"))
    h_spam = round(rh * (199 / 265))
    h_ham = rh - h_spam
    b.append(f'<rect x="{lx}" y="{ry}" width="{lw}" height="{h_spam}" fill="{ORANGE}" opacity="0.90" stroke="#fff" stroke-width="1.5"/>')
    b.append(text(lx + lw / 2, ry + h_spam / 2 - 6, "199 پیامک spam", 14, "#fff", "bold"))
    b.append(text(lx + lw / 2, ry + h_spam / 2 + 16, "199 / 265 = 75.1%", 13, "#fff", "bold", ltr=True))
    b.append(f'<rect x="{lx}" y="{ry + h_spam}" width="{lw}" height="{h_ham}" fill="#f59e0b" opacity="0.82" stroke="#fff" stroke-width="1.5"/>')
    b.append(text(lx + lw / 2, ry + h_spam + h_ham / 2 + 5, "66 ham (24.9%)", 12, "#fff", "bold", ltr=True))
    b.append(f'<rect x="{lx}" y="{ry}" width="{lw}" height="{rh}" fill="none" stroke="{ORANGE}" stroke-width="1.6"/>')

    b.append(text(W / 2, ry + rh + 32, "Bayes چیزی جز نسبت مساحت نیست: از میان همه‌ی پیامک‌های دارای «free»، چه کسری واقعاً spam هستند؟", 13, GREY))
    svg("ch01_bayes_area.svg", ry + rh + 54, b, "شهود هندسی قضیه‌ی Bayes با کوچک‌کردن فضا روی 5574 پیامک")


def ch03_inverted_index():
    """Chapter 3: Inverted-index blocking diagram (records -> keys -> buckets -> candidate pairs)."""
    b = [text(W / 2, 30, "بلوک‌بندی با Inverted Index: چطور از میلیون‌ها مقایسه‌ی بیهوده فرار کنیم؟", 16.5, INK, "bold")]
    # Right column: 3 records
    rx, rw = 515, 210
    b.append(text(rx + rw / 2, 62, "1. رکوردهای ورودی", 13.5, INK, "bold"))
    b.append(box(rx, 76, rw, 46, "A1: Sony PS-LX350H", "کد مدل: pslx350h", TEAL_BG, TEAL))
    b.append(box(rx, 134, rw, 46, "B7: Turntable PSLX350H", "کد مدل: pslx350h", TEAL_BG, TEAL))
    b.append(box(rx, 192, rw, 46, "B9: Samsung LN-52A650", "کد مدل: ln52a650", "#f3f4f6", GREY))
    # Middle column: inverted index buckets
    mx, mw = 265, 200
    b.append(text(mx + mw / 2, 62, "2. سطل‌های Inverted Index", 13.5, ORANGE, "bold"))
    b.append(box(mx, 96, mw, 54, "pslx350h", "[A1, B7]", ORANGE_BG, ORANGE, sub_ltr=True))
    b.append(box(mx, 178, mw, 54, "ln52a650", "[B9]", "#f3f4f6", GREY, sub_ltr=True))
    # Arrows records -> buckets
    b.append(arrow(rx, 99, mx + mw + 2, 118, TEAL))
    b.append(arrow(rx, 157, mx + mw + 2, 130, TEAL))
    b.append(arrow(rx, 215, mx + mw + 2, 205, GREY))
    # Left column: candidate pairs
    lx, lw = 35, 180
    b.append(text(lx + lw / 2, 62, "3. جفت‌های کاندید", 13.5, TEAL, "bold"))
    b.append(box(lx, 96, lw, 54, "فقط جفت (A1, B7)", "امتیازدهی دقیق اجرا می‌شود", TEAL_BG, TEAL))
    b.append(box(lx, 178, lw, 54, "B9 با A1 مقایسه نمی‌شود!", "صرفه‌جویی بزرگ در زمان", "#ffffff", GREY))
    b.append(arrow(mx, 123, lx + lw + 2, 123, ORANGE))
    b.append(text(W / 2, 272, "در پایتون با defaultdict(list) هر کلید به فهرست رکوردهای خودش نگاشت می‌شود؛ مقایسه فقط درون هر سطل انجام می‌گیرد.", 12.5, GREY))
    svg("ch03_inverted_index.svg", 294, b, "نحوه‌ی کار بلوک‌بندی با Inverted Index برای کاهش جفت‌های کاندید")


def ch09_shadow_deploy():
    """Chapter 9: Shadow deployment architecture diagram."""
    b = [text(W / 2, 30, "استقرار سایه‌ای (Shadow Deployment): آزمون مدل تازه بدون ریسک برای کاربر", 16.5, INK, "bold")]
    # Incoming request (top center)
    b.append(box(270, 52, 220, 44, "درخواست واقعی کاربر", "POST /predict", "#f3f4f6", INK, sub_ltr=True))
    # Split arrows
    b.append(arrow(430, 96, 545, 134, TEAL, "مسیر اصلی", 36))
    b.append(arrow(330, 96, 215, 134, ORANGE, "کپی ناهمگام", -42))
    # Right: Champion
    b.append(box(430, 136, 265, 58, "مدل فعلی (Champion)", "پاسخ سریع و قطعی به کاربر برمی‌گردد", TEAL_BG, TEAL))
    b.append(arrow(562, 194, 562, 228, TEAL))
    b.append(box(430, 230, 265, 48, "پاسخ نهایی به کاربر", "کاربر فقط نتیجه‌ی Champion را می‌بیند", "#e6f4f1", TEAL))
    # Left: Challenger (Shadow)
    b.append(box(65, 136, 285, 58, "مدل جدید (Challenger / Shadow)", "با timeout؛ خطایش کاربر را متوقف نمی‌کند", ORANGE_BG, ORANGE))
    b.append(arrow(207, 194, 207, 228, ORANGE))
    b.append(box(65, 230, 285, 48, "ثبت در لاگ (Append-only Log)", "مقایسه‌ی اختلاف‌ها پس از رسیدن برچسب واقعی", "#fff7e6", "#d97706"))
    b.append(text(W / 2, 310, "وقتی دو مدل روی ترافیک واقعی با هم اختلاف داشتند، همان نمونه‌ها بهترین محل برای تصمیم‌گیری درباره‌ی promotion هستند.", 12.5, GREY))
    svg("ch09_shadow_deploy.svg", 332, b, "معماری استقرار سایه‌ای (Shadow Deployment) برای آزمون ایمن مدل جدید")


def ch00_ladder():
    """Chapter 0: the decision ladder, five rungs from "no model" to "bigger model" (the table of section 2)."""
    b = [text(W / 2, 32, "نردبان تصمیم: از پایین شروع کن، فقط با اندازه‌گیری بالا برو", 17.5, INK, "bold")]
    rungs = [("1. بدون مدل (خط پایه‌ی ثابت)", "همیشه یک جواب ثابت: رایج‌ترین برچسب یا میانه", "فصل 1", "#f3f4f6", GREY),
             ("2. قاعده‌ی دستی", "چند شرط ساده، مثلاً «افتضاح» یعنی منفی", "فصل صفر و 2", TEAL_BG, TEAL),
             ("3. آمار مقاوم", "میانه، MAD و صدک‌ها؛ با چند عدد پرت خراب نمی‌شود", "فصل 4 و 7", TEAL_BG, TEAL),
             ("4. مدل سبک", "مدل کوچک که از داده یاد می‌گیرد: مدل خطی، ETS", "فصل 2 و 5", "#eef2ff", "#4f46e5"),
             ("5. مدل بزرگ‌تر", "gradient boosting، embedding، ترنسفورمر", "فصل 11", ORANGE_BG, ORANGE)]
    bw, bh, gap = 420, 60, 14
    y_top = 58
    n = len(rungs)
    for i, (t, sub, chap, fill, stroke) in enumerate(rungs):
        # rung 1 is the lowest box; each higher rung steps to the left (RTL: forward)
        y = y_top + (n - 1 - i) * (bh + gap)
        x = 250 - 22 * i
        b.append(box(x, y, bw, bh, t, sub, fill, stroke))
        b.append(text(x - 14, y + bh / 2 + 5, chap, 13, GREY, anchor="end"))
    # rising-cost arrow on the right
    ya, yb = y_top + (n - 1) * (bh + gap) + bh, y_top
    b.append(arrow(738, ya, 738, yb, ORANGE))
    ym = (ya + yb) / 2
    b.append(f'<g transform="rotate(-90 720 {ym})">' + text(720, ym, "پیچیدگی، هزینه و نگهداری بیشتر", 13, ORANGE, "bold") + "</g>")
    y_end = y_top + n * (bh + gap)
    b.append(text(W / 2, y_end + 8, "هر پله باید روی همان test و با همان معیار از پله‌ی پایینش بهتر باشد؛ وگرنه ساده‌تر برنده است.", 13, GREY))
    svg("ch00_ladder.svg", y_end + 30, b, "نردبان تصمیم: پنج پله از بدون مدل تا مدل بزرگ‌تر")


def ch04_eval_split():
    """Chapter 4: the time split of the evaluation design (fit 43824 h, calibration 8760 h, test 26304 h) and the injected anomalies."""
    fit_h, cal_h, test_h = 43824, 8760, 26304
    assert [round(v / 8766) for v in (fit_h, cal_h, test_h)] == [5, 1, 3]  # 5, 1 and 3 years of hourly rows, as the chapter says
    total = fit_h + cal_h + test_h
    b = [text(W / 2, 32, "طراحی ارزیابی ناهنجاری: سه بخش به ترتیب زمان", 17.5, INK, "bold")]
    x0, bw, y, h = 40, W - 80, 62, 84
    right = x0 + bw
    share = {"fit": 0.40, "calibration": 0.28, "test": 0.32}  # widths made roomy for the labels, not to scale
    parts = [("fit", f"{fit_h} ساعت (5 سال)", "median و MAD هر سطل فقط از اینجا", TEAL_BG, TEAL, fit_h),
             ("calibration", f"{cal_h} ساعت (1 سال)", "انتخاب آستانه", "#eef2ff", "#4f46e5", cal_h),
             ("test", f"{test_h} ساعت (3 سال)", "امتیاز نهایی، دست‌نخورده", ORANGE_BG, ORANGE, test_h)]
    seg = {}
    for title, hrs, role, fill, stroke, v in parts:
        w = bw * share[title]
        seg[title] = (right - w, w)
        b.append(f'<rect x="{right - w + 2}" y="{y}" width="{w - 4}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        b.append(text(right - w / 2, y + 26, title, 15, INK, "bold", ltr=True))
        b.append(text(right - w / 2, y + 48, hrs, 12.5, INK))
        b.append(text(right - w / 2, y + 68, role, 11.5, GREY))
        right -= w
    # injected anomalies: a few markers inside the test part, at least 72 hours apart (positions are illustrative)
    tx, tw = seg["test"]
    for f in (0.12, 0.31, 0.52, 0.7, 0.88):
        px = tx + tw * f
        b.append(f'<path d="M{px - 6},{y + h + 22} L{px + 6},{y + h + 22} L{px},{y + h + 6} z" fill="{ORANGE}"/>')
    b.append(text(x0, y + h + 44, "تزریق: 40 ناهنجاری از هر نوع، دست‌کم 72 ساعت از هم دور", 12.5, ORANGE, "bold", anchor="start"))
    b.append(text(x0, y + h + 64, "(جای مثلث‌ها و عرض بخش‌ها نمونه است، متناسب با ساعت نیست)", 11.5, GREY, anchor="start"))
    ya = y + h + 96
    b.append(f'<line x1="{x0 + bw}" y1="{ya}" x2="{x0 + 6}" y2="{ya}" stroke="{GREY}" stroke-width="1.8" marker-end="url(#ah)"/>')
    b.append(text(x0 + bw, ya + 22, "گذشته", 13, GREY, anchor="end"))
    b.append(text(x0, ya + 22, "آینده", 13, GREY, anchor="start"))
    b.append(text(W / 2, ya + 22, "recall از ناهنجاری‌های تزریق‌شده، false alert از alertهای test دست‌نخورده", 13, GREY))
    svg("ch04_eval_split.svg", ya + 46, b, "تقسیم زمانی fit و calibration و test و ناهنجاری‌های تزریق‌شده در test")


def ch10_data_roles():
    """Chapter 10: how the capstone data is cleaned and split, and which part fits the model, the calibrator, tau, and the report."""
    # every count below is a number printed by the chapter's own run
    tr_raw, tr_empty, tr_dup = 28602, 32, 393
    te_raw, te_empty, te_leak = 2315, 1, 654
    te_clean = te_raw - te_empty
    tr_clean = tr_raw - tr_empty
    tr_final = tr_clean - tr_dup
    fit, val = 22576, 5601
    assert tr_clean == 28570 and tr_final == 28177 and fit + val == tr_final and te_clean - te_leak == 1660 and te_clean == 2314
    b = [text(W / 2, 32, "هر بخش داده چه نقشی دارد (فصل 10)", 18, INK, "bold")]
    x, w, h, gap = 400, 330, 52, 22
    steps = [("train خام", f"{tr_raw} نظر"),
             ("بعد از حذف نظر خالی", f"{tr_clean} نظر"),
             ("بعد از حذف تکراری‌ها", f"{tr_final} نظر")]
    body, y_end = chain(x, 56, w, h, gap, steps)
    b += body
    ys = y_end + 36
    # hash split into fit and val
    b.append(arrow(x + w * 0.72, y_end, x + w * 0.72 - 10, ys - 2))
    b.append(arrow(x + w * 0.28, y_end, x + w * 0.28 + 10, ys - 2))
    b.append(box(x + w * 0.5 + 6, ys, 150, 62, "fit", f"{fit} نظر", TEAL_BG, TEAL))
    b.append(box(x - 8, ys, 150, 62, "val", f"{val} نظر", "#eef2ff", "#4f46e5"))
    b.append(text(x + w * 0.5 + 81, ys + 82, "آموزش مدل", 12.5, GREY))
    b.append(text(x + w * 0.5 + 81, ys + 100, "انتخاب C با log-loss", 12.5, GREY))
    # val halves
    yh = ys + 130
    cx = x + 67  # centre of the val box
    b.append(arrow(cx, ys + 62, cx + 80, yh - 4))
    b.append(arrow(cx, ys + 62, cx - 80, yh - 4))
    b.append(box(cx + 5, yh, 150, 62, "نیمه‌ی A", "calibrator", "#eef2ff", "#4f46e5"))
    b.append(box(cx - 155, yh, 150, 62, "نیمه‌ی B", "آستانه‌ی tau", ORANGE_BG, ORANGE))
    b.append(text(cx, yh + 86, "calibrator و tau از یک داده نیستند", 12.5, GREY))
    # test column on the left
    lx, lw = 40, 290
    b.append(box(lx, 56, lw, h, "test خام", f"{te_raw} نظر"))
    b.append(arrow(lx + lw / 2, 56 + h, lx + lw / 2, 56 + h + gap - 2))
    b.append(box(lx, 56 + h + gap, lw, h, f"حذف {te_leak} نظر مشترک با train", f"از {te_clean} نظر (پس از حذف {te_empty} نظر خالی)", ORANGE_BG, ORANGE))
    b.append(arrow(lx + lw / 2, 56 + 2 * h + gap, lx + lw / 2, 56 + 2 * h + 2 * gap - 2))
    b.append(box(lx, 56 + 2 * (h + gap), lw, h + 6, "benchmark منجمد", f"{te_clean - te_leak} نظر، فقط یک بار در گزارش نهایی", "#fff7e6", "#d97706"))
    svg("ch10_data_roles.svg", yh + 118, b, "پاک‌سازی و تقسیم داده‌ی فصل 10 و نقش هر بخش: fit، val نیمه‌ی A و B، و test منجمد")


def ch00a_groupby_join():
    """Chapter 00a: groupby (split, summarize, glue) and join left vs inner, on the small tables of the chapter."""
    import pandas as pd

    orders = pd.DataFrame({"id": [1, 2, 3, 4, 5], "city": ["Tehran", "Tehran", "Shiraz", "Tehran", "Shiraz"], "amount": [100, 300, 50, 200, 150]})
    g = orders.groupby("city").agg(n=("amount", "size"), median=("amount", "median"), total=("amount", "sum")).reset_index()
    assert g.values.tolist() == [["Shiraz", 2, 100.0, 200], ["Tehran", 3, 200.0, 600]]  # the chapter's table
    o2 = pd.DataFrame({"id": [1, 2, 3, 6], "city": ["Tehran", "Shiraz", "Tabriz", "Tehran"]})
    reg = pd.DataFrame({"city": ["Tehran", "Shiraz"], "region": ["north", "south"]})
    left, inner = o2.merge(reg, on="city", how="left"), o2.merge(reg, on="city", how="inner")
    assert len(left) == 4 and left.region.isna().sum() == 1 and len(inner) == 3

    b = [text(W / 2, 30, "groupby و join روی جدول‌های کوچک فصل", 18, INK, "bold")]
    rh = 26

    def table(xl, y, cols, rows, widths, fills=None, nan_cells=()):
        """Draw a code-style table (columns left to right like pandas prints it); cell texts are LTR."""
        out = []
        for r, row in enumerate([cols] + rows):
            x = xl
            for c, val in enumerate(row):
                wd = widths[c]
                head = r == 0
                fill = "#e5e7eb" if head else (fills[r - 1] if fills else "#ffffff")
                if (r - 1, c) in nan_cells:
                    fill = ORANGE_BG
                out.append(f'<rect x="{x}" y="{y + r * rh}" width="{wd}" height="{rh}" fill="{fill}" stroke="{GREY}" stroke-width="1"/>')
                out.append(text(x + wd / 2, y + r * rh + 18, str(val), 12.5, INK, "bold" if head else "normal", ltr=True))
                x += wd
        return out

    # groupby: source on the right, result on the left
    y1 = 70
    b.append(text(605, y1 - 12, "جدول سفارش‌ها (orders)", 13.5, TEAL, "bold"))
    fills = [TEAL_BG if c == "Tehran" else ORANGE_BG for c in orders.city]
    b += table(490, y1, ["id", "city", "amount"], orders.values.tolist(), [50, 90, 90], fills)
    b.append(arrow(478, y1 + 3 * rh, 438, y1 + 3 * rh, GREY))
    b.append(text(458, y1 + 3 * rh - 12, "groupby", 12.5, GREY, "bold", ltr=True))
    b.append(text(290, y1 - 12, "نتیجه: هر گروه یک ردیف", 13.5, TEAL, "bold"))
    b += table(150, y1 + rh, ["city", "n", "median", "total"],
               [[r[0], r[1], int(r[2]), r[3]] for r in g.values.tolist()], [80, 50, 80, 70], [ORANGE_BG, TEAL_BG])
    b.append(text(290, y1 + 4 * rh + 24, "ردیف‌های 3 و 5 در گروه Shiraz", 12, GREY))
    b.append(text(290, y1 + 4 * rh + 44, "ردیف‌های 1 و 2 و 4 در گروه Tehran", 12, GREY))
    b.append(f'<line x1="40" y1="{y1 + 6 * rh + 8}" x2="{W - 40}" y2="{y1 + 6 * rh + 8}" stroke="#e5e7eb" stroke-width="1.4"/>')

    # join: inputs on the right, the two results on the left
    y2 = y1 + 6 * rh + 52
    b.append(text(600, y2 - 14, "دو جدول ورودی: orders و regions", 13.5, TEAL, "bold"))
    b += table(500, y2, ["id", "city"], o2.values.tolist(), [50, 100], [TEAL_BG, ORANGE_BG, "#f3f4f6", TEAL_BG])
    b += table(500, y2 + 5 * rh + 20, ["city", "region"], reg.values.tolist(), [100, 90], [TEAL_BG, ORANGE_BG])
    b.append(text(575, y2 + 5 * rh + 20 + 3 * rh + 18, "Tabriz در regions نیست", 12, GREY))
    b.append(arrow(488, y2 + 2 * rh, 448, y2 + 2 * rh, GREY))
    b.append(text(468, y2 + 2 * rh - 12, "merge", 12.5, GREY, "bold", ltr=True))
    lrows = [[int(r.id), r.city, "NaN" if pd.isna(r.region) else r.region] for r in left.itertuples()]
    b.append(text(290, y2 - 14, "left join: هر 4 سفارش می‌ماند", 13, TEAL, "bold"))
    b += table(150, y2, ["id", "city", "region"], lrows, [50, 90, 90], [TEAL_BG, ORANGE_BG, "#f3f4f6", TEAL_BG], nan_cells={(2, 2)})
    irows = [[int(r.id), r.city, r.region] for r in inner.itertuples()]
    y3 = y2 + 5 * rh + 36
    b.append(text(290, y3 - 10, "inner join: سفارش 3 بی‌صدا حذف می‌شود", 13, ORANGE, "bold"))
    b += table(150, y3, ["id", "city", "region"], irows, [50, 90, 90], [TEAL_BG, ORANGE_BG, TEAL_BG])
    b.append(text(W / 2, y3 + 4 * rh + 30, "تعداد ردیف‌ها بعد از join را بسنج: نتیجه‌ی left چهار ردیف است و نتیجه‌ی inner سه ردیف", 13, GREY))
    svg("ch00a_groupby_join.svg", y3 + 4 * rh + 50, b, "groupby روی پنج سفارش و join از نوع left و inner روی دو جدول کوچک")


def ch01_vocabulary_anatomy():
    """Chapter 1: one SMS row -> feature columns (vocabulary words) -> model (learned parameters) -> prediction vs label.
    Hyperparameters sit outside the model. All values are toy (made up)."""
    row = {"free": 1, "win": 1, "prize": 1, "now": 1, "call": 0}
    w = {"free": 2.1, "win": 1.4, "prize": 1.8, "now": 0.6, "call": 0.9}
    bias = -3.0
    z = bias + sum(w[k] * row[k] for k in row)
    p = 1 / (1 + 2.718281828459045 ** (-z))
    assert round(z, 1) == 2.9 and round(p, 2) == 0.95  # the toy numbers shown below
    b = [text(W / 2, 30, "از یک پیامک تا پیش‌بینی: پارامتر و hyperparameter", 18, INK, "bold"),
         text(W / 2, 52, "نمونه‌ی ساختگی: همه‌ی عددها برای نشان دادن ساختار ساخته شده‌اند", 13, ORANGE, "bold")]
    # (1) the SMS text and its row of feature columns
    b.append(box(480, 76, 250, 62, "یک پیامک (یک ردیف)", "WIN a FREE prize now", TEAL_BG, TEAL, sub_ltr=True))
    b.append(arrow(478, 107, 442, 107))
    cols = list(row)
    cw, x0, y0, rh = 56, 150, 76, 28
    b.append(text(x0 + cw * 2.5, y0 - 6, "ستون‌های ویژگی: هر ستون یک کلمه‌ی vocabulary است", 13, GREY))
    for i, k in enumerate(cols):
        x = x0 + i * cw
        b.append(f'<rect x="{x}" y="{y0}" width="{cw}" height="{rh}" fill="#e5e7eb" stroke="{GREY}"/>')
        b.append(text(x + cw / 2, y0 + 19, k, 13, INK, "bold", ltr=True))
        on = row[k] > 0
        b.append(f'<rect x="{x}" y="{y0 + rh}" width="{cw}" height="{rh}" fill="{TEAL_BG if on else "#ffffff"}" stroke="{GREY}"/>')
        b.append(text(x + cw / 2, y0 + rh + 19, str(row[k]), 13, INK, ltr=True))
    b.append(text(x0 + cw * 2.5, y0 + 2 * rh + 20, "مقدار هر ستون: تعداد آن کلمه در پیامک", 12.5, GREY))
    # (2) the model box with its parameters
    my, mh, mx, mw = 210, 142, 232, 312
    b.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="12" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="2.4"/>')
    b.append(text(mx + mw / 2, my + 24, "مدل (logistic regression)", 15, INK, "bold"))
    b.append(text(mx + mw / 2, my + 46, "پارامترها: وزن‌های یادگرفته‌شده", 13, TEAL, "bold"))
    for i, k in enumerate(cols):
        b.append(text(mx + 56 + (i % 3) * 100, my + 72 + (i // 3) * 22, f"w_{k} = {w[k]:+.1f}", 12.5, INK, ltr=True))
    b.append(text(mx + mw / 2, my + 120, f"bias b = {bias:+.1f}", 12.5, INK, ltr=True))
    b.append(f'<path d="M{x0 + cw * 2.5},{y0 + 2 * rh + 28} V{my - 2}" fill="none" stroke="{GREY}" stroke-width="1.8" marker-end="url(#ah)"/>')
    # hyperparameters: outside the box, set by us
    b.append(box(576, 196, 154, 56, "regularization", "C = 10 (بزرگ‌تر = ضعیف‌تر)", ORANGE_BG, ORANGE, sub_ltr=True))
    b.append(box(576, 268, 154, 56, "اندازه‌ی n-gram", "ngram_range = (1, 2)", ORANGE_BG, ORANGE, sub_ltr=True))
    b.append(text(653, 346, "hyperparameter", 13, ORANGE, "bold"))
    b.append(text(653, 364, "را ما از قبل تعیین می‌کنیم", 12.5, ORANGE))
    b.append(arrow(574, 224, 546, 250, ORANGE))
    b.append(arrow(574, 296, 546, 296, ORANGE))
    # (3) prediction and label
    b.append(arrow(230, my + 71, 194, my + 71, TEAL))
    b.append(box(30, my, 162, 62, "پیش‌بینی مدل", f"P(spam) = {p:.2f}", TEAL_BG, TEAL, sub_ltr=True))
    b.append(box(30, my + 82, 162, 62, "برچسب واقعی", "spam", ORANGE_BG, ORANGE, sub_ltr=True))
    b.append(text(111, my + 166, "مقایسه‌ی این دو", 12.5, GREY))
    b.append(text(111, my + 184, "وزن‌ها را اصلاح می‌کند", 12.5, GREY))
    # (4) the three data parts
    ys = 430
    b.append(text(W / 2, ys - 10, "هر بخش از داده برای یک کار است", 15, INK, "bold"))
    right = 730
    for title, sub, frac, fill, stroke in [("train", "پارامترها اینجا یاد گرفته می‌شوند", 0.5, TEAL_BG, TEAL),
                                           ("validation", "C و n-gram اینجا انتخاب می‌شوند", 0.3, "#eef2ff", "#4f46e5"),
                                           ("test", "فقط یک بار", 0.2, ORANGE_BG, ORANGE)]:
        wd = 690 * frac
        b.append(box(right - wd, ys, wd - 4, 62, title, sub, fill, stroke))
        right -= wd
    b.append(text(W / 2, ys + 92, "پارامتر را داده تعیین می‌کند؛ hyperparameter را ما، با سنجیدن روی validation.", 13, GREY))
    svg("ch01_vocabulary_anatomy.svg", ys + 112, b, "یک پیامک، ستون‌های ویژگی، مدل با پارامترهای یادگرفته‌شده، پیش‌بینی و برچسب؛ hyperparameterها بیرون مدل‌اند")


def ch02_split_overlap():
    """Chapter 2, section 5: the official split of the Digikala/SnappFood comments overlaps; our own pool does not."""
    import pandas as pd
    from sklearn.model_selection import train_test_split

    from ch02_common import SEED, load_dksf, normalize_fa

    tr, te = load_dksf()
    ntr, nte = tr.text.map(normalize_fa), te.text.map(normalize_fa)
    shared = set(ntr) & set(nte)
    n_shared_rows = int(nte.isin(set(ntr)).sum())
    pool = pd.concat([tr, te], ignore_index=True)
    pool["norm"] = pool.text.map(normalize_fa)
    lab_tr, lab_te = (d.groupby("norm").label.agg(set) for d in (pool.iloc[:len(tr)], pool.iloc[len(tr):]))
    clash = sum(len(lab_tr[t] | lab_te[t]) > 1 for t in shared)  # shared texts whose labels disagree
    conflicting = pool.groupby("norm").label.nunique().loc[lambda s: s > 1].index
    clean = pool[~pool.norm.isin(conflicting)].drop_duplicates("norm").reset_index(drop=True)
    rest, test = train_test_split(clean, test_size=0.2, stratify=clean.label, random_state=SEED)
    train, val = train_test_split(rest, test_size=0.25, stratify=rest.label, random_state=SEED)
    after = [(len(train), len(val), len(test)), len(set(train.norm) & set(test.norm)), len(set(train.norm) & set(val.norm)),
             len(set(val.norm) & set(test.norm))]
    assert (len(tr), len(te), n_shared_rows, len(shared), clash) == (28602, 2315, 653, 636, 14)  # chapter 2, section 5
    assert (len(pool), len(conflicting), len(clean)) == (30917, 59, 29887) and after == [(17931, 5978, 5978), 0, 0, 0]

    b = [text(W / 2, 32, "هم‌پوشانی train و test، قبل و بعد از ادغام، normalize و حذف تکراری", 18, INK, "bold")]
    # before: official split (bar widths proportional to the row counts)
    b.append(text(W - 30, 70, "قبل: split رسمی", 15, TEAL, "bold", anchor="end"))
    scale = 470 / len(tr)
    x_right, y = 730, 84
    wt, we = len(tr) * scale, len(te) * scale
    b.append(box(x_right - wt, y, wt, 54, "train", f"{len(tr):,} نظر", TEAL_BG, TEAL))
    gap_x = x_right - wt - 20 - we * 4.0  # the test bar is drawn 4x wider so its 653 part is readable
    wd_te = we * 4.0
    b.append(f'<rect x="{gap_x}" y="{y}" width="{wd_te}" height="54" rx="8" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="1.6"/>')
    ov = wd_te * n_shared_rows / len(te)
    b.append(f'<rect x="{gap_x + wd_te - ov}" y="{y}" width="{ov}" height="54" rx="8" fill="{ORANGE}" opacity="0.85"/>')
    b.append(text(gap_x + wd_te / 2, y + 22, "test", 15, INK, "bold"))
    b.append(text(gap_x + wd_te / 2, y + 42, f"{len(te):,} نظر", 12, GREY))
    b.append(text(W / 2, y + 74, "(نوار test برای خوانایی 4 برابر درشت‌تر کشیده شده است)", 12, GREY))
    b.append(text(W / 2, y + 98, f"{n_shared_rows} از {len(te):,} نظر test (حدود {100 * n_shared_rows / len(te):.0f}٪) عیناً در train هم هست؛ این‌ها {len(shared)} متن متمایزند.", 13.5, ORANGE, "bold"))
    b.append(text(W / 2, y + 122, f"در {clash} متنِ مشترک، برچسب ثبت‌شده یکسان نیست: همان متن با بیش از یک برچسب آمده است (بیشترشان درون یک بخش).", 13.5, ORANGE, "bold"))
    # the cleaning steps
    ys = y + 160
    steps = [("ادغام", "train و test با هم", f"{len(pool):,} ردیف"),
             ("normalize", "همان normalize_fa روی همه", "متن‌ها هم‌شکل می‌شوند"),
             ("حذف متناقض", f"{len(conflicting)} متن با چند برچسب حذف", "بعد حذف تکراری"),
             ("نتیجه", "هر متن فقط یک بار", f"{len(clean):,} ردیف")]
    sw, sg = 160, 16
    x = 730
    for i, (t1, t2, t3) in enumerate(steps):
        b.append(box(x - sw, ys, sw, 78, t1, t2, "#f3f4f6" if i < 3 else TEAL_BG, GREY if i < 3 else TEAL))
        b.append(text(x - sw / 2, ys + 94, t3, 12.5, GREY, ltr=False))
        if i < 3:
            b.append(arrow(x - sw - 1, ys + 39, x - sw - sg + 3, ys + 39))
        x -= sw + sg
    # after: our own stratified 60/20/20 split
    ya = ys + 134
    b.append(text(W - 30, ya, "بعد: split خودمان (stratified، 60/20/20)", 15, TEAL, "bold", anchor="end"))
    parts = [("train", after[0][0], TEAL_BG, TEAL), ("validation", after[0][1], "#eef2ff", "#4f46e5"), ("test", after[0][2], ORANGE_BG, ORANGE)]
    x = 730
    total = sum(p[1] for p in parts)
    for t1, n, fill, stroke in parts:
        wd = 690 * n / total
        b.append(box(x - wd, ya + 14, wd - 4, 54, t1, f"{n:,} نظر", fill, stroke))
        x -= wd
    b.append(text(W / 2, ya + 96, "متن مشترک بین هر دو بخشِ دلخواه: 0؛ برچسب متناقض: 0", 13.5, TEAL, "bold"))
    b.append(text(W / 2, ya + 120, "پس نمره‌ی test دیگر از حفظ‌کردن متن‌های دیده‌شده خوش‌بین نمی‌شود.", 13, GREY))
    svg("ch02_split_overlap.svg", ya + 142, b, "قبل از پاکسازی 653 نظر test در train هم هست؛ بعد از ادغام، normalize و حذف تکراری هم‌پوشانی صفر است")


def ch03_pair_precision_recall():
    """Chapter 3 (and 1): 100 suggested pairs, 120 true pairs, 90 in common; and why F1 is not the plain mean."""
    import math

    sug, true, both = 100, 120, 90
    p, r = both / sug, both / true
    f1 = 2 * p * r / (p + r)
    assert (round(p, 2), round(r, 2), round(f1, 2)) == (0.9, 0.75, 0.82)  # the example of chapter 3, section 3
    p2, r2 = 1.0, 0.01
    mean2, f2 = (p2 + r2) / 2, 2 * p2 * r2 / (p2 + r2)
    assert round(mean2, 3) == 0.505 and round(f2, 4) == 0.0198  # chapter 3, section 3 and chapter 1

    k = 7.0  # circle area proportional to the pair counts: area = pi * r**2 with r = k * sqrt(n)
    ra, rb = k * math.sqrt(sug), k * math.sqrt(true)

    def lens(d):  # intersection area of two circles with centers d apart
        if d >= ra + rb:
            return 0.0
        if d <= abs(ra - rb):
            return math.pi * min(ra, rb) ** 2
        a1 = math.acos((d * d + ra * ra - rb * rb) / (2 * d * ra))
        a2 = math.acos((d * d + rb * rb - ra * ra) / (2 * d * rb))
        return ra * ra * a1 + rb * rb * a2 - 0.5 * math.sqrt((-d + ra + rb) * (d + ra - rb) * (d - ra + rb) * (d + ra + rb))

    target = math.pi * k * k * both
    lo, hi = abs(ra - rb), ra + rb
    for _ in range(60):  # bisection: the overlap area must stand for 90 pairs
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if lens(mid) > target else (lo, mid)
    d = (lo + hi) / 2
    assert abs(lens(d) - target) < 1.0
    cy, cx_true = 190, 300
    cx_sug = cx_true - d  # suggested circle slightly to the left (Venn drawn left to right as math figures are)
    b = [text(W / 2, 32, "precision و recall روی جفت‌های یک fuzzy matching", 18, INK, "bold")]
    b.append(f'<circle cx="{cx_sug}" cy="{cy}" r="{ra}" fill="{TEAL}" fill-opacity="0.22" stroke="{TEAL}" stroke-width="2"/>')
    b.append(f'<circle cx="{cx_true}" cy="{cy}" r="{rb}" fill="{ORANGE}" fill-opacity="0.2" stroke="{ORANGE}" stroke-width="2"/>')
    b.append(text(cx_sug - 40, cy - rb - 12, f"پیشنهاد سیستم: {sug} جفت", 14, TEAL, "bold", anchor="end"))
    b.append(text(cx_true + 40, cy - rb - 12, f"جفت‌های درست: {true} جفت", 14, ORANGE, "bold", anchor="start"))
    b.append(text((cx_sug + ra + cx_true - rb) / 2, cy + 5, f"{both}", 22, INK, "bold", ltr=True))
    b.append(text((cx_sug + ra + cx_true - rb) / 2, cy + 26, "مشترک", 12.5, GREY))
    only_s, only_t = sug - both, true - both
    ls, rs = cx_sug - ra, cx_true + rb  # outer edges of the two circles
    b.append(f'<line x1="{ls + 10}" y1="{cy}" x2="{ls - 30}" y2="{cy - 40}" stroke="{TEAL}" stroke-width="1.4"/>')
    b.append(text(ls - 34, cy - 56, f"فقط پیشنهاد (اشتباه): {only_s}", 12.5, TEAL, "bold", anchor="end"))
    b.append(f'<line x1="{rs - 10}" y1="{cy + 6}" x2="{rs + 20}" y2="{cy + rb + 10}" stroke="{ORANGE}" stroke-width="1.4"/>')
    b.append(text(rs + 24, cy + rb + 26, f"فقط درست (از دست رفته): {only_t}", 12.5, ORANGE, "bold", anchor="start"))
    # formulas on the right
    fx = 560
    b.append(text(fx + 70, 70, "مثال اصلی", 15, TEAL, "bold"))
    for i, (name, line, note) in enumerate([
            ("precision", f"{both} / {sug} = {p:.2f}", "از پیشنهادها چند تا درست بود"),
            ("recall", f"{both} / {true} = {r:.2f}", "از جفت‌های درست چند تا پیدا شد"),
            ("F1", f"2 * {p:.2f} * {r:.2f} / ({p:.2f} + {r:.2f}) = {f1:.2f}", "میانگین هماهنگ دو عدد بالا")]):
        yy = 96 + i * 62
        b.append(text(fx + 170, yy, name, 14, INK, "bold", anchor="end", ltr=True))
        b.append(text(fx + 170, yy + 20, line, 13, INK, anchor="end", ltr=True))
        b.append(text(fx + 170, yy + 38, note, 12, GREY, anchor="end"))
    # side panel: why not the plain mean
    sy = 330
    b.append(f'<rect x="40" y="{sy}" width="{W - 80}" height="184" rx="12" fill="#f9fafb" stroke="{GREY}" stroke-width="1.4"/>')
    b.append(text(W / 2, sy + 28, "چرا میانگین معمولی نه؟ سیستمی که فقط جفت‌های خیلی مطمئن را پیشنهاد می‌دهد", 14.5, INK, "bold"))
    b.append(text(W / 2, sy + 54, f"precision = {p2:g}      recall = {r2:g}", 14, INK, "bold", ltr=True))
    b.append(text(W / 2, sy + 76, "تقریباً همه‌ی جفت‌های درست از دست رفته‌اند", 13.5, GREY))
    b.append(box(400, sy + 90, 300, 52, "میانگین معمولی", f"(1 + 0.01) / 2 = {mean2:.3f}", ORANGE_BG, ORANGE, sub_ltr=True))
    b.append(box(60, sy + 90, 300, 52, "F1", f"2 * 1 * 0.01 / (1 + 0.01) = {f2:.4f}", TEAL_BG, TEAL, sub_ltr=True))
    b.append(text(W / 2, sy + 120, "در برابر", 12.5, GREY))
    b.append(text(W / 2, sy + 168, "F1 به عدد کوچک‌تر سخت می‌گیرد و جلوی نمره‌ی خوش‌بینانه را می‌گیرد.", 13, GREY))
    svg("ch03_pair_precision_recall.svg", sy + 208, b, "100 جفت پیشنهادی و 120 جفت درست با 90 جفت مشترک: precision برابر 0.90 و recall برابر 0.75")


def ch05_ridge_feature_table():
    """Chapter 5, section 4: the columns of the ridge model of code/ch05_light.py (toy values, real formulas)."""
    import numpy as np
    import pandas as pd

    src = (ROOT / "code" / "ch05_light.py").read_text(encoding="utf-8")
    assert "K_HARMONICS = 2" in src and "(dow == d).astype(float) for d in range(1, 7)" in src and "cols.append(event.astype(float))" in src
    assert "X = np.column_stack([ly[t], last7[t], calendar(" in src  # the column order of the model
    y = np.array([200, 220, 180, 210, 190, 205, 195, 215, 185, 208, 192, 210], float)  # toy daily values
    ly = np.log(y)
    last7 = pd.Series(ly).rolling(7).mean().to_numpy()
    days = pd.date_range("2024-03-04", periods=len(y), freq="D")  # toy dates, Monday first
    rows = []
    for t in range(6, 11):  # horizon k = 1: the target of row t is the value of day t + 1
        tgt = days[t + 1]
        doy, dow = tgt.day_of_year, tgt.day_of_week
        cal = [f(2 * np.pi * kk * doy / 365.25) for kk in (1, 2) for f in (np.sin, np.cos)]
        dummies = "".join(str(int(dow == d)) for d in range(1, 7))
        rows.append((days[t].strftime("%m-%d"), ly[t], last7[t], *cal, dummies, 0, ly[t + 1]))
    assert len(rows) == 5 and abs(rows[0][2] - np.mean(ly[0:7])) < 1e-12 and rows[1][1] == rows[0][-1]  # next row's ly[t] is this row's target

    head = ["ly[t]", "last7[t]", "sin1", "cos1", "sin2", "cos2", "dow 1..6", "event", "target ly[t+1]"]
    wid = [66, 72, 56, 56, 56, 56, 84, 52, 98]
    x0, y0, rh = 92, 128, 30
    xs = [x0]
    for wd in wid:
        xs.append(xs[-1] + wd)
    b = [text(W / 2, 32, "جدول ویژگی‌های مدل ridge فصل 5: هر ردیف یک روز", 18, INK, "bold"),
         text(W / 2, 54, "نمونه‌ی ساختگی: مقدارها ساخته شده‌اند، فرمول ستون‌ها همان کد ch05_light.py است", 13, ORANGE, "bold")]
    fills = ["#eef2ff", "#eef2ff", TEAL_BG, TEAL_BG, TEAL_BG, TEAL_BG, TEAL_BG, TEAL_BG, ORANGE_BG]
    for c, h in enumerate(head):
        b.append(f'<rect x="{xs[c]}" y="{y0}" width="{wid[c]}" height="{rh}" fill="{fills[c]}" stroke="{GREY}"/>')
        b.append(text(xs[c] + wid[c] / 2, y0 + 20, h, 12, INK, "bold", ltr=True))
    for r, row in enumerate(rows):
        for c, v in enumerate(row[1:]):
            yy = y0 + (r + 1) * rh
            b.append(f'<rect x="{xs[c]}" y="{yy}" width="{wid[c]}" height="{rh}" fill="#ffffff" stroke="{GREY}"/>')
            s = v if isinstance(v, str) else (f"{v:.3f}" if c != 7 else str(v))
            b.append(text(xs[c] + wid[c] / 2, yy + 20, s, 12, INK, ltr=True))
    for r, row in enumerate(rows):  # day label to the left of the table
        b.append(text(x0 - 4, y0 + (r + 1) * rh + 20, row[0], 11, GREY, anchor="end", ltr=True))
    # brackets over the column groups
    def bracket(c0, c1, label, color, ytop):
        xa, xb = xs[c0] + 3, xs[c1 + 1] - 3
        return [f'<path d="M{xa},{ytop + 14} V{ytop} H{xb} V{ytop + 14}" fill="none" stroke="{color}" stroke-width="2"/>',
                text((xa + xb) / 2, ytop - 8, label, 13, color, "bold")]
    b += bracket(0, 1, "فقط مقدارهای گذشته", "#4f46e5", y0 - 36)
    b += bracket(2, 7, "از تقویمِ روز هدف: از قبل معلوم", TEAL, y0 - 36)
    b += bracket(8, 8, "هدف", ORANGE, y0 - 36)
    yb = y0 + 6 * rh + 24
    b.append(text(W / 2, yb, "لگاریتم y را ly می‌نامیم؛ last7 میانگین لگاریتم 7 روز اخیر است؛ sin و cos دو هارمونیک سالانه از روز سال‌اند", 13, GREY))
    b.append(text(W / 2, yb + 22, "ستون‌های dow شش ستون صفر و یک برای روز هفته‌اند (دوشنبه مبنا)؛ ستون event نشان می‌دهد روز هدف رویداد (نوروز) است", 13, GREY))
    b.append(text(W / 2, yb + 44, "هدف هر ردیف همان ورودی ly ردیف بعد است: مدل فقط روزهایی را می‌بیند که تا لحظه‌ی پیش‌بینی گذشته‌اند.", 13, INK, "bold"))
    svg("ch05_ridge_feature_table.svg", yb + 66, b, "جدول ویژگی‌های مدل ridge: مقدارهای گذشته، ستون‌های تقویم روز هدف و هدف")


def ch00b_data_engine():
    """Chapter 0b: how common.dataset_file reaches get_data.ensure_dataset, the registry, .part, sha256, .bad and the cache."""
    import re

    gd = (ROOT / "code" / "get_data.py").read_text(encoding="utf-8")
    for needle in ('part = dest.with_name(dest.name + ".part")', 'dest.name + ".bad"', "os.replace(part, dest)",
                   "def ensure_dataset", "def check_dir", "sha256_file(part)"):
        assert needle in gd, needle
    cm = (ROOT / "code" / "common.py").read_text(encoding="utf-8")
    assert "def dataset_file" in cm and "get_data.ensure_dataset(name, prefer_bundled=True" in cm
    reg = (ROOT / "code" / "datasets_registry.py").read_text(encoding="utf-8")
    assert all(f"'{k}'" in reg for k in ("url", "sha256", "size_bytes", "filename"))
    users = sorted(p.name for p in (ROOT / "code").glob("*.py") if re.search(r"^\s*(import common\b|from common import)", p.read_text(encoding="utf-8"), re.M))
    shown = ["ch00a_d_plot.py", "ch01_common.py", "ch02_common.py", "ch05_backtest.py", "ch08_data.py", "ch09_lib.py"]
    assert all(s in users for s in shown) and "get_data.py" not in users

    b = [text(W / 2, 30, "موتور دانلود داده: از dataset_file تا فایل تأییدشده", 18, INK, "bold")]
    x, w, h = 250, 270, 50
    y = 54
    b.append(box(x, y, w, h, "اسکریپت فصل", "common.dataset_file(name, file)", TEAL_BG, TEAL, sub_ltr=True))
    y1 = y + h + 22
    b.append(arrow(x + w / 2, y + h, x + w / 2, y1 - 2))
    b.append(box(x, y1, w, h, "get_data.py", "ensure_dataset(name)", TEAL_BG, TEAL, sub_ltr=True))
    y2 = y1 + h + 22
    b.append(arrow(x + w / 2, y1 + h, x + w / 2, y2 - 2))
    b.append(box(x, y2, w, h + 6, "فایل هست و هش درست است؟", "data/name (یا کپی آفلاین datasets/name)", "#fff7e6", "#d97706", sub_ltr=True))
    y3 = y2 + h + 6 + 24
    b.append(arrow(x + w / 2, y2 + h + 6, x + w / 2, y3 - 2, ORANGE, "نه", 18))
    b.append(box(x, y3, w, h + 6, "registry", "url ، sha256 ، size_bytes", ORANGE_BG, ORANGE, sub_ltr=True))
    y4 = y3 + h + 6 + 24
    b.append(arrow(x + w / 2, y3 + h + 6, x + w / 2, y4 - 2))
    b.append(box(x, y4, w, h, "دانلود در name.part", "timeout و retry با backoff", TEAL_BG, TEAL))
    y5 = y4 + h + 24
    b.append(arrow(x + w / 2, y4 + h, x + w / 2, y5 - 2))
    b.append(box(x, y5, w, h, "هش sha256 فایل را بسنج", "", "#fff7e6", "#d97706"))
    y6 = y5 + h + 52
    # match goes to the cache box on the left, mismatch to the error box on the right
    b.append(arrow(x + w * 0.2, y5 + h, 205, y6 - 2, TEAL, "خواند", -44))
    b.append(arrow(x + w * 0.8, y5 + h, x + w - 20, y6 - 2, ORANGE, "نخواند", 34))
    b.append(box(40, y6, 210, 70, "نوشتن در cache", "rename اتمی، فقط بعد از تطابق", TEAL_BG, TEAL))
    b.append(text(145, y6 + 90, "data/name/file", 12.5, TEAL, "bold", ltr=True))
    b.append(box(x + w - 190, y6, 190, 70, "خطا و فایل name.bad", "هرگز بی‌صدا رد نمی‌شود", ORANGE_BG, ORANGE))
    # second run: the file is already there and verified, so everything in between is skipped
    b.append(f'<path d="M{x},{y2 + 28} H95 V{y6 - 2}" fill="none" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="6 4" marker-end="url(#ah)"/>')
    b.append(text(104, y3 + 10, "بله: اجرای دوم", 13, TEAL, "bold", anchor="start"))
    b.append(text(104, y3 + 28, "دانلود رد می‌شود", 12.5, TEAL, anchor="start"))
    # who imports common.py
    ux, uw = 560, 175
    b.append(f'<rect x="{ux}" y="60" width="{uw}" height="280" rx="12" fill="#f9fafb" stroke="{GREY}" stroke-width="1.4"/>')
    b.append(text(ux + uw / 2, 86, "اسکریپت‌هایی که", 13.5, INK, "bold"))
    b.append(text(ux + uw / 2, 106, "import common", 13.5, INK, "bold", ltr=True))
    b.append(text(ux + uw / 2, 126, "دارند", 13.5, INK, "bold"))
    b.append(text(ux + uw / 2, 150, f"{len(users)} فایل، مثلاً:", 13, GREY))
    for i, s in enumerate(shown):
        b.append(text(ux + uw / 2, 176 + i * 24, s, 12.5, INK, ltr=True))
    b.append(text(ux + uw / 2, 176 + len(shown) * 24 + 4, "و بقیه‌ی فصل‌ها", 12.5, GREY))
    b.append(f'<path d="M{ux},{y + h / 2} H{x + w + 4}" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#ah)"/>')
    svg("ch00b_data_engine.svg", y6 + 112, b, "جریان get_data.py: registry، دانلود در part، بررسی sha256، خطا و bad یا نوشتن در cache؛ اجرای دوم دانلود را رد می‌کند")


def ch09_export_routes():
    """Chapter 9, section 7: two export routes of the SMS model and one golden test (305 samples) against Python."""
    import re

    md = (ROOT / "09-model-lifecycle.md").read_text(encoding="utf-8")
    ex = (ROOT / "code" / "ch09_06_export.py").read_text(encoding="utf-8")
    ts = (ROOT / "code" / "ch09_score.ts").read_text(encoding="utf-8")
    mjs = (ROOT / "code" / "ch09_score_onnx.mjs").read_text(encoding="utf-8")
    import ast

    edge = next(n.value for n in ast.walk(ast.parse(ex)) if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "edge")
    n_edge = len(edge.elts)  # the hand-written edge cases of the export script
    assert "texts = edge + list(test.text.head(300))" in ex and n_edge + 300 == 305
    assert "golden samples: 305" in md and "samples: 305, max |ts - python| = 3.33e-16" in md and "samples: 305, max |onnx-node - python| = 7.77e-8" in md
    assert "maxDiff > 1e-9" in ts and "maxDiff > 1e-5" in mjs and "worst < 1e-5" in ex
    assert "sms_model.json size: 245.4 KB" in md and "sms_model.onnx size: 135.5 KB" in md

    b = [text(W / 2, 30, "دو راه بردن مدل به TypeScript و یک golden test برای هر دو", 18, INK, "bold")]
    b.append(box(260, 54, 240, 56, "مدل پایتون", "tf-idf + logistic regression", TEAL_BG, TEAL, sub_ltr=True))
    # route A (right) and route B (left)
    xa, xb, wcol = 400, 40, 320
    b.append(text(xa + wcol / 2, 150, "راه الف: JSON", 15, TEAL, "bold"))
    b.append(text(xb + wcol / 2, 150, "راه ب: ONNX", 15, "#4f46e5", "bold"))
    b.append(arrow(380, 110, xa + wcol / 2, 160, TEAL))
    b.append(arrow(380, 110, xb + wcol / 2, 160, "#4f46e5"))
    b.append(box(xa, 164, wcol, 56, "sms_model.json (245 KB)", "vocab، idf، coef، intercept", TEAL_BG, TEAL, sub_ltr=True))
    b.append(box(xb, 164, wcol, 56, "sms_model.onnx (135.5 KB)", "skl2onnx", "#eef2ff", "#4f46e5", sub_ltr=True))
    b.append(arrow(xa + wcol / 2, 220, xa + wcol / 2, 252, TEAL))
    b.append(arrow(xb + wcol / 2, 220, xb + wcol / 2, 252, "#4f46e5"))
    b.append(box(xa, 254, wcol, 56, "همان فرمول در TypeScript", "ch09_score.ts", TEAL_BG, TEAL, sub_ltr=True))
    b.append(box(xb, 254, wcol, 56, "onnxruntime-node", "ch09_score_onnx.mjs", "#eef2ff", "#4f46e5", sub_ltr=True))
    # golden test
    b.append(arrow(xa + wcol / 2, 310, xa + wcol / 2, 352, TEAL, "تلورانس 1e-9", 14))
    b.append(arrow(xb + wcol / 2, 310, xb + wcol / 2, 352, "#4f46e5", "تلورانس 1e-5", 14))
    b.append(f'<rect x="40" y="354" width="{W - 80}" height="92" rx="12" fill="{ORANGE_BG}" stroke="{ORANGE}" stroke-width="2"/>')
    b.append(text(W / 2, 380, "golden test: همان ورودی‌ها، مقایسه با احتمال پایتون", 15, INK, "bold"))
    b.append(text(W / 2, 404, f"{n_edge + 300} نمونه: {n_edge} ورودی دست‌ساز (خالی، فاصله، ایموجی، İ) و 300 پیام واقعی test", 13.5, INK))
    b.append(text(W / 2, 428, "یک نمونه بیرون از تلورانس باشد: اسکریپت با خطا می‌ایستد، نه اینکه بی‌صدا رد شود", 13, GREY))
    b.append(text(xa + wcol / 2, 468, "اختلاف اندازه‌گیری‌شده: 3.33e-16", 12.5, TEAL, ltr=False))
    b.append(text(xb + wcol / 2, 468, "اختلاف اندازه‌گیری‌شده: 7.77e-8", 12.5, "#4f46e5", ltr=False))
    svg("ch09_export_routes.svg", 486, b, "راه الف: JSON و TypeScript، راه ب: ONNX و onnxruntime-node؛ هر دو با golden test روی 305 نمونه در برابر پایتون")


if __name__ == "__main__":
    ch01_split()
    ch01_bayes_area()
    ch01_leakage()
    ch03_inverted_index()
    ch09_shadow_deploy()
    ch02_pipeline()
    ch03_pipeline()
    ch09_lifecycle()
    ch02_ngram_overlap()
    ch02_hashing()
    ch03_edit_distance()
    ch09_versioning()
    ch10_router()
    p02_leakage()
    ch00a_broadcasting_axis()
    ch01_cv_folds()
    ch11_decision()
    ch03_chaining_vs_average()
    p03_temporal_split()
    p06_export_architecture()
    ch00_ladder()
    ch04_eval_split()
    ch10_data_roles()
    ch00a_groupby_join()
    ch01_vocabulary_anatomy()
    ch02_split_overlap()
    ch03_pair_precision_recall()
    ch05_ridge_feature_table()
    ch00b_data_engine()
    ch09_export_routes()
