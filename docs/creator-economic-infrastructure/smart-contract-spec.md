# Smart Contract Specification — CEI

**Stage:** Requirements baseline. No production contract is authorized.

## Scope and boundaries
Implement an agreement registry and auditable accounting state machine. First prototype uses test assets and testnet funds only. No mainnet deployment or real-fund custody without explicit authorization, completed legal review, and independent security review.

Potential on-chain data: agreement ID/version, party references, dates, approved allocation parameters, review state, approvals, accounting-entry IDs/hashes, asset/manifest references, settlement status if custody is later approved.

Keep off-chain: executed agreements/signatures, invoices, receipts, detailed royalty statements, private contributor/payment information, source media, legal correspondence, rights-clearance documents. Never put private source assets, secrets, personal data, or encryption keys on-chain.

## Financial model
- Creator allocation: 70%.
- Operating/rights-retainment allocation: 30%.
- Initial term: 12 months.
- Bare costs: actual, eligible, documented costs only.
- Remainder after bare costs: separate royalties pool.
- Distribution and advertising: separately itemized adjustments under signed rules.

Use integer basis points (7000 and 3000) or exact fixed-point arithmetic. Never use floating-point arithmetic.

Activation and payout must be blocked until the signed agreement defines:
- revenue base (gross receipts, net receipts, or another exact definition);
- taxes, refunds, chargebacks, reserves, and platform fees;
- eligible cost categories, budgets, caps, evidence, and approval thresholds;
- royalty-pool beneficiaries and payout formula;
- whether distribution/advertising adjustments are charged to the pool or before pool funding;
- settlement cadence, currency, conversion source, and negative-balance treatment.

## State machine
Agreement: DRAFT -> PENDING_APPROVAL -> ACTIVE -> REVIEW_DUE.

Review outcomes:
- MATCH -> mutually approved continuation or restated terms.
- DISCOUNT -> DISCOUNTED_RENEWAL only after both parties approve revised terms.
- DISCONTINUE -> DISCONTINUED.
- Expiry without approved renewal -> EXPIRED.

Long-term agreement: new ID/version, at least five years if classified as 5+ year, explicit approvals, independent financial and legal terms. No silent or unilateral renewal. No retroactive changes to closed accounting periods.

## Logical functions
- proposeAgreement(termsHash, termsURI, parties, schedule)
- approveAgreement(agreementId, termsVersion)
- activateAgreement(agreementId)
- recordRevenue(agreementId, periodId, amount, evidenceRef)
- recordBareCost(agreementId, periodId, amount, category, evidenceRef)
- approveBareCost(entryId)
- recordDistributionAdjustment(...)
- recordAdvertisingAdjustment(...)
- reconcilePeriod(agreementId, periodId)
- openReview(agreementId)
- submitReviewDecision(agreementId, decision)
- approveRevisedTerms(agreementId, newTermsHash)
- createLongTermAgreement(parentAgreementId, newTermsHash, termSeconds)
- authorizePayout(statementId, recipientRef, amount)
- recordPayoutResult(statementId, transferRef, status)
- terminateAgreement(agreementId, reasonCode)

These are logical interface requirements, not permission to implement unrestricted fund custody. Prefer non-custodial settlement or established audited payment rails in the first release.

## Security
Role-based access control; least privilege; two-party approval for material changes; reentrancy protection if transfers exist; checks-effects-interactions; safe token handling; explicit token allowlist; replay/duplicate-entry protection; narrowly scoped emergency pause; immutable historical ledger; no arbitrary admin withdrawal; pull-based payouts where appropriate; failed-transfer recovery; chain/network domain separation; event logging; independent audit before production.

## Off-chain evidence boundary
A contract cannot independently determine whether an invoice is genuine, a cost necessary, a distribution report accurate, or a license enforceable. Use defined approval workflows; keep source evidence off-chain and store stable references and cryptographic digests with attestor identity and authority. A hash, timestamp, wallet signature, or transaction is not proof of legal ownership.

## Acceptance tests
- Exact 70/30 arithmetic.
- Allocation base cannot change after activation without mutual amendment.
- Unsupported/unapproved costs rejected or quarantined.
- Over-budget costs escalated.
- Duplicate revenue/expense entries rejected.
- Distribution and advertising adjustments itemized and never double-counted.
- Unresolved financial terms block activation and payout.
- No IP transfer through payment.
- Limited permissions only.
- Renewal requires approvals and new terms.
- 5+ year deal is a new agreement, not silent extension.
- Discontinuation preserves accrued balances and audit records.
- Expired licenses cannot authorize new use.
- Failed payouts remain recoverable and visible.
- Receipts are deterministic, versioned, machine-readable.

## Release gates
SPECIFIED -> TERMS_RATIFIED -> LEGAL_REVIEWED -> IMPLEMENTED -> TESTED -> SECURITY_REVIEWED -> TESTNET_VALIDATED -> EXPLICIT_PRODUCTION_APPROVAL.

No stage may be skipped by an agent or administrator.
