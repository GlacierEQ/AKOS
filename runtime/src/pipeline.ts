import { createHash, createHmac, timingSafeEqual } from "node:crypto";
import type {
  AkosObject,
  ArtifactOptions,
  ArtifactTwin,
  Claim,
  ContradictionEdge,
  Pillar,
  PipelineExecutionOptions,
  PipelineInput,
  SourceAdapterRegistry,
  SourceClass,
  SourceVerificationAdapter,
  VerificationReceipt,
  VerificationStatus,
} from "./contracts.js";

const SECRET_PATTERNS: ReadonlyArray<{ name: string; pattern: RegExp }> = [
  {
    name: "github_token",
    pattern: /(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})/g,
  },
  {
    name: "anthropic_key",
    pattern: /sk-ant-[A-Za-z0-9_-]{16,}/g,
  },
  {
    name: "openai_key",
    pattern: /sk-(?!ant-)[A-Za-z0-9_-]{20,}/g,
  },
  {
    name: "aws_access_key",
    pattern: /(?:AKIA|ASIA)[0-9A-Z]{16}/g,
  },
  {
    name: "slack_token",
    pattern: /xox[baprs]-[A-Za-z0-9-]{10,}/g,
  },
  {
    name: "private_key",
    pattern: /-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----/g,
  },
  {
    name: "jwt_token",
    pattern: /eyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}/g,
  },
  {
    name: "named_credential",
    pattern:
      /(?:api[_-]?key|secret[_-]?key|access[_-]?token|auth[_-]?token|client[_-]?secret|token|password|passwd|pwd)\s*[:=]\s*[^\s]+/gi,
  },
];

const VERIFIED_SOURCE_CLASSES = new Set<SourceClass>([
  "primary_record",
  "authenticated_repository",
]);

const ALLOWED_SOURCE_CLASSES = new Set<SourceClass>([
  "primary_record",
  "authenticated_repository",
  "derivative",
  "user_submission",
  "unknown",
]);

const ALLOWED_VERIFICATION_STATUSES = new Set<VerificationStatus>([
  "verified_record",
  "user_assertion",
  "inference",
  "draft_strategy",
  "unresolved",
]);

const ALLOWED_PILLARS = new Set<Pillar>([
  "P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7", "P8", "P9",
]);

const SAFE_QUARANTINE_OBJECT_TYPES = new Set<string>([
  "knowledge_object",
  "evidence_record",
  "system_architecture",
  "task_item",
  "communication_record",
]);

const HEX_SHA256_RE = /^[a-f0-9]{64}$/i;

export function sha256(value: string): string {
  return createHash("sha256").update(value, "utf8").digest("hex");
}

export function normalizeText(value: string): string {
  return value
    .normalize("NFKC")
    .replace(/\r\n/g, "\n")
    .replace(/[ \t]+/g, " ")
    .replace(/\n{3,}/g, "\n\n")
    .trim();
}

function normalizeList(values: readonly string[] | undefined): string[] {
  return [...new Set((values ?? []).map(normalizeText).filter(Boolean))].sort();
}

export function scanSecretFingerprints(value: string): string[] {
  const candidates = [value, normalizeText(value)];
  const fingerprints: string[] = [];
  for (const candidate of candidates) {
    for (const { name, pattern } of SECRET_PATTERNS) {
      for (const match of candidate.matchAll(pattern)) {
        const matched = match[0];
        if (matched) {
          fingerprints.push(`${name}:${sha256(matched).slice(0, 16)}`);
        }
      }
    }
  }
  return [...new Set(fingerprints)].sort();
}

export function containsSecret(value: string): boolean {
  return scanSecretFingerprints(value).length > 0;
}

function collectInputStrings(value: unknown, seen = new WeakSet<object>()): string[] {
  if (typeof value === "string") {
    return [value];
  }
  if (Array.isArray(value)) {
    if (seen.has(value)) return [];
    seen.add(value);
    return value.flatMap((entry) => collectInputStrings(entry, seen));
  }
  if (typeof value === "object" && value !== null) {
    if (seen.has(value)) return [];
    seen.add(value);
    const strings: string[] = [];
    for (const [key, entry] of Object.entries(value)) {
      strings.push(key);
      strings.push(...collectInputStrings(entry, seen));
    }
    return strings;
  }
  return [];
}

function scanObjectSecretFingerprints(value: unknown): string[] {
  const fingerprints = collectInputStrings(value).flatMap((entry) => scanSecretFingerprints(entry));
  return [...new Set(fingerprints)].sort();
}

