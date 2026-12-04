import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import type { AddressInfo } from "node:net";
import { fileURLToPath } from "node:url";
import test from "node:test";
import type { SourceVerificationAdapter } from "../src/contracts.js";
import { createAkosServer, DEFAULT_HOST } from "../src/index.js";
import {
  buildContradictionGraph,
  buildEvidenceManifest,
  createArtifactTwin,
  createVerificationReceipt,
  normalizeText,
  processInput,
  sha256,
} from "../src/pipeline.js";

const COMMIT_SHA = "a".repeat(40);
const RECORD_HASH = "b".repeat(64);
const TEST_API_KEY = "akos-runtime-test-token-0123456789abcdef";
const TEST_VERIFICATION_SECRET = "akos-verification-hmac-secret-0123456789abcdef";

test("normalization and object identity are deterministic", () => {
  assert.equal(normalizeText("  Alpha\r\n\r\n\r\nBeta  "), "Alpha\n\nBeta");

  const first = processInput({
    title: " Test Object ",
    content: "Alpha   Beta",
    sourcePointer: "user:casey",
  });
  const second = processInput({
    title: "Test Object",
    content: "Alpha Beta",
    sourcePointer: "user:casey",
  });

  assert.equal(first.objectId, second.objectId);
  assert.equal(first.idempotencyKey, second.idempotencyKey);
});

test("a mutable GitHub-looking pointer cannot self-promote and fails G4_verification_authority", () => {
  const object = processInput({
    title: "Mutable source",
    content: "Unverified content",
    sourcePointer: "github:GlacierEQ/AKOS:main/runtime/src/index.ts",
    sourceClass: "authenticated_repository",
    verificationStatus: "verified_record",
  });

  assert.equal(object.verificationStatus, "unresolved");
  assert.equal(object.disposition, "MANUAL_REVIEW");
  assert.equal(object.lifecycleState, "L2");
  assert.ok(object.gatesFailed.includes("G4_verification_authority"));
});

test("caller-supplied immutable pointers without verification proof downgrade to user_assertion and MANUAL_REVIEW", () => {
  const repoObject = processInput({
    title: "Invented commit pointer",
    content: "Fabricated repository claim",
    sourcePointer: `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/index.ts`,
    sourceClass: "authenticated_repository",
    verificationStatus: "verified_record",
    objectType: "system_architecture",
  });

  assert.equal(repoObject.verificationStatus, "user_assertion");
  assert.equal(repoObject.disposition, "MANUAL_REVIEW");
  assert.equal(repoObject.lifecycleState, "L2");
  assert.ok(repoObject.gatesFailed.includes("G4_verification_authority"));
  assert.throws(
    () => createArtifactTwin(repoObject, { courtFacing: true }),
    /verified_record/,
  );

  const courtObject = processInput({
    title: "Invented court pointer",
    content: "Unauthenticated docket assertion",
    sourcePointer: `court:1FDV-23-0001009/Dkt.215#sha256:${RECORD_HASH}`,
    sourceClass: "primary_record",
    verificationStatus: "verified_record",
    objectType: "evidence_record",
    caseId: "1FDV-23-0001009",
    courtFacing: true,
  });

  assert.equal(courtObject.verificationStatus, "user_assertion");
  assert.equal(courtObject.disposition, "MANUAL_REVIEW");
  assert.equal(courtObject.lifecycleState, "L2");
  assert.ok(courtObject.gatesFailed.includes("G4_verification_authority"));
  assert.ok(courtObject.gatesFailed.includes("G6_legal_safe"));
  assert.throws(
    () => createArtifactTwin(courtObject, { courtFacing: true }),
    /verified_record/,
  );
});

