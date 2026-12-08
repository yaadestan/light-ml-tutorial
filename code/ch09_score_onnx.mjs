// Scores messages with the ONNX file through onnxruntime-node and compares with Python.
// Setup (once):  npm install --prefix code (onnxruntime-node 1.31.1, pinned in package.json)   Run: node code/ch09_score_onnx.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as ort from "onnxruntime-node";

const dir = join(dirname(fileURLToPath(import.meta.url)), "..", "outputs", "ch09");
const golden = JSON.parse(readFileSync(join(dir, "sms_golden.json"), "utf8"));
const session = await ort.InferenceSession.create(join(dir, "sms_model.onnx"));

// Same pre-processing as Python (see prep() in ch09_06_export.py): NFKD, then drop combining marks.
const prep = (t) => t.normalize("NFKD").replace(/\p{M}/gu, "");

let maxDiff = 0;
for (const g of golden) { // ALL samples, including the hand-written edge cases (empty text, emoji, "İ")
  const input = new ort.Tensor("string", [prep(g.text)], [1]);
  const out = await session.run({ [session.inputNames[0]]: input });
  const probs = out.probabilities.data; // [P(ham), P(spam)] as float32
  maxDiff = Math.max(maxDiff, Math.abs(Number(probs[1]) - g.p));
}
console.log(`inputs: ${session.inputNames} outputs: ${session.outputNames}`);
console.log(`samples: ${golden.length}, max |onnx-node - python| = ${maxDiff.toExponential(2)}`);
if (maxDiff > 1e-5) { // float32 rounding is ~1e-7; anything bigger is a real mismatch
  console.error("PARITY FAILED");
  process.exit(1);
}