export function hasImmutableSourcePointer(sourceClass: SourceClass, sourcePointer: string): boolean {
  if (sourceClass === "authenticated_repository") {
    return /^github:[^@\s]+@[a-f0-9]{40}(?::[^\s]+)?$/i.test(sourcePointer);
  }
  if (sourceClass === "primary_record") {
    return /^(?:court|evidence):.+#sha256:[a-f0-9]{64}$/i.test(sourcePointer)
      || /^sha256:[a-f0-9]{64}$/i.test(sourcePointer);
  }
  return false;
}

function extractPrimaryRecordDigest(sourcePointer: string): string | null {
  const match = sourcePointer.match(/(?:^|#)sha256:([a-f0-9]{64})$/i);
  return match?.[1]?.toLowerCase() ?? null;
}

function constantTimeHexSha256Equal(leftHex: string, rightHex: string): boolean {
  if (!HEX_SHA256_RE.test(leftHex) || !HEX_SHA256_RE.test(rightHex)) {
    return false;
  }
  const left = Buffer.from(leftHex.toLowerCase(), "hex");
  const right = Buffer.from(rightHex.toLowerCase(), "hex");
  return left.byteLength === 32 && right.byteLength === 32 && timingSafeEqual(left, right);
}

export function computeVerificationReceiptSignature(
  receipt: Omit<VerificationReceipt, "signature">,
  secret: string,
): string {
  const canonicalPayload = `akos-verification-receipt:v1:${JSON.stringify([
    receipt.verifierId.trim(),
    receipt.sourceClass,
    receipt.sourcePointer.trim(),
    receipt.contentSha256.trim().toLowerCase(),
    receipt.issuedAt.trim(),
  ])}`;
  return createHmac("sha256", secret).update(canonicalPayload, "utf8").digest("hex");
}

export function createVerificationReceipt(
  params: {
    verifierId: string;
    sourceClass: SourceClass;
    sourcePointer: string;
    content: string;
    issuedAt?: string;
  },
  secret: string,
): VerificationReceipt {
  if (!secret || secret.trim().length === 0) {
    throw new TypeError("verification secret must be a non-empty string");
  }
  const verifierId = requireNonEmptyString(params.verifierId, "verifierId").trim();
  const sourcePointer = requireNonEmptyString(params.sourcePointer, "sourcePointer").trim();
  const normalizedContent = normalizeText(requireNonEmptyString(params.content, "content"));
  const contentSha256 = sha256(normalizedContent);
  const issuedAt = (params.issuedAt ?? new Date().toISOString()).trim();
  const unsigned = {
    verifierId,
    sourceClass: params.sourceClass,
    sourcePointer,
    contentSha256,
    issuedAt,
  };
  return {
    ...unsigned,
    signature: computeVerificationReceiptSignature(unsigned, secret),
  };
}

function resolveCandidateAdapters(
  registry: SourceAdapterRegistry | undefined,
  sourceClass: SourceClass,
): SourceVerificationAdapter[] {
  if (!registry) return [];
  if (Array.isArray(registry)) {
    return [...registry];
  }
  const record = registry as Partial<Record<SourceClass, SourceVerificationAdapter>>;
  const match = record[sourceClass];
  return match ? [match] : [];
}

function verifyWithTrustedAdapters(params: {
  adapters: SourceVerificationAdapter[];
  sourceClass: SourceClass;
  normalizedSourcePointer: string;
  normalizedContent: string;
  normalizedContentSha256: string;
}): boolean {
  const {
    adapters,
    sourceClass,
    normalizedSourcePointer,
    normalizedContent,
    normalizedContentSha256,
  } = params;
  const pointerDigest = sourceClass === "primary_record"
    ? extractPrimaryRecordDigest(normalizedSourcePointer)
    : null;

  for (const adapter of adapters) {
    const resolution = adapter.verifySource({
      sourceClass,
      sourcePointer: normalizedSourcePointer,
      normalizedContent,
      normalizedContentSha256,
    });
    if (!resolution || resolution.verified !== true) {
      continue;
    }
    if (!constantTimeHexSha256Equal(resolution.normalizedContentSha256, normalizedContentSha256)) {
      continue;
    }
    if (sourceClass === "primary_record") {
      const authenticRecordDigest = resolution.sourceBytesSha256 ?? resolution.normalizedContentSha256;
      if (!pointerDigest || !constantTimeHexSha256Equal(pointerDigest, authenticRecordDigest)) {
        continue;
      }
    }
    return true;
  }
  return false;
}

function verifyReceiptSignatureAndClaims(params: {
  receipt: VerificationReceipt;
  sourceClass: SourceClass;
  normalizedSourcePointer: string;
  normalizedContentSha256: string;
  verificationSecret: string | undefined;
}): boolean {
  const {
    receipt,
    sourceClass,
    normalizedSourcePointer,
    normalizedContentSha256,
    verificationSecret,
  } = params;

  if (typeof verificationSecret !== "string" || verificationSecret.trim().length === 0) {
    return false;
  }
  if (receipt.verifierId.trim().length === 0 || receipt.issuedAt.trim().length === 0) {
    return false;
  }
  if (receipt.sourceClass !== sourceClass) {
    return false;
  }
  if (receipt.sourcePointer.trim() !== normalizedSourcePointer) {
    return false;
  }
  if (!constantTimeHexSha256Equal(receipt.contentSha256.trim(), normalizedContentSha256)) {
    return false;
  }
  const expectedSignature = computeVerificationReceiptSignature(receipt, verificationSecret);
  return constantTimeHexSha256Equal(receipt.signature.trim(), expectedSignature);
}

function evaluateVerificationAuthority(params: {
  input: PipelineInput;
  sourceClass: SourceClass;
  normalizedSourcePointer: string;
  normalizedContent: string;
  normalizedContentSha256: string;
  quarantined: boolean;
  options: PipelineExecutionOptions | undefined;
}): {
  verificationStatus: VerificationStatus;
  authorityVerified: boolean;
  authorityFailed: boolean;
} {
  const {
    input,
    sourceClass,
    normalizedSourcePointer,
    normalizedContent,
    normalizedContentSha256,
    quarantined,
    options,
  } = params;

  const requested: VerificationStatus = input.verificationStatus
    ?? (input.verificationReceipt ? "verified_record" : "unresolved");
  const wantsVerifiedAuthority =
    requested === "verified_record" || input.verificationReceipt !== undefined;

  if (quarantined) {
    return {
      verificationStatus: "unresolved",
      authorityVerified: false,
      authorityFailed: wantsVerifiedAuthority,
    };
  }

  if (!wantsVerifiedAuthority) {
    return {
      verificationStatus: requested,
      authorityVerified: false,
      authorityFailed: false,
    };
  }

  if (
    !VERIFIED_SOURCE_CLASSES.has(sourceClass)
    || !hasImmutableSourcePointer(sourceClass, normalizedSourcePointer)
  ) {
    return {
      verificationStatus: "unresolved",
      authorityVerified: false,
      authorityFailed: true,
    };
  }

  const adapters = resolveCandidateAdapters(options?.sourceAdapters, sourceClass);
  if (
    adapters.length > 0
    && verifyWithTrustedAdapters({
      adapters,
      sourceClass,
      normalizedSourcePointer,
      normalizedContent,
      normalizedContentSha256,
    })
  ) {
    return {
      verificationStatus: "verified_record",
      authorityVerified: true,
      authorityFailed: false,
    };
  }

  const verificationSecret = options && "verificationSecret" in options
    ? options.verificationSecret
    : process.env.AKOS_VERIFICATION_SECRET;

  if (
    input.verificationReceipt
    && verifyReceiptSignatureAndClaims({
      receipt: input.verificationReceipt,
      sourceClass,
      normalizedSourcePointer,
      normalizedContentSha256,
      verificationSecret,
    })
  ) {
    return {
      verificationStatus: "verified_record",
      authorityVerified: true,
      authorityFailed: false,
    };
  }

  return {
    verificationStatus: "user_assertion",
    authorityVerified: false,
    authorityFailed: true,
  };
}

function routePillar(input: PipelineInput, quarantined: boolean): Pillar {
  if (quarantined) return "P9";
  if (input.caseId) return "P1";

  const objectType = (input.objectType ?? "knowledge_object").toLowerCase();
  if (objectType.includes("evidence") || objectType.includes("communication")) return "P3";
  if (objectType.includes("architecture") || objectType.includes("system")) return "P4";
  if (objectType.includes("task") || objectType.includes("queue")) return "P8";
  return input.pillarHint ?? "P7";
}

function requireNonEmptyString(value: unknown, field: string): string {
  if (typeof value !== "string" || normalizeText(value).length === 0) {
    throw new TypeError(`${field} must be a non-empty string`);
  }
  return value;
}

function optionalString(value: unknown, field: string): string | undefined {
  if (value === undefined) return undefined;
  if (typeof value !== "string") throw new TypeError(`${field} must be a string`);
  const normalized = normalizeText(value);
  return normalized || undefined;
}

function optionalStringArray(value: unknown, field: string): string[] | undefined {
  if (value === undefined) return undefined;
  if (!Array.isArray(value) || value.some((item) => typeof item !== "string")) {
    throw new TypeError(`${field} must be an array of strings`);
  }
  return value as string[];
}

function parseVerificationReceipt(value: unknown): VerificationReceipt | undefined {
  if (value === undefined) return undefined;
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new TypeError("verificationReceipt must be an object");
  }
  const receipt = value as Record<string, unknown>;
  const sourceClass = requireNonEmptyString(
    receipt.sourceClass,
    "verificationReceipt.sourceClass",
  ).trim() as SourceClass;
  if (!ALLOWED_SOURCE_CLASSES.has(sourceClass)) {
    throw new TypeError("verificationReceipt.sourceClass is invalid");
  }
  return {
    verifierId: requireNonEmptyString(receipt.verifierId, "verificationReceipt.verifierId"),
    sourceClass,
    sourcePointer: requireNonEmptyString(
      receipt.sourcePointer,
      "verificationReceipt.sourcePointer",
    ),
    contentSha256: requireNonEmptyString(
      receipt.contentSha256,
      "verificationReceipt.contentSha256",
    ),
    issuedAt: requireNonEmptyString(receipt.issuedAt, "verificationReceipt.issuedAt"),
    signature: requireNonEmptyString(receipt.signature, "verificationReceipt.signature"),
  };
}

export function parsePipelineInput(value: unknown): PipelineInput {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new TypeError("request body must be a JSON object");
  }

  const record = value as Record<string, unknown>;
  const sourceClass = optionalString(record.sourceClass, "sourceClass") as SourceClass | undefined;
  const verificationStatus = optionalString(
    record.verificationStatus,
    "verificationStatus",
  ) as VerificationStatus | undefined;
  const pillarHint = optionalString(record.pillarHint, "pillarHint") as Pillar | undefined;

  if (sourceClass && !ALLOWED_SOURCE_CLASSES.has(sourceClass)) {
    throw new TypeError("sourceClass is invalid");
  }
  if (verificationStatus && !ALLOWED_VERIFICATION_STATUSES.has(verificationStatus)) {
    throw new TypeError("verificationStatus is invalid");
  }
  if (pillarHint && !ALLOWED_PILLARS.has(pillarHint)) {
    throw new TypeError("pillarHint is invalid");
  }
  if (record.courtFacing !== undefined && typeof record.courtFacing !== "boolean") {
    throw new TypeError("courtFacing must be a boolean");
  }

  const verificationReceipt = parseVerificationReceipt(record.verificationReceipt);
  const objectType = optionalString(record.objectType, "objectType");
  const caseId = optionalString(record.caseId, "caseId");
  const eventDate = optionalString(record.eventDate, "eventDate");
  const actors = optionalStringArray(record.actors, "actors");
  const tags = optionalStringArray(record.tags, "tags");

  return {
    title: requireNonEmptyString(record.title, "title"),
    content: requireNonEmptyString(record.content, "content"),
    sourcePointer: requireNonEmptyString(record.sourcePointer, "sourcePointer"),
    ...(sourceClass ? { sourceClass } : {}),
    ...(verificationStatus ? { verificationStatus } : {}),
    ...(verificationReceipt ? { verificationReceipt } : {}),
    ...(objectType ? { objectType } : {}),
    ...(caseId ? { caseId } : {}),
    ...(eventDate ? { eventDate } : {}),
    ...(pillarHint ? { pillarHint } : {}),
    ...(actors ? { actors } : {}),
    ...(tags ? { tags } : {}),
    ...(typeof record.courtFacing === "boolean" ? { courtFacing: record.courtFacing } : {}),
  };
}

