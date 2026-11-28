import { createHash, timingSafeEqual } from "node:crypto";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { pathToFileURL } from "node:url";
import type { AkosServerOptions } from "./contracts.js";
import {
  buildEvidenceManifest,
  createArtifactTwin,
  parsePipelineInput,
  processInput,
} from "./pipeline.js";

export const DEFAULT_HOST = "127.0.0.1";
const DEFAULT_PORT = 8787;
const MAX_BODY_BYTES = 1_048_576;

export const ACTIVE_PISTONS = [
  "M2_REDACTION_AND_SECRET_GUARD",
  "***REMOVED***",
  "M4_VERIFICATION_AND_PROVENANCE",
  "M6_CONTRADICTION_GRAPH",
  "M7_EVIDENCE_MANIFEST",
  "M8_DOCUMENT_GENERATOR",
  "M11_HEALTH_AND_AUDIT",
] as const;

function writeJson(
  response: ServerResponse,
  statusCode: number,
  value: unknown,
  extraHeaders?: Record<string, string>,
): void {
  response.writeHead(statusCode, {
    "content-type": "application/json; charset=utf-8",
    "cache-control": "no-store",
    "x-content-type-options": "nosniff",
    ...extraHeaders,
  });
  response.end(JSON.stringify(value));
}

function constantTimeSecretEqual(supplied: string, expected: string): boolean {
  if (supplied.length === 0 || expected.length === 0) {
    return false;
  }
  const leftDigest = createHash("sha256").update(supplied, "utf8").digest();
  const rightDigest = createHash("sha256").update(expected, "utf8").digest();
  return timingSafeEqual(leftDigest, rightDigest);
}

function authenticateExecuteRequest(
  request: IncomingMessage,
  configuredApiKey: string,
): boolean {
  const authHeader = request.headers.authorization;
  const apiKeyHeader = request.headers["x-akos-api-key"];

  let bearerToken: string | undefined;
  if (authHeader !== undefined) {
    const match = authHeader.match(/^Bearer\s+(\S+)$/i);
    if (!match?.[1]) {
      return false;
    }
    bearerToken = match[1];
  }

  let headerToken: string | undefined;
  if (apiKeyHeader !== undefined) {
    if (Array.isArray(apiKeyHeader)) {
      return false;
    }
    const trimmed = apiKeyHeader.trim();
    if (trimmed.length === 0) {
      return false;
    }
    headerToken = trimmed;
  }

  if (bearerToken === undefined && headerToken === undefined) {
    return false;
  }
  if (bearerToken !== undefined && !constantTimeSecretEqual(bearerToken, configuredApiKey)) {
    return false;
  }
  if (headerToken !== undefined && !constantTimeSecretEqual(headerToken, configuredApiKey)) {
    return false;
  }
  return true;
}

export function createAkosServer(options?: AkosServerOptions) {
  return createServer((request, response) => {
    const pathname = new URL(request.url ?? "/", "http://akos.local").pathname;

    if (request.method === "GET" && pathname === "/health") {
      writeJson(response, 200, {
        status: "ok",
        service: "akos-runtime",
        version: "0.3.0",
        pistons: ACTIVE_PISTONS.length,
      });
      return;
    }

    if (request.method === "GET" && pathname === "/pistons") {
      writeJson(response, 200, { pistons: ACTIVE_PISTONS });
      return;
    }

    if (request.method === "POST" && pathname === "/execute") {
      const configuredApiKey = options && "apiKey" in options
        ? options.apiKey
        : process.env.AKOS_RUNTIME_API_KEY;

      if (typeof configuredApiKey !== "string" || configuredApiKey.trim().length === 0) {
        writeJson(
          response,
          503,
          { error: "runtime_auth_unconfigured" },
          { connection: "close" },
        );
        return;
      }

      if (!authenticateExecuteRequest(request, configuredApiKey)) {
        writeJson(
          response,
          401,
          { error: "unauthorized" },
          { connection: "close" },
        );
        return;
      }

      const chunks: Buffer[] = [];
      let receivedBytes = 0;
      let rejected = false;

      request.on("data", (chunk: Buffer | string) => {
        if (rejected) return;
        const buffer = Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk);
        receivedBytes += buffer.byteLength;
        if (receivedBytes > MAX_BODY_BYTES) {
          rejected = true;
          writeJson(
            response,
            413,
            { error: "payload_too_large", maxBytes: MAX_BODY_BYTES },
            { connection: "close" },
          );
          request.destroy();
          return;
        }
        chunks.push(buffer);
      });

      request.on("end", () => {
        if (rejected || response.writableEnded) return;
        try {
          const parsed = JSON.parse(Buffer.concat(chunks).toString("utf8")) as unknown;
          const input = parsePipelineInput(parsed);
          const object = processInput(input, options);
          const manifestRoot = buildEvidenceManifest([object]);

          if (input.courtFacing === true && object.verificationStatus !== "verified_record") {
            writeJson(response, 422, {
              error: "court_facing_requires_verified_record",
              object,
              manifestRoot,
              artifactTwin: null,
            });
            return;
          }

          const artifactTwin = object.disposition === "PROMOTE"
            ? createArtifactTwin(object, { courtFacing: input.courtFacing === true })
            : null;

          writeJson(response, 200, {
            object,
            manifestRoot,
            artifactTwin,
          });
        } catch (error) {
          writeJson(response, 400, {
            error: error instanceof Error ? error.message : "invalid_request",
          });
        }
      });

      request.on("error", (error) => {
        if (!response.writableEnded) {
          writeJson(response, 400, { error: error.message });
        }
      });
      return;
    }

    writeJson(response, 404, { error: "not_found" });
  });
}

export * from "./contracts.js";
export * from "./pipeline.js";

const entrypoint = process.argv[1];
if (entrypoint && import.meta.url === pathToFileURL(entrypoint).href) {
  const port = Number(process.env.PORT ?? DEFAULT_PORT);
  const host = process.env.HOST ?? DEFAULT_HOST;
  const server = createAkosServer();
  server.listen(port, host, () => {
    console.log(JSON.stringify({ event: "akos_runtime_started", host, port, version: "0.3.0" }));
  });
}
