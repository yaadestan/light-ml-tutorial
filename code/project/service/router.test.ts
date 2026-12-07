// Run:  node --test code/project/service/router.test.ts   (after p06_package.py created outputs/project/model.json)
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import type { AddressInfo } from "node:net";
import { dirname, join } from "node:path";
import { after, before, describe, test } from "node:test";
import { fileURLToPath } from "node:url";
import { createService } from "./server.ts";
import { murmur3, normalize, prepare, TriageModel } from "./router.ts";

const out = join(dirname(fileURLToPath(import.meta.url)), "..", "..", "..", "outputs", "project");
const model = TriageModel.load(join(out, "model.json"));
const golden = JSON.parse(readFileSync(join(out, "golden.json"), "utf8")) as {
  samples: { text: string; p: number }[];
  hashes: { s: string; h: number }[];
};

describe("parity with Python", () => {
  test("MurmurHash3 matches scikit-learn", () => {
    for (const { s, h } of golden.hashes) assert.equal(murmur3(s), h, `hash of ${JSON.stringify(s)}`);
  });

  test("probabilities match on every golden sample", () => {
    let maxDiff = 0;
    for (const g of golden.samples) maxDiff = Math.max(maxDiff, Math.abs(model.score(g.text) - g.p));
    assert.ok(maxDiff < 1e-9, `max difference ${maxDiff}`);
  });
});

describe("text preparation", () => {
  test("Arabic letters, ZWNJ and digits are unified", () => {
    assert.equal(normalize("كيفيت ۱۲۳ می‌شود"), "کیفیت 123 می شود");
  });
  test("repeated letters are collapsed and long text is cut", () => {
    assert.equal(prepare("عالییییی"), "عالیی");
    assert.equal(prepare("a".repeat(1000)).length, 2);
    assert.equal(prepare("ab ".repeat(500)).length, 400);
  });
  test("empty input does not crash and is deterministic", () => {
    assert.equal(model.score(""), model.score("   "));
    assert.equal(model.score("!!!"), model.score(""));
  });
});

describe("HTTP service", () => {
  const server = createService(model);
  let base = "";
  before(async () => {
    await new Promise<void>((ok) => server.listen(0, "127.0.0.1", ok));
    base = `http://127.0.0.1:${(server.address() as AddressInfo).port}`;
  });
  after(() => server.close());

  const post = (body: string, type = "application/json") =>
    fetch(`${base}/route`, { method: "POST", headers: { "content-type": type }, body });

  test("routes a clear complaint to support and praise to auto", async () => {
    const bad = await (await post(JSON.stringify({ text: "غذا سرد و بیات بود، افتضاح" }))).json();
    const good = await (await post(JSON.stringify({ text: "عالی بود، ممنون" }))).json();
    assert.equal(bad.route, "support");
    assert.equal(good.route, "auto");
    assert.equal(bad.modelVersion, model.version);
  });

  test("same request, same answer (safe to retry)", async () => {
    const a = await (await post(JSON.stringify({ text: "دیر رسید" }))).json();
    const b = await (await post(JSON.stringify({ text: "دیر رسید" }))).json();
    assert.deepEqual(a, b);
  });

  test("rejects bad input at the boundary", async () => {
    assert.equal((await post("{not json")).status, 400);
    assert.equal((await post(JSON.stringify({ text: 5 }))).status, 422);
    assert.equal((await post(JSON.stringify({ text: "x".repeat(6000) }))).status, 413);
    assert.equal((await post("{}", "text/plain")).status, 415);
    assert.equal((await fetch(`${base}/route`)).status, 405);
    assert.equal((await fetch(`${base}/nope`)).status, 404);
  });

  test("a huge body is refused (413, or the connection is cut)", async () => {
    // The server stops reading after 16 KB, so the client may see either the 413 or a reset connection.
    const outcome = await post(JSON.stringify({ text: "x".repeat(40_000) })).then((r) => r.status, () => "reset");
    assert.ok(outcome === 413 || outcome === "reset", String(outcome));
  });

  test("health endpoint", async () => {
    const h = await (await fetch(`${base}/health`)).json();
    assert.deepEqual(h, { status: "ok", modelVersion: model.version });
  });
});