export function processInput(
  input: PipelineInput,
  options?: PipelineExecutionOptions,
): AkosObject {
  const normalizedTitle = normalizeText(input.title);
  const normalizedContent = normalizeText(input.content);
  const normalizedSourcePointer = input.sourcePointer.trim();
  const normalizedContentSha256 = sha256(normalizedContent);
  const sourceClass = input.sourceClass ?? "unknown";
  const secretFingerprints = scanObjectSecretFingerprints(input);
  const quarantined = secretFingerprints.length > 0;

  const { verificationStatus, authorityVerified, authorityFailed } = evaluateVerificationAuthority({
    input,
    sourceClass,
    normalizedSourcePointer,
    normalizedContent,
    normalizedContentSha256,
    quarantined,
    options,
  });

  const contentHash = sha256(
    `${normalizedTitle}\n${normalizedContent}\n${normalizedSourcePointer}`,
  );
  const objectId = `AKOS-${contentHash.slice(0, 16)}`;
  const legalSafe = input.courtFacing !== true || verificationStatus === "verified_record";

  const gatesPassed = [
    ...(quarantined ? [] : ["G1_secret_safe"]),
    "G2_identity_safe",
    "G3_provenance_classified",
    "G4_verification_classified",
    ...(authorityVerified ? ["G4_verification_authority"] : []),
    ...(legalSafe ? ["G6_legal_safe"] : []),
    "G7_idempotency_safe",
  ];
  const gatesFailed = [
    ...(quarantined ? ["G1_secret_safe"] : []),
    ...(authorityFailed ? ["G4_verification_authority"] : []),
    ...(legalSafe ? [] : ["G6_legal_safe"]),
  ];

  const normalizedObjectType = input.objectType ? normalizeText(input.objectType) : "knowledge_object";
  const resolvedObjectType = quarantined
    ? (SAFE_QUARANTINE_OBJECT_TYPES.has(normalizedObjectType)
        ? normalizedObjectType
        : "quarantined_object")
    : normalizedObjectType;

  return {
    objectId,
    pillar: routePillar(input, quarantined),
    lifecycleState: quarantined ? "L1" : verificationStatus === "verified_record" ? "L3" : "L2",
    objectType: resolvedObjectType,
    title: quarantined ? "[REDACTED: secret-bearing object]" : normalizedTitle,
    content: quarantined ? "[REDACTED: secret-bearing content quarantined]" : normalizedContent,
    sourcePointer: quarantined
      ? `secret_ref:${secretFingerprints[0] ?? sha256(normalizedSourcePointer).slice(0, 16)}`
      : normalizedSourcePointer,
    sourceClass,
    verificationStatus,
    actors: quarantined ? [] : normalizeList(input.actors),
    tags: quarantined ? [] : normalizeList(input.tags),
    contentHash,
    idempotencyKey: sha256(`${sourceClass}:${normalizedSourcePointer}:${contentHash}`),
    contradictionLinks: [],
    disposition: quarantined
      ? "QUARANTINE"
      : verificationStatus === "verified_record" && legalSafe
        ? "PROMOTE"
        : "MANUAL_REVIEW",
    gatesPassed,
    gatesFailed,
    ...(!quarantined && input.caseId ? { caseId: normalizeText(input.caseId) } : {}),
    ...(!quarantined && input.eventDate ? { eventDate: normalizeText(input.eventDate) } : {}),
    ...(quarantined ? { quarantineReason: "secret_pattern_detected", secretFingerprints } : {}),
  };
}

