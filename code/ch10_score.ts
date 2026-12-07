// TypeScript twin of ch10_pipeline.py: normalize -> hashed n-grams -> linear scores -> softmax -> abstain.
// Run: node code/ch10_score.ts   (Node >= 24; needs outputs/ch10/*.json from the Python script)
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

type Artifact = {
  nFeatures: number; labels: string[]; beta: number; tau: number; ruleWins: boolean;
  negWords: string[]; intercept: number[]; index: number[]; weights: number[][];
};

// ---- 1) normalization (same rules, same order as Python) ----
const CHAR_MAP: Record<string, string> = {
  "\u{064a}": "\u{06cc}", "\u{0649}": "\u{06cc}", "\u{0643}": "\u{06a9}", "\u{200c}": " ", "\u{200d}": " ",
};
const toAsciiDigit = (ch: string): string => {
  const p = "۰۱۲۳۴۵۶۷۸۹".indexOf(ch);
  if (p >= 0) return String(p);
  const a = "٠١٢٣٤٥٦٧٨٩".indexOf(ch);
  return a >= 0 ? String(a) : ch;
};
const JUNK = /[\u{064b}-\u{0652}\u{0640}]/gu;
const NOT_WORD = /[^\u{0621}-\u{063a}\u{0641}-\u{064a}\u{067e}\u{0686}\u{0698}\u{06a9}\u{06af}\u{06cc}0-9a-z ]/gu;

export function normalize(text: string): string {
  let t = Array.from(text).map(toAsciiDigit).join("").toLowerCase();
  t = Array.from(t).map((ch) => CHAR_MAP[ch] ?? ch).join("");
  t = t.replace(JUNK, "").replace(NOT_WORD, " ").replace(/ +/g, " ");
  return t.trim();
}

// ---- 2) features ----
function analyzer(norm: string): string[] {
  const words = norm ? norm.split(" ") : [];
  const feats: string[] = [];
  for (const w of words) {
    const padded = Array.from(` ${w} `); // code points, like Python str indexing
    for (const n of [2, 3, 4]) {
      for (let i = 0; i + n <= padded.length; i++) feats.push("c:" + padded.slice(i, i + n).join(""));
    }
  }
  for (const w of words) feats.push("w:" + w);
  for (let i = 0; i + 1 < words.length; i++) feats.push("w:" + words[i] + " " + words[i + 1]);
  return feats;
}

// ---- 3) MurmurHash3 x86 32-bit, seed 0, returns a SIGNED int32 (what scikit-learn's hasher uses) ----
export function murmur3(str: string, seed = 0): number {
  const data = new TextEncoder().encode(str);
  let h = seed >>> 0;
  const nblocks = data.length >> 2;
  for (let i = 0; i < nblocks; i++) {
    let k = data[4 * i] | (data[4 * i + 1] << 8) | (data[4 * i + 2] << 16) | (data[4 * i + 3] << 24);
    k = Math.imul(k, 0xcc9e2d51);
    k = (k << 15) | (k >>> 17);
    k = Math.imul(k, 0x1b873593);
    h ^= k;
    h = (h << 13) | (h >>> 19);
    h = (Math.imul(h, 5) + 0xe6546b64) | 0;
  }
  let k1 = 0;
  const tail = nblocks * 4;
  switch (data.length & 3) {
    case 3: k1 ^= data[tail + 2] << 16; // falls through
    case 2: k1 ^= data[tail + 1] << 8; // falls through
    case 1:
      k1 ^= data[tail];
      k1 = Math.imul(k1, 0xcc9e2d51);
      k1 = (k1 << 15) | (k1 >>> 17);
      k1 = Math.imul(k1, 0x1b873593);
      h ^= k1;
  }
  h ^= data.length;
  h ^= h >>> 16;
  h = Math.imul(h, 0x85ebca6b);
  h ^= h >>> 13;
  h = Math.imul(h, 0xc2b2ae35);
  h ^= h >>> 16;
  return h | 0;
}

export class Router {
  private readonly a: Artifact;
  private readonly rows = new Map<number, number[]>(); // feature index -> weights per class
  constructor(a: Artifact) {
    this.a = a;
    a.index.forEach((idx, r) => this.rows.set(idx, a.weights[r]));
  }

  proba(text: string): number[] {
    const norm = normalize(text);
    const x = new Map<number, number>();
    for (const f of analyzer(norm)) {
      const h = murmur3(f);
      const idx = Math.abs(h) % this.a.nFeatures;       // abs() of the signed hash, like scikit-learn
      x.set(idx, (x.get(idx) ?? 0) + (h >= 0 ? 1 : -1)); // alternate_sign
    }
    let sq = 0;
    for (const v of x.values()) sq += v * v;
    const norm2 = Math.sqrt(sq) || 1;
    const z = this.a.intercept.slice();
    for (const [idx, v] of x) {
      const w = this.rows.get(idx);
      if (w) for (let c = 0; c < z.length; c++) z[c] += (v / norm2) * w[c];
    }
    const s = z.map((v) => v * this.a.beta);
    const m = Math.max(...s);
    const e = s.map((v) => Math.exp(v - m));
    const tot = e.reduce((p, q) => p + q, 0);
    return e.map((v) => v / tot);
  }

  /** Decision for the product: a label, or "human_review" when confidence is below tau. */
  route(text: string): { label: string; confidence: number } {
    const p = this.proba(text);
    const best = p.indexOf(Math.max(...p));
    return p[best] >= this.a.tau
      ? { label: this.a.labels[best], confidence: p[best] }
      : { label: "human_review", confidence: p[best] };
  }
}

const dir = join(dirname(fileURLToPath(import.meta.url)), "..", "outputs", "ch10");
const router = new Router(JSON.parse(readFileSync(join(dir, "router_model.json"), "utf8")));
const golden: { text: string; p: number[] }[] = JSON.parse(readFileSync(join(dir, "router_golden.json"), "utf8"));

let maxDiff = 0;
for (const g of golden) {
  const p = router.proba(g.text);
  for (let c = 0; c < p.length; c++) maxDiff = Math.max(maxDiff, Math.abs(p[c] - g.p[c]));
}
console.log(`samples: ${golden.length}, max |ts - python| = ${maxDiff.toExponential(2)}`);
for (const t of ["محصول عالی بود، ممنون!", "افتضاح بود؛ اصلاً نخرید", "ارسال شد"]) {
  console.log(t, "->", JSON.stringify(router.route(t)));
}
if (maxDiff > 1e-9) {
  console.error("PARITY FAILED");
  process.exit(1);
}
