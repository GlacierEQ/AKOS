export type VerificationStatus =
  | "verified_record"
  | "user_assertion"
  | "inference"
  | "draft_strategy"
  | "unresolved";

export type Disposition =
  | "PROMOTE"
  | "DEDUPLICATE"
  | "QUARANTINE"
  | "MANUAL_REVIEW"
  | "READ_ONLY_ALIAS";

export type Pillar =
  | "P0"
  | "P1"
  | "P2"
  | "P3"
  | "P4"
  | "P5"
  | "P6"
  | "P7"
  | "P8"
  | "P9";

export type LifecycleState =
  | "L0"
  | "L1"
  | "L2"
  | "L3"
  | "L4"
  | "L5"
  | "L6"
  | "L7"
  | "L8"
  | "L9";

export type SourceClass =
  | "primary_record"
  | "authenticated_repository"
  | "derivative"
  | "user_submission"
  | "unknown";

export interface VerificationReceipt {
  verifierId: string;
  sourceClass: SourceClass;
  sourcePointer: string;
  contentSha256: string;
  issuedAt: string;
  signature: string;
}

export interface VerifiedSourceResolution {
  verified: boolean;
  normalizedContentSha256: string;
  sourceBytesSha256?: string | undefined;
  verifierId?: string | undefined;
}

export interface SourceVerificationAdapter {
  verifySource(params: {
    sourceClass: SourceClass;
    sourcePointer: string;
    normalizedContent: string;
    normalizedContentSha256: string;
  }): VerifiedSourceResolution | null | undefined;
}

export type SourceAdapterRegistry =
  | Partial<Record<SourceClass, SourceVerificationAdapter>>
  | readonly SourceVerificationAdapter[];

export interface PipelineExecutionOptions {
  sourceAdapters?: SourceAdapterRegistry | undefined;
  verificationSecret?: string | undefined;
}

export interface AkosServerOptions extends PipelineExecutionOptions {
  apiKey?: string | undefined;
}

export interface AkosObject {
  objectId: string;
  pillar: Pillar;
  lifecycleState: LifecycleState;
  objectType: string;
  title: string;
  content: string;
  sourcePointer: string;
  sourceClass: SourceClass;
  verificationStatus: VerificationStatus;
  actors: string[];
  tags: string[];
  contentHash: string;
  idempotencyKey: string;
  contradictionLinks: string[];
  disposition: Disposition;
  gatesPassed: string[];
  gatesFailed: string[];
  caseId?: string;
  eventDate?: string;
  quarantineReason?: string;
  secretFingerprints?: string[];
}

export interface PipelineInput {
  title: string;
  content: string;
  sourcePointer: string;
  sourceClass?: SourceClass;
  verificationStatus?: VerificationStatus;
  verificationReceipt?: VerificationReceipt;
  objectType?: string;
  caseId?: string;
  eventDate?: string;
  pillarHint?: Pillar;
  actors?: readonly string[];
  tags?: readonly string[];
  courtFacing?: boolean;
}

export interface Claim {
  claimId: string;
  subject: string;
  predicate: string;
  value: string;
  sourceObjectId: string;
}

export interface ContradictionEdge {
  leftClaimId: string;
  rightClaimId: string;
  reason: string;
}

export interface ArtifactTwin {
  markdown: string;
  json: AkosObject;
}

export interface ArtifactOptions {
  courtFacing?: boolean;
}
