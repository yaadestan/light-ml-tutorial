// Scores messages with the JSON artifact exported by ch09_06_export.py and checks parity
// with the probabilities Python produced. Run: node code/ch09_score.ts   (Node >= 24 strips types)
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

type Artifact = {
  version: string;
  tokenPattern: string;
  ngramRange: [number, number];
  sublinearTf: boolean;
  vocab: Record<string, number>;
  idf: number[];
  coef: number[];
  intercept: number;
  preprocess?: string;
  threshold: number;
};

export class LinearTextModel {
  private readonly a: Artifact;
  private readonly vocab: Map<string, number>;
  private readonly tokenRx: RegExp;

  // No "parameter properties": Node's type stripping only supports erasable TypeScript syntax.
  constructor(a: Artifact) {
    this.a = a;
    this.vocab = new Map(Object.entries(a.vocab)); // Map: no prototype-key surprises ("constructor")
    this.tokenRx = new RegExp(a.tokenPattern, "g");
  }

  get threshold(): number {
    return this.a.threshold;
  }

  /** Probability of the positive class. Pure function: safe to call concurrently. */
  predict(text: string): number {
    // Same pre-processing as the Python side: NFKD, then drop combining marks (Unicode category M).
    const clean = text.normalize("NFKD").replace(/\p{M}/gu, "");
    const tokens = clean.toLowerCase().match(this.tokenRx) ?? [];
    const counts = new Map<number, number>();
    const [lo, hi] = this.a.ngramRange;
    for (let n = lo; n <= hi; n++) {
      for (let i = 0; i + n <= tokens.length; i++) {
        const idx = this.vocab.get(tokens.slice(i, i + n).join(" "));
        if (idx !== undefined) counts.set(idx, (counts.get(idx) ?? 0) + 1);
      }
    }
    // tf-idf with L2 normalisation, exactly like TfidfVectorizer
    let sumSq = 0;
    const weights: [number, number][] = [];
    for (const [idx, tf] of counts) {
      const w = (this.a.sublinearTf ? 1 + Math.log(tf) : tf) * this.a.idf[idx];
      weights.push([idx, w]);
      sumSq += w * w;
    }
    const norm = Math.sqrt(sumSq) || 1;
    let z = this.a.intercept;
    for (const [idx, w] of weights) z += (w / norm) * this.a.coef[idx];
    return 1 / (1 + Math.exp(-z));
  }
}

// Run the parity test only when this file is the entry point, so other modules can import the class.
const isMain = process.argv[1] !== undefined && fileURLToPath(import.meta.url) === process.argv[1];
function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const dir = join(here, "..", "outputs", "ch09");
  const model = new LinearTextModel(JSON.parse(readFileSync(join(dir, "sms_model.json"), "utf8")));
  const golden: { text: string; p: number }[] = JSON.parse(readFileSync(join(dir, "sms_golden.json"), "utf8"));

  let maxDiff = 0;
  for (const g of golden) maxDiff = Math.max(maxDiff, Math.abs(model.predict(g.text) - g.p));
  console.log(`samples: ${golden.length}, max |ts - python| = ${maxDiff.toExponential(2)}`);

  const t0 = performance.now();
  for (let r = 0; r < 20; r++) for (const g of golden) model.predict(g.text);
  const per = (performance.now() - t0) / (20 * golden.length);
  console.log(`avg latency per message: ${(per * 1000).toFixed(1)} us`);
  console.log("spam?", model.predict("URGENT! you have won 1000 call now") > model.threshold);

  if (maxDiff > 1e-9) {
    console.error("PARITY FAILED");
    process.exit(1);
  }
}

if (isMain) main();