test("trusted source adapter promotes authentic matching content and rejects tampered or unknown sources", () => {
  const authenticRepoContent = "Repository-backed content";
  const authenticCourtContent = "Authenticated docket fact";
  const repoPointer = `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/index.ts`;
  const courtPointer = `court:1FDV-23-0001009/Dkt.215#sha256:${RECORD_HASH}`;

  const adapter: SourceVerificationAdapter = {
    verifySource({ sourceClass, sourcePointer }) {
      if (sourceClass === "authenticated_repository" && sourcePointer === repoPointer) {
        return {
          verified: true,
          normalizedContentSha256: sha256(normalizeText(authenticRepoContent)),
          verifierId: "github-commit-store",
        };
      }
      if (sourceClass === "primary_record" && sourcePointer === courtPointer) {
        return {
          verified: true,
          normalizedContentSha256: sha256(normalizeText(authenticCourtContent)),
          sourceBytesSha256: RECORD_HASH,
          verifierId: "court-evidence-vault",
        };
      }
      return null;
    },
  };

  const promotedRepo = processInput(
    {
      title: "Committed source",
      content: authenticRepoContent,
      sourcePointer: repoPointer,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
      objectType: "system_architecture",
    },
    { sourceAdapters: [adapter] },
  );
  assert.equal(promotedRepo.verificationStatus, "verified_record");
  assert.equal(promotedRepo.disposition, "PROMOTE");
  assert.equal(promotedRepo.pillar, "P4");
  assert.equal(promotedRepo.lifecycleState, "L3");
  assert.ok(promotedRepo.gatesPassed.includes("G4_verification_authority"));
  assert.equal(promotedRepo.gatesFailed.length, 0);

  const promotedCourt = processInput(
    {
      title: "Court record",
      content: authenticCourtContent,
      sourcePointer: courtPointer,
      sourceClass: "primary_record",
      verificationStatus: "verified_record",
      objectType: "evidence_record",
      caseId: "1FDV-23-0001009",
      courtFacing: true,
    },
    { sourceAdapters: { primary_record: adapter } },
  );
  assert.equal(promotedCourt.verificationStatus, "verified_record");
  assert.equal(promotedCourt.disposition, "PROMOTE");
  assert.equal(promotedCourt.pillar, "P1");
  const twin = createArtifactTwin(promotedCourt, { courtFacing: true });
  assert.match(twin.markdown, /verified_record/);

  // Negative: mismatched content for a real pointer
  const mismatchedContent = processInput(
    {
      title: "Committed source",
      content: "Attacker substituted content",
      sourcePointer: repoPointer,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
    },
    { sourceAdapters: [adapter] },
  );
  assert.equal(mismatchedContent.verificationStatus, "user_assertion");
  assert.equal(mismatchedContent.disposition, "MANUAL_REVIEW");
  assert.ok(mismatchedContent.gatesFailed.includes("G4_verification_authority"));

  // Negative: primary_record pointer #sha256 disagrees with adapter's authentic sourceBytesSha256
  const wrongDigestPointer = `court:1FDV-23-0001009/Dkt.215#sha256:${"c".repeat(64)}`;
  const wrongPointerAdapter: SourceVerificationAdapter = {
    verifySource() {
      return {
        verified: true,
        normalizedContentSha256: sha256(normalizeText(authenticCourtContent)),
        sourceBytesSha256: RECORD_HASH,
      };
    },
  };
  const mismatchedPointerDigest = processInput(
    {
      title: "Court record",
      content: authenticCourtContent,
      sourcePointer: wrongDigestPointer,
      sourceClass: "primary_record",
      verificationStatus: "verified_record",
    },
    { sourceAdapters: [wrongPointerAdapter] },
  );
  assert.equal(mismatchedPointerDigest.verificationStatus, "user_assertion");
  assert.equal(mismatchedPointerDigest.disposition, "MANUAL_REVIEW");
  assert.ok(mismatchedPointerDigest.gatesFailed.includes("G4_verification_authority"));
});

