// A tiny HTTP service around the model. Run:  node code/project/service/server.ts [port]
//   port        optional, 1..65535, default 8080
//   MODEL_PATH  optional environment variable: path of model.json (default: outputs/project/model.json)
// POST /route  {"text": "..."}  ->  {"p": 0.93, "route": "support", "modelVersion": "1.0.0"}
// GET  /health ->  {"status": "ok", "modelVersion": "1.0.0"}
// Stop with Ctrl+C (SIGINT) or SIGTERM: running requests finish, then the process exits.
import { createServer, type Server, type ServerResponse } from "node:http";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { TriageModel } from "./router.ts";

export const MAX_TEXT_CHARS = 5000;
// The body cap follows the text cap: in the worst case every UTF-16 unit of the text is sent as a
// \uXXXX escape (6 bytes; json.dump does this to every Persian letter), plus room for the JSON around it.
export const MAX_BODY_BYTES = MAX_TEXT_CHARS * 6 + 1024; // protects memory without rejecting a valid comment

function send(res: ServerResponse, status: number, body: unknown, headers: Record<string, string> = {}): void {
  const data = JSON.stringify(body);
  res.writeHead(status, { "content-type": "application/json; charset=utf-8", "content-length": Buffer.byteLength(data), ...headers });
  res.end(data);
}

export function createService(model: TriageModel): Server {
  const server = createServer((req, res) => {
    const path = (req.url ?? "").split("?")[0]; // the query string is not part of the route
    if (path === "/health") {
      if (req.method !== "GET") return send(res, 405, { error: "method_not_allowed" }, { allow: "GET" });
      return send(res, 200, { status: "ok", modelVersion: model.version });
    }
    if (path !== "/route") return send(res, 404, { error: "not_found" });
    if (req.method !== "POST") return send(res, 405, { error: "method_not_allowed" }, { allow: "POST" });
    // Media type only: case-insensitive, parameters (charset) ignored, "application/jsonp" is not JSON.
    const mediaType = (req.headers["content-type"] ?? "").split(";")[0].trim().toLowerCase();
    if (mediaType !== "application/json") return send(res, 415, { error: "json_required" });

    const chunks: Buffer[] = [];
    let size = 0;
    let rejected = false;
    req.on("error", () => {
      rejected = true; // the client reset or aborted the connection: nobody is left to answer
      chunks.length = 0;
    });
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

// Strict port parsing: Number("abc") would be NaN and Number("") 0 (a random port), so validate the text.
export function parsePort(arg: string | undefined): number {
  const text = arg ?? "8080";
  const port = /^\d{1,5}$/.test(text) ? Number(text) : NaN;
  if (!(port >= 1 && port <= 65535)) throw new Error(`invalid port ${JSON.stringify(text)}: use a whole number from 1 to 65535`);
  return port;
}

const isMain = process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1];
if (isMain) {
  const fail = (message: string): never => {
    console.error(`error: ${message}`);
    process.exit(2);
  };
  const here = dirname(fileURLToPath(import.meta.url));
  const modelPath = process.env.MODEL_PATH ?? join(here, "..", "..", "..", "outputs", "project", "model.json");
  let port = 8080;
  try {
    port = parsePort(process.argv[2]);
  } catch (e) {
    fail((e as Error).message);
  }
  let model: TriageModel | undefined;
  try {
    model = TriageModel.load(modelPath);
  } catch (e) {
    fail(`cannot load the model from ${modelPath} (${(e as Error).message}). Run p06_package.py first or set MODEL_PATH.`);
  }
  const server = createService(model as TriageModel);
  server.on("error", (e: NodeJS.ErrnoException) => fail(`cannot listen on port ${port}: ${e.code ?? e.message}`));
  server.listen(port, () => console.log(`triage service on :${port}, model ${(model as TriageModel).version}`));

  // Graceful shutdown on Ctrl+C (SIGINT) and SIGTERM: stop accepting, finish running requests, then exit.
  let stopping = false;
  const shutdown = (signal: string): void => {
    if (stopping) return process.exit(1); // second signal: stop now
    stopping = true;
    console.log(`${signal} received, finishing running requests`);
    server.close(() => process.exit(0));
    server.closeIdleConnections();
    setTimeout(() => process.exit(1), 10_000).unref(); // a stuck request must not block shutdown forever
  };
  process.on("SIGTERM", () => shutdown("SIGTERM"));
  process.on("SIGINT", () => shutdown("SIGINT"));
}
