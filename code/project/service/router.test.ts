// Run:  node --test code/project/service/router.test.ts   (after p06_package.py created outputs/project/model.json)
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import type { AddressInfo } from "node:net";
import { dirname, join } from "node:path";
import { after, before, describe, test } from "node:test";
import { fileURLToPath } from "node:url";
import { createService, MAX_BODY_BYTES, MAX_TEXT_CHARS, parsePort } from "./server.ts";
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
    assert.equal(normalize("كيفيت ۱۲۳ می\u200cشود"), "کیفیت 123 می شود");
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
  after(() => {
    server.close();
    server.closeAllConnections(); // do not wait for fetch keep-alive sockets
  });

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

  test("routing details: query string, 405 with Allow, exact media type", async () => {
    assert.equal((await fetch(`${base}/health?x=1`)).status, 200);
    const wrong = await fetch(`${base}/health`, { method: "POST" });
    assert.equal(wrong.status, 405);
    assert.equal(wrong.headers.get("allow"), "GET");
    assert.equal((await fetch(`${base}/route`)).headers.get("allow"), "POST");
    assert.equal((await post("{\"text\":\"x\"}", "Application/JSON; charset=utf-8")).status, 200); // case-insensitive
    assert.equal((await post("{\"text\":\"x\"}", "application/jsonp")).status, 415);
  });

  test("the longest allowed text fits the body cap even when every letter is sent as a 6-byte escape", async () => {
    const BS = String.fromCharCode(92); // the backslash that starts a JSON unicode escape
    const letter = String.fromCharCode(0x0639); // a Persian letter: json.dump sends it as 6 ASCII bytes
    const escaped = (n: number) => `{"text":"${(BS + "u0639").repeat(n)}"}`;
    assert.ok(Buffer.byteLength(escaped(MAX_TEXT_CHARS)) <= MAX_BODY_BYTES, "body cap is smaller than the text cap");
    const ok = await post(escaped(MAX_TEXT_CHARS));
    assert.equal(ok.status, 200);
    assert.deepEqual(await ok.json(), model.route(letter.repeat(MAX_TEXT_CHARS)));
    const tooLong = await post(escaped(MAX_TEXT_CHARS + 1));
    assert.equal(tooLong.status, 413);
    assert.equal(((await tooLong.json()) as { error: string }).error, "text_too_long");
  });

  test("a huge body is refused (413, or the connection is cut)", async () => {
    // The server stops reading after MAX_BODY_BYTES (~31 KB), so the client may see either the 413 or a reset connection.
    const outcome = await post(JSON.stringify({ text: "x".repeat(40_000) })).then((r) => r.status, () => "reset");
    assert.ok(outcome === 413 || outcome === "reset", String(outcome));
  });

  test("port argument is validated", () => {
    assert.equal(parsePort(undefined), 8080);
    assert.equal(parsePort("8099"), 8099);
    for (const bad of ["abc", "", "0", "70000", "80.5", "-1", "1e3"]) assert.throws(() => parsePort(bad), /invalid port/, bad);
  });

  test("health endpoint", async () => {
    const h = await (await fetch(`${base}/health`)).json();
    assert.deepEqual(h, { status: "ok", modelVersion: model.version });
  });
});