test("HMAC-authenticated verificationReceipt promotes valid records and rejects forged or tampered receipts", () => {
  const repoPointer = `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/pipeline.ts`;
  const content = "Verified pipeline implementation details";

  const validReceipt = createVerificationReceipt(
    {
      verifierId: "akos-trusted-verifier",
      sourceClass: "authenticated_repository",
      sourcePointer: repoPointer,
      content,
      issuedAt: "2026-11-28T00:00:00Z",
    },
    TEST_VERIFICATION_SECRET,
  );

  const promoted = processInput(
    {
      title: "Signed source",
      content,
      sourcePointer: repoPointer,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
      verificationReceipt: validReceipt,
      courtFacing: true,
    },
    { verificationSecret: TEST_VERIFICATION_SECRET },
  );
  assert.equal(promoted.verificationStatus, "verified_record");
  assert.equal(promoted.disposition, "PROMOTE");
  assert.equal(promoted.lifecycleState, "L3");
  assert.equal(promoted.gatesFailed.length, 0);

  // Missing server verificationSecret -> fails closed
  const missingSecret = processInput(
    {
      title: "Signed source",
      content,
      sourcePointer: repoPointer,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
      verificationReceipt: validReceipt,
    },
    { verificationSecret: undefined },
  );
  assert.equal(missingSecret.verificationStatus, "user_assertion");
  assert.equal(missingSecret.disposition, "MANUAL_REVIEW");
  assert.ok(missingSecret.gatesFailed.includes("G4_verification_authority"));

  // Forged signature -> fails closed
  const forgedSig = processInput(
    {
      title: "Signed source",
      content,
      sourcePointer: repoPointer,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
      verificationReceipt: { ...validReceipt, signature: "f".repeat(64) },
    },
    { verificationSecret: TEST_VERIFICATION_SECRET },
  );
  assert.equal(forgedSig.verificationStatus, "user_assertion");
  assert.equal(forgedSig.disposition, "MANUAL_REVIEW");
  assert.ok(forgedSig.gatesFailed.includes("G4_verification_authority"));

  // Tampered content -> fails closed
  const tamperedContent = processInput(
    {
      title: "Signed source",
      content: `${content} (modified)`,
      sourcePointer: repoPointer,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
      verificationReceipt: validReceipt,
    },
    { verificationSecret: TEST_VERIFICATION_SECRET },
  );
  assert.equal(tamperedContent.verificationStatus, "user_assertion");
  assert.equal(tamperedContent.disposition, "MANUAL_REVIEW");
  assert.ok(tamperedContent.gatesFailed.includes("G4_verification_authority"));

  // Mismatched pointer -> fails closed
  const mismatchedPointer = processInput(
    {
      title: "Signed source",
      content,
      sourcePointer: `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/other.ts`,
      sourceClass: "authenticated_repository",
      verificationStatus: "verified_record",
      verificationReceipt: validReceipt,
    },
    { verificationSecret: TEST_VERIFICATION_SECRET },
  );
  assert.equal(mismatchedPointer.verificationStatus, "user_assertion");
  assert.equal(mismatchedPointer.disposition, "MANUAL_REVIEW");
  assert.ok(mismatchedPointer.gatesFailed.includes("G4_verification_authority"));
});

