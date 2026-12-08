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
    # side concerns connected to the lifecycle
    ys = y_end + 48
    b.append(f'<path d="M{x},{56 + h / 2} H30 V{ys + 31} H40" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#ah)"/>')
    b.append(f'<path d="M{x + w / 2},{y_end} V{ys - 18} H{W - 205} V{ys - 2}" fill="none" stroke="{GREY}" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#ah)"/>')
    b.append(box(40, ys, 330, 62, "۶. حریم خصوصی", "masking و k-anonymity قبل از خروج داده", "#f3f4f6", GREY))
    b.append(box(W - 370, ys, 330, 62, "۷. export به TypeScript / ONNX", "golden test: همان ورودی، همان خروجی", "#f3f4f6", GREY))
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
             ("نرمال‌سازی + n-gram هش‌شده", "char_wb با طول 2 تا 4، و word یک و دو کلمه‌ای؛ 65536 خانه (پس از هرس: 12937)"),
             ("logistic regression چندکلاسه", "امتیاز سه کلاس: negative، positive، neutral"),
             ("calibration با temperature", "softmax با ضریب beta؛ beta از نیمه‌ی A داده‌ی val"),
             ("قانون کلمه‌های منفی (اگر ruleWins=true)", "در صورت فعال‌بودن و برخورد با کلمه‌ی منفی ← برچسب منفی با احتمال خودش"),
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

    # Bottom section: (2, 3) - (3,) broadcasting
    by = 236
    b.append(f'<line x1="40" y1="{by - 18}" x2="{W - 40}" y2="{by - 18}" stroke="#e5e7eb" stroke-width="1.4"/>')
    b.append(text(W / 2, by + 6, "broadcasting در (2, 3) - (3,) : بردار سطری به‌صورت مجازی روی هر دو سطر کش می‌آید", 14, INK, "bold"))
    y_mat = by + 28
    # Matrix A (2x3)
    ax0 = 540
    for r in range(2):
        for c in range(3):
            x0, y0 = ax0 + c * cw, y_mat + r * ch
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="1.2"/>')
            b.append(text(x0 + cw / 2, y0 + 23, str(mat[r][c]), 13, INK, "bold", ltr=True))
    b.append(text(ax0 + 1.5 * cw, y_mat + 2 * ch + 20, "shape (2, 3)", 12, GREY, ltr=True))
    b.append(text(ax0 - 22, y_mat + ch + 5, "-", 20, INK, "bold", ltr=True))
    # Broadcasted B (3,) -> (2, 3)
    bx0 = 335
    vec = ["2.5", "3.5", "4.5"]
    for r in range(2):
        for c in range(3):
            x0, y0 = bx0 + c * cw, y_mat + r * ch
            dash = ' stroke-dasharray="4 3"' if r == 1 else ""
            fill = ORANGE_BG if r == 0 else "#fff8f6"
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="{fill}" stroke="{ORANGE}" stroke-width="1.2"{dash}/>')
            b.append(text(x0 + cw / 2, y0 + 23, vec[c], 12.5, ORANGE if r == 0 else GREY, "bold" if r == 0 else "normal", ltr=True))
    b.append(text(bx0 + 1.5 * cw, y_mat + 2 * ch + 20, "(3,) -> stretched to (2, 3)", 11.5, ORANGE, ltr=True))
    b.append(text(bx0 - 22, y_mat + ch + 5, "=", 20, INK, "bold", ltr=True))
    # Result (2x3)
    cx0 = 130
    res = [["-1.5", "-1.5", "-1.5"], ["+1.5", "+1.5", "+1.5"]]
    for r in range(2):
        for c in range(3):
            x0, y0 = cx0 + c * cw, y_mat + r * ch
            b.append(f'<rect x="{x0}" y="{y0}" width="{cw}" height="{ch}" fill="#f3f4f6" stroke="{GREY}" stroke-width="1.2"/>')
            b.append(text(x0 + cw / 2, y0 + 23, res[r][c], 12.5, INK, "bold", ltr=True))
    b.append(text(cx0 + 1.5 * cw, y_mat + 2 * ch + 20, "result (2, 3)", 12, GREY, ltr=True))
    svg("ch00a_broadcasting_axis.svg", y_mat + 2 * ch + 46, b, "تفاوت axis=0 و axis=1 و نحوه‌ی کار broadcasting در NumPy")


