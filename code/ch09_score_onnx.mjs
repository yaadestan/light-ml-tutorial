// Scores messages with the ONNX file through onnxruntime-node and compares with Python.
// Setup (once):  cd code && npm install (onnxruntime-node 1.31.1, pinned in package.json)   Run: node code/ch09_score_onnx.mjs
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import * as ort from "onnxruntime-node";

const dir = join(dirname(fileURLToPath(import.meta.url)), "..", "outputs", "ch09");
const golden = JSON.parse(readFileSync(join(dir, "sms_golden.json"), "utf8"));
const session = await ort.InferenceSession.create(join(dir, "sms_model.onnx"));

let maxDiff = 0;
for (const g of golden.slice(5)) { // skip the 5 hand-written edge cases (empty strings etc.)
  const input = new ort.Tensor("string", [g.text], [1]);
  const out = await session.run({ [session.inputNames[0]]: input });
  const probs = out.probabilities.data; // [P(ham), P(spam)] as float32
  maxDiff = Math.max(maxDiff, Math.abs(Number(probs[1]) - g.p));
}
console.log(`inputs: ${session.inputNames} outputs: ${session.outputNames}`);
console.log(`samples: ${golden.length - 5}, max |onnx-node - python| = ${maxDiff.toExponential(2)}`);
