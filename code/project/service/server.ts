// A tiny HTTP service around the model. Run:  node code/project/service/server.ts [port]
// POST /route  {"text": "..."}  ->  {"p": 0.93, "route": "support", "modelVersion": "1.0.0"}
// GET  /health ->  {"status": "ok", "modelVersion": "1.0.0"}
import { createServer, type Server } from "node:http";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { TriageModel } from "./router.ts";

const MAX_BODY_BYTES = 16 * 1024; // protects memory: a comment is never this big
const MAX_TEXT_CHARS = 5000;

function send(res: import("node:http").ServerResponse, status: number, body: unknown): void {
  const data = JSON.stringify(body);
  res.writeHead(status, { "content-type": "application/json; charset=utf-8", "content-length": Buffer.byteLength(data) });
  res.end(data);
}

export function createService(model: TriageModel): Server {
  const server = createServer((req, res) => {
    if (req.url === "/health" && req.method === "GET") return send(res, 200, { status: "ok", modelVersion: model.version });
    if (req.url !== "/route") return send(res, 404, { error: "not_found" });
    if (req.method !== "POST") return send(res, 405, { error: "method_not_allowed" });
    if (!(req.headers["content-type"] ?? "").startsWith("application/json")) return send(res, 415, { error: "json_required" });

    const chunks: Buffer[] = [];
    let size = 0;
    let rejected = false;
    req.on("data", (c: Buffer) => {
      size += c.length;
      if (size > MAX_BODY_BYTES && !rejected) {
        rejected = true;
        send(res, 413, { error: "body_too_large" });
        req.destroy(); // stop reading: never buffer an unbounded body
      } else if (!rejected) chunks.push(c);
    });
    req.on("end", () => {
      if (rejected) return;
      let body: unknown;
      try {
        body = JSON.parse(Buffer.concat(chunks).toString("utf8"));
      } catch {
        return send(res, 400, { error: "invalid_json" });
      }
      const text = (body as { text?: unknown } | null)?.text;
      if (typeof text !== "string") return send(res, 422, { error: "text_must_be_a_string" });
      if (text.length > MAX_TEXT_CHARS) return send(res, 413, { error: "text_too_long" });
      send(res, 200, model.route(text)); // pure function of the text: retries and duplicates are harmless
    });
  });
  server.requestTimeout = 5000; // never wait forever for a slow client
  server.headersTimeout = 3000;
  return server;
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  const here = dirname(fileURLToPath(import.meta.url));
  const model = TriageModel.load(process.env.MODEL_PATH ?? join(here, "..", "..", "..", "outputs", "project", "model.json"));
  const port = Number(process.argv[2] ?? 8080);
  const server = createService(model).listen(port, () => console.log(`triage service on :${port}, model ${model.version}`));
  process.on("SIGTERM", () => server.close(() => process.exit(0))); // finish running requests, then stop
}
