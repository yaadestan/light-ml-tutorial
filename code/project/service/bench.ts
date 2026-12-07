// Timing of the TypeScript scorer. Run: node code/project/service/bench.ts
import { readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { TriageModel } from "./router.ts";

const out = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "outputs", "project");
const t0 = performance.now();
const model = TriageModel.load(join(out, "model.json"));
console.log(`load model: ${(performance.now() - t0).toFixed(0)} ms`);
const texts = (JSON.parse(readFileSync(join(out, "golden.json"), "utf8")) as { samples: { text: string }[] }).samples.map((s) => s.text);
for (const t of texts) model.score(t); // warm-up
const N = 20;
const t1 = performance.now();
for (let i = 0; i < N; i++) for (const t of texts) model.score(t);
const per = (performance.now() - t1) / (N * texts.length);
console.log(`score one comment: ${per.toFixed(3)} ms (${texts.length} different texts x ${N} rounds)`);
console.log(`memory: rss ${(process.memoryUsage().rss / 1e6).toFixed(0)} MB`);