test("recursive secret scanning quarantines secrets across all metadata fields and returns a strictly redacted envelope", () => {
  const ghSecret = `ghp_${"x".repeat(32)}`;
  const patSecret = `github_pat_${"A1_".repeat(10)}`;
  const anthropicSecret = `sk-ant-api03-${"z".repeat(24)}`;
  const awsSecret = `${"AKIA"}${"IOSFODNN7EXAMPLE"}`;
  const slackSecret = `xoxb-${"1234567890-abcdef"}`;
  const jwtSecret = ["eyJhbGciOiJIUzI1NiJ9", "eyJzdWIiOiIxMjM0NTY3ODkwIn0", "c2lnbmF0dXJlX3Rva2Vu"].join(".");

  // 1. Secret hidden inside tags + sensitive caller metadata in actors/caseId/eventDate/objectType
  const tagQuarantined = processInput({
    title: "Normal looking title",
    content: "Benign body text",
    sourcePointer: "chat:import-1",
    objectType: `custom_leak_${awsSecret}`,
    caseId: "CASE-SENSITIVE-999",
    eventDate: "2026-11-28",
    actors: ["Sensitive Witness Name"],
    tags: ["benign", patSecret],
  });

  assert.equal(tagQuarantined.disposition, "QUARANTINE");
  assert.equal(tagQuarantined.pillar, "P9");
  assert.equal(tagQuarantined.lifecycleState, "L1");
  assert.equal(tagQuarantined.objectType, "quarantined_object");
  assert.equal(tagQuarantined.title, "[REDACTED: secret-bearing object]");
  assert.equal(tagQuarantined.content, "[REDACTED: secret-bearing content quarantined]");
  assert.ok(tagQuarantined.sourcePointer.startsWith("secret_ref:"));
  assert.deepEqual(tagQuarantined.actors, []);
  assert.deepEqual(tagQuarantined.tags, []);
  assert.equal("caseId" in tagQuarantined, false);
  assert.equal("eventDate" in tagQuarantined, false);
  const serializedTagObj = JSON.stringify(tagQuarantined);
  assert.ok(!serializedTagObj.includes(patSecret));
  assert.ok(!serializedTagObj.includes(awsSecret));
  assert.ok(!serializedTagObj.includes("CASE-SENSITIVE-999"));
  assert.ok(!serializedTagObj.includes("Sensitive Witness Name"));
  assert.ok(!serializedTagObj.includes("2026-11-28"));
  assert.throws(() => createArtifactTwin(tagQuarantined), /Quarantined objects/);

  // 2. Secret hidden inside actors, caseId, eventDate, objectType, or verificationReceipt individually
  const fieldCases: Array<{ label: string; patch: Partial<Parameters<typeof processInput>[0]> }> = [
    { label: "actors", patch: { actors: [anthropicSecret], objectType: "evidence_record" } },
    { label: "caseId", patch: { caseId: `case-${slackSecret}` } },
    { label: "eventDate", patch: { eventDate: `2026-01-01 ${jwtSecret}` } },
    { label: "objectType", patch: { objectType: `type_${ghSecret}` } },
    {
      label: "verificationReceipt",
      patch: {
        verificationReceipt: {
          verifierId: `verifier_${ghSecret}`,
          sourceClass: "authenticated_repository",
          sourcePointer: `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/index.ts`,
          contentSha256: "0".repeat(64),
          issuedAt: "2026-11-28T00:00:00Z",
          signature: "0".repeat(64),
        },
      },
    },
  ];

  for (const { label, patch } of fieldCases) {
    const result = processInput({
      title: `Check ${label}`,
      content: "Clean content",
      sourcePointer: "user:test",
      tags: ["metadata-must-not-echo"],
      ...patch,
    });
    assert.equal(result.disposition, "QUARANTINE", `expected quarantine for ${label}`);
    assert.deepEqual(result.actors, []);
    assert.deepEqual(result.tags, []);
    assert.equal("caseId" in result, false);
    assert.equal("eventDate" in result, false);
    if (label === "actors") {
      assert.equal(result.objectType, "evidence_record");
    } else if (label === "objectType") {
      assert.equal(result.objectType, "quarantined_object");
    }
    for (const secret of [ghSecret, anthropicSecret, slackSecret, jwtSecret, "metadata-must-not-echo"]) {
      assert.ok(!JSON.stringify(result).includes(secret), `leaked secret/metadata in ${label}`);
    }
  }
});

test("court-facing artifacts reject unresolved sources", () => {
  const object = processInput({
    title: "Unresolved declaration",
    content: "User-provided narrative",
    sourcePointer: "user:casey",
    sourceClass: "user_submission",
    verificationStatus: "user_assertion",
    courtFacing: true,
  });

  assert.equal(object.disposition, "MANUAL_REVIEW");
  assert.ok(object.gatesFailed.includes("G6_legal_safe"));
  assert.throws(
    () => createArtifactTwin(object, { courtFacing: true }),
    /verified_record/,
  );
});

test("evidence manifest is stable across order and duplicate inputs", () => {
  const first = processInput({ title: "A", content: "One", sourcePointer: "user:a" });
  const second = processInput({ title: "B", content: "Two", sourcePointer: "user:b" });

  assert.equal(
    buildEvidenceManifest([first, second, first]),
    buildEvidenceManifest([second, first]),
  );
});