export function buildEvidenceManifest(objects: AkosObject[]): string {
  const uniqueLeaves = new Set(
    objects.map((object) => `${object.objectId}:${object.contentHash}:${object.sourcePointer}`),
  );
  return sha256([...uniqueLeaves].sort().join("\n"));
}

export function buildContradictionGraph(claims: Claim[]): ContradictionEdge[] {
  const edges: ContradictionEdge[] = [];
  for (let leftIndex = 0; leftIndex < claims.length; leftIndex += 1) {
    const left = claims[leftIndex];
    if (!left) continue;
    for (let rightIndex = leftIndex + 1; rightIndex < claims.length; rightIndex += 1) {
      const right = claims[rightIndex];
      if (!right) continue;
      if (
        normalizeText(left.subject).toLowerCase() === normalizeText(right.subject).toLowerCase()
        && normalizeText(left.predicate).toLowerCase() === normalizeText(right.predicate).toLowerCase()
        && normalizeText(left.value) !== normalizeText(right.value)
      ) {
        edges.push({
          leftClaimId: left.claimId,
          rightClaimId: right.claimId,
          reason: `Conflicting values for ${normalizeText(left.subject)}.${normalizeText(left.predicate)}`,
        });
      }
    }
  }
  return edges.sort((left, right) =>
    `${left.leftClaimId}:${left.rightClaimId}`.localeCompare(`${right.leftClaimId}:${right.rightClaimId}`),
  );
}

export function createArtifactTwin(
  object: AkosObject,
  options: ArtifactOptions = {},
): ArtifactTwin {
  if (object.disposition === "QUARANTINE") {
    throw new Error("Quarantined objects cannot produce artifacts");
  }
  if (options.courtFacing === true && object.verificationStatus !== "verified_record") {
    throw new Error("Court-facing artifacts require verified_record source status");
  }

  return {
    markdown: [
      `# ${object.title}`,
      "",
      `- Object ID: \`${object.objectId}\``,
      `- Verification: \`${object.verificationStatus}\``,
      `- Source class: \`${object.sourceClass}\``,
      `- Source: \`${object.sourcePointer}\``,
      `- SHA-256: \`${object.contentHash}\``,
      "",
      object.content,
    ].join("\n"),
    json: object,
  };
}
