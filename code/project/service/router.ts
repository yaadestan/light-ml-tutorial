// The scoring core of the review-triage service. It must give the SAME probability as the Python
// scorer (code/project/p06_package.py): same normalization, same features, same hashing.
import { readFileSync } from "node:fs";

export type Artifact = {
  name: string;
  version: string;
  features: string;
  nFeatures: number;
  intercept: number;
  scale: number;
  index: number[];
  q: number[];
  threshold: number;
  trainedOn: string; // training date range, e.g. "2020-01-01..2022-12-31" (informational)
  trainRows: number;
};

export type Decision = { p: number; route: "support" | "auto"; modelVersion: string };

// ---- 1) text preparation (mirror of plib.normalize + collapse_repeats + [:400]) ----------------
const CHAR_MAP: Record<string, string> = {
  "ي": "ی", "ى": "ی", "ك": "ک", "\u200c": " ", "\u200d": " ",
};
const PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹";
const ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩";
const JUNK = /[ً-ْـ]/gu;
const NOT_WORD = /[^ء-غف-يپچژکگی0-9a-z ]/gu;

function asciiDigit(ch: string): string {
  const p = PERSIAN_DIGITS.indexOf(ch);
  if (p >= 0) return String(p);
  const a = ARABIC_DIGITS.indexOf(ch);
  return a >= 0 ? String(a) : ch;
}

export function normalize(text: string): string {
  let t = Array.from(text).map(asciiDigit).join("").toLowerCase();
  t = Array.from(t).map((ch) => CHAR_MAP[ch] ?? ch).join("");
  t = t.replace(JUNK, "").replace(NOT_WORD, " ").replace(/ +/g, " ");
  return t.trim();
}

export function prepare(text: string): string {
  return normalize(text).replace(/(.)\1{2,}/gsu, "$1$1").slice(0, 400);
}

// ---- 2) features v1: char 2-4 grams inside words + words + word bigrams ---------------------------------
export function analyzer(norm: string): string[] {
  const words = norm ? norm.split(" ") : [];
  const feats: string[] = [];
  for (const w of words) {
    const padded = Array.from(` ${w} `); // code points, like Python string indexing
    for (const n of [2, 3, 4]) {
      for (let i = 0; i + n <= padded.length; i++) feats.push("c:" + padded.slice(i, i + n).join(""));
    }
  }
  for (const w of words) feats.push("w:" + w);
  for (let i = 0; i + 1 < words.length; i++) feats.push("w:" + words[i] + " " + words[i + 1]);
  return feats;
}

// ---- 3) MurmurHash3 x86 32-bit, seed 0, signed result (what scikit-learn's HashingVectorizer uses) -----------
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

// ---- 4) the model ---------------------------------------------------------------------------------------------
export class TriageModel {
  private readonly weights = new Map<number, number>();
  private readonly a: Artifact;

  // No "parameter property" shorthand: Node strips types but does not compile TypeScript-only syntax.
  constructor(a: Artifact) {
    this.a = a;
  }

  static load(path: string): TriageModel {
    const a = JSON.parse(readFileSync(path, "utf8")) as Artifact;
    if (a.features !== "v1" || a.index.length !== a.q.length) throw new Error("unsupported or corrupt model file");
    return new TriageModel(a).init();
  }

  init(): this {
    this.a.index.forEach((idx, i) => this.weights.set(idx, this.a.q[i] * this.a.scale));
    return this;
  }

  get version(): string {
    return this.a.version;
  }

  score(text: string): number {
    const x = new Map<number, number>();
    for (const f of analyzer(prepare(text))) {
      const h = murmur3(f);
      const idx = Math.abs(h) % this.a.nFeatures; // abs of the signed hash, like scikit-learn
      x.set(idx, (x.get(idx) ?? 0) + (h >= 0 ? 1 : -1)); // alternate_sign
    }
    let sq = 0;
    for (const v of x.values()) sq += v * v;
    const norm = Math.sqrt(sq) || 1; // empty text: all-zero vector, avoid dividing by zero
    let z = this.a.intercept;
    for (const [idx, v] of x) z += (v / norm) * (this.weights.get(idx) ?? 0);
    return 1 / (1 + Math.exp(-z));
  }

  route(text: string): Decision {
    const p = this.score(text);
    return { p, route: p >= this.a.threshold ? "support" : "auto", modelVersion: this.a.version };
  }
}