test("contradiction graph emits explicit conflict edges", () => {
  const edges = buildContradictionGraph([
    {
      claimId: "claim-1",
      subject: "Dkt. 193",
      predicate: "custody-holder",
      value: "Plaintiff",
      sourceObjectId: "object-1",
    },
    {
      claimId: "claim-2",
      subject: "dkt. 193",
      predicate: "custody-holder",
      value: "Defendant",
      sourceObjectId: "object-2",
    },
  ]);

  assert.deepEqual(edges, [
    {
      leftClaimId: "claim-1",
      rightClaimId: "claim-2",
      reason: "Conflicting values for Dkt. 193.custody-holder",
    },
  ]);
});

test("HTTP surface fails closed without configured API key and rejects unauthenticated /execute before parsing body", async () => {
  const unconfiguredServer = createAkosServer({ apiKey: undefined });
  await new Promise<void>((resolve) => unconfiguredServer.listen(0, "127.0.0.1", resolve));

  try {
    const address = unconfiguredServer.address() as AddressInfo;
    const baseUrl = `http://127.0.0.1:${address.port}`;

    const health = await fetch(`${baseUrl}/health`);
    assert.equal(health.status, 200);

    const res503 = await fetch(`${baseUrl}/execute`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${TEST_API_KEY}`,
        "content-type": "application/json",
      },
      body: "{not-valid-json",
    });
    assert.equal(res503.status, 503);
    const body503 = await res503.json() as { error: string };
    assert.equal(body503.error, "runtime_auth_unconfigured");
  } finally {
    await new Promise<void>((resolve, reject) => {
      unconfiguredServer.close((error) => error ? reject(error) : resolve());
    });
  }

  const server = createAkosServer({
    apiKey: TEST_API_KEY,
    verificationSecret: TEST_VERIFICATION_SECRET,
  });
  await new Promise<void>((resolve) => server.listen(0, "127.0.0.1", resolve));

  try {
    const address = server.address() as AddressInfo;
    const baseUrl = `http://127.0.0.1:${address.port}`;

    // Missing credentials -> 401 before JSON parse
    const noAuth = await fetch(`${baseUrl}/execute`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: "{malformed-json",
    });
    assert.equal(noAuth.status, 401);
    assert.deepEqual(await noAuth.json(), { error: "unauthorized" });

    // Wrong token -> 401 before JSON parse
    const wrongAuth = await fetch(`${baseUrl}/execute`, {
      method: "POST",
      headers: {
        authorization: "Bearer wrong-token",
        "content-type": "application/json",
      },
      body: "{malformed-json",
    });
    assert.equal(wrongAuth.status, 401);

    // Authenticated without verification proof -> MANUAL_REVIEW, no high-trust twin
    const unverifiedExec = await fetch(`${baseUrl}/execute`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${TEST_API_KEY}`,
        "content-type": "application/json",
      },
      body: JSON.stringify({
        title: "Unproven commit pointer",
        content: "Unverified repository content",
        sourcePointer: `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/index.ts`,
        sourceClass: "authenticated_repository",
        verificationStatus: "verified_record",
      }),
    });
    assert.equal(unverifiedExec.status, 200);
    const unverifiedPayload = await unverifiedExec.json() as {
      object: { disposition: string; verificationStatus: string; gatesFailed: string[] };
      artifactTwin: unknown;
    };
    assert.equal(unverifiedPayload.object.disposition, "MANUAL_REVIEW");
    assert.equal(unverifiedPayload.object.verificationStatus, "user_assertion");
    assert.ok(unverifiedPayload.object.gatesFailed.includes("G4_verification_authority"));
    assert.equal(unverifiedPayload.artifactTwin, null);

    // Authenticated courtFacing without verification proof -> 422 denied
    const deniedCourt = await fetch(`${baseUrl}/execute`, {
      method: "POST",
      headers: {
        "x-akos-api-key": TEST_API_KEY,
        "content-type": "application/json",
      },
      body: JSON.stringify({
        title: "Unproven court submission",
        content: "Unverified assertion",
        sourcePointer: `court:1FDV-23-0001009/Dkt.215#sha256:${RECORD_HASH}`,
        sourceClass: "primary_record",
        verificationStatus: "verified_record",
        courtFacing: true,
      }),
    });
    assert.equal(deniedCourt.status, 422);
    const deniedBody = await deniedCourt.json() as {
      error: string;
      object: { disposition: string; gatesFailed: string[] };
      artifactTwin: unknown;
    };
    assert.equal(deniedBody.error, "court_facing_requires_verified_record");
    assert.equal(deniedBody.object.disposition, "MANUAL_REVIEW");
    assert.ok(deniedBody.object.gatesFailed.includes("G6_legal_safe"));
    assert.equal(deniedBody.artifactTwin, null);

    // Authenticated WITH valid HMAC verificationReceipt -> 200 PROMOTE + artifactTwin
    const repoPointer = `github:GlacierEQ/AKOS@${COMMIT_SHA}:runtime/src/index.ts`;
    const content = "Repository-backed content";
    const receipt = createVerificationReceipt(
      {
        verifierId: "ci-receipt-signer",
        sourceClass: "authenticated_repository",
        sourcePointer: repoPointer,
        content,
      },
      TEST_VERIFICATION_SECRET,
    );

    const verifiedExec = await fetch(`${baseUrl}/execute`, {
      method: "POST",
      headers: {
        authorization: `Bearer ${TEST_API_KEY}`,
        "content-type": "application/json",
      },
      body: JSON.stringify({
        title: "Committed source",
        content,
        sourcePointer: repoPointer,
        sourceClass: "authenticated_repository",
        verificationStatus: "verified_record",
        verificationReceipt: receipt,
        courtFacing: true,
      }),
    });
    assert.equal(verifiedExec.status, 200);
    const verifiedPayload = await verifiedExec.json() as {
      object: { disposition: string; verificationStatus: string };
      manifestRoot: string;
      artifactTwin: { markdown: string } | null;
    };
    assert.equal(verifiedPayload.object.disposition, "PROMOTE");
    assert.equal(verifiedPayload.object.verificationStatus, "verified_record");
    assert.match(verifiedPayload.manifestRoot, /^[a-f0-9]{64}$/);
    assert.ok(verifiedPayload.artifactTwin !== null);
  } finally {
    await new Promise<void>((resolve, reject) => {
      server.close((error) => error ? reject(error) : resolve());
    });
  }
});