def ch01_cv_folds():
    """Chapter 1: KFold (k=5) vs TimeSeriesSplit (5 splits) side-by-side vertically."""
    b = [text(W / 2, 32, "تفاوت KFold (۵ تکه) با TimeSeriesSplit در داده‌ی زمانی", 17, INK, "bold")]
    x0, total_w, rh, gap = 70, 560, 24, 8
    # Top: KFold
    b.append(text(W - 60, 64, "KFold (k=5): هر بار یک تکه test است؛ برای داده‌ی زمانی آینده به گذشته نشت می‌کند", 13.5, ORANGE, "bold", anchor="end"))
    y = 78
    bw = total_w / 5
    for fold in range(5):
        b.append(text(W - 60, y + 17, f"دور {fold + 1}", 12, GREY, anchor="end"))
        for k in range(5):
            # right-to-left order for fold visual
            bx = x0 + (4 - k) * bw
            is_test = k == fold
            b.append(f'<rect x="{bx + 2}" y="{y}" width="{bw - 4}" height="{rh}" rx="4" fill="{ORANGE if is_test else TEAL}" opacity="{0.9 if is_test else 0.78}"/>')
            b.append(text(bx + bw / 2, y + 16, "test" if is_test else "train", 11, "#ffffff", "bold", ltr=True))
        y += rh + gap
    # Bottom: TimeSeriesSplit
    y += 22
    b.append(text(W - 60, y, "TimeSeriesSplit (5): آموزش همیشه گذشته است و آزمون همیشه آینده (بدون نشت زمانی)", 13.5, TEAL, "bold", anchor="end"))
    y += 16
    seg = total_w / 6
    for fold in range(5):
        b.append(text(W - 60, y + 17, f"دور {fold + 1}", 12, GREY, anchor="end"))
        train_w = (fold + 1) * seg
        # Timeline runs left -> right (past -> future)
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
    b.append(arrow(x0 + 40, y + 14, x0 + total_w - 40, y + 14, GREY))
    b.append(text(x0 + total_w / 2, y + 32, "زمان: گذشته ───► آینده", 12.5, GREY))
    svg("ch01_cv_folds.svg", y + 52, b, "مقایسه‌ی KFold با TimeSeriesSplit برای جلوگیری از نشت زمانی")


def ch11_decision():
    """Chapter 11: Persian RTL decision flowchart replacing the English ASCII tree."""
    b = [text(W / 2, 32, "نمودار تصمیم: کی و چطور از مدل سبک فراتر برویم؟", 17.5, INK, "bold")]
    # The question boxes sit a little right of centre so the "no/yes" exits on the left have room.
    cx = W / 2 + 25
    b.append(box(cx - 210, 52, 420, 44, "شروع: مدل سبک فعلی به هدف محصول نمی‌رسد", "", ORANGE_BG, ORANGE))
    b.append(arrow(cx, 96, cx, 120))
    # Gate 1
    b.append(box(cx - 210, 122, 420, 48, "۱. آیا روی test منجمد و در برابر baseline سنجیده شده؟", "", "#fff7e6", "#d97706"))
    b.append(arrow(cx - 210, 146, 160, 146, ORANGE))
    b.append(text((cx - 210 + 160) / 2, 138, "نه", 13, ORANGE, "bold"))
    b.append(box(12, 122, 146, 48, "اول اندازه بگیر", "فصل‌های ۱ و ۹", ORANGE_BG, ORANGE))
    b.append(arrow(cx, 170, cx, 196, TEAL, "بله", 22))
    # Gate 2
    b.append(box(cx - 210, 198, 420, 48, "۲. آیا بیشتر خطاها از داده، برچسب، نشت یا drift است؟", "", "#fff7e6", "#d97706"))
    b.append(arrow(cx - 210, 222, 160, 222, ORANGE))
    b.append(text((cx - 210 + 160) / 2, 214, "بله", 13, ORANGE, "bold"))
    b.append(box(12, 198, 146, 48, "داده را درست کن", "پروژه و فصل ۹", ORANGE_BG, ORANGE))
    b.append(arrow(cx, 246, cx, 276, TEAL, "نه", 18))
    # 4 problem branches
    cx = W / 2
    b.append(text(cx, 294, "۳. بر اساس نوع خطا و داده، قدم بعدی را انتخاب کن:", 13.5, INK, "bold"))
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
    b.append(box(cx - 245, yg, 490, 52, "۴. روی همان test منجمد، همان معیار و داخل بودجه‌ی هزینه/تأخیر بهتر شد؟", "", "#fff7e6", "#d97706"))
    yo = yg + 82
    b.append(arrow(cx + 120, yg + 52, cx + 150, yo - 2, TEAL, "بله", 26))
    b.append(arrow(cx - 120, yg + 52, cx - 150, yo - 2, ORANGE, "نه", -34))
    b.append(box(cx + 35, yo, 250, 50, "انتشار با shadow + rollback", "طبق چرخه‌ی عمر فصل ۹", TEAL_BG, TEAL))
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
        for (px, py), lbl, sub in ((p1, "۱", n1), (p2, "۲", n2), (p3, "۳", n3)):
            out.append(f'<circle cx="{px}" cy="{py}" r="18" fill="#ffffff" stroke="{INK}" stroke-width="1.8"/>')
            out.append(text(px, py + 5, lbl, 14, INK, "bold"))
        return out

    assert s12 >= 82 and s23 >= 82 and s13 < 82 and avg < 82, (s12, s23, s13, avg)
    b += triangle(W * 0.72, 118, "connected components: هر سه در یک خوشه", ORANGE, True)
    b += triangle(W * 0.28, 118, "average linkage: خوشه‌ی ۱ و ۲، و ۳ تنها", TEAL, False)
    # Plain sentences only: an operator between numbers inside RTL text is reordered by bidi.
    y = 304
    b.append(text(W / 2, y, f"۱: «{n1}»   |   ۲: «{n2}»   |   ۳: «{n3}»", 13, INK, "bold"))
    b.append(text(W / 2, y + 26, f"زنجیره: دو یال {s12:.1f} کافی است تا ۳ هم به خوشه بپیوندد، با اینکه امتیاز ۱ و ۳ فقط {s13:.1f} است.", 12.5, GREY))
    b.append(text(W / 2, y + 48, f"در average linkage اول ۱ و ۲ یکی می‌شوند؛ میانگین امتیاز ۳ با آن‌ها {avg:.1f} است و از 82 کمتر، پس ادغام می‌ایستد.", 12.5, GREY))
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


if __name__ == "__main__":
    ch01_split()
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