test("CLI entrypoint binds to 127.0.0.1 by default when HOST is unset", async () => {
  assert.equal(DEFAULT_HOST, "127.0.0.1");

  const entryPath = fileURLToPath(new URL("../src/index.ts", import.meta.url));
  const tsxBin = fileURLToPath(new URL("../../node_modules/.bin/tsx", import.meta.url));

  const env: NodeJS.ProcessEnv = { ...process.env, PORT: "0" };
  delete env.HOST;

  const startedLog = await new Promise<{ host: string; port: number }>((resolve, reject) => {
    const child = spawn(tsxBin, [entryPath], {
      env,
      stdio: ["ignore", "pipe", "pipe"],
    });
    const timer = setTimeout(() => {
      child.kill("SIGKILL");
      reject(new Error("Timed out waiting for runtime entrypoint startup log"));
    }, 5000);

    let buffer = "";
    child.stdout.on("data", (chunk: Buffer) => {
      buffer += chunk.toString("utf8");
      const newlineIndex = buffer.indexOf("\n");
      if (newlineIndex !== -1) {
        clearTimeout(timer);
        const line = buffer.slice(0, newlineIndex).trim();
        child.kill("SIGTERM");
        try {
          resolve(JSON.parse(line) as { host: string; port: number });
        } catch (err) {
          reject(err);
        }
      }
    });
    child.on("error", (err) => {
      clearTimeout(timer);
      reject(err);
    });
  });

  assert.equal(startedLog.host, "127.0.0.1");
});
