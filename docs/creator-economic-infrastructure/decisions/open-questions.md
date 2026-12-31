# Decision Register — Open Questions

These are implementation blockers. Agents must not invent answers or silently choose defaults.

| ID | Question | Why it matters | Required decision |
|---|---|---|---|
| CEI-D01 | What exact revenue base receives the 70/30 allocation? | Gross vs net materially changes payouts. | Written definition in signed terms. |
| CEI-D02 | Which bare costs qualify, and who approves them? | Prevents broad or self-approved deductions. | Cost taxonomy, budget, evidence, thresholds. |
| CEI-D03 | Who benefits from the royalties pool? | Pool cannot pay undefined recipients. | Beneficiary schedule and payout formula. |
| CEI-D04 | Are distribution and advertising adjustments deducted from the pool or before it is funded? | Prevents double deductions and ambiguous waterfall. | Explicit waterfall with worked examples. |
| CEI-D05 | How are taxes, refunds, chargebacks, reserves, and platform fees treated? | Required for reproducible reconciliation. | Accounting policy per agreement. |
| CEI-D06 | Which performance metrics determine MATCH, DISCOUNT, or DISCONTINUE? | Prevents arbitrary review outcomes. | Metrics, targets, evidence, review window. |
| CEI-D07 | What notice period applies before the one-year expiry? | Enables orderly review without silent renewal. | Contractual notice schedule. |
| CEI-D08 | What is the legal scope of rights-retainment service and license? | Payment alone does not define a license or transfer ownership. | Reviewed rights schedule. |
| CEI-D09 | Which jurisdiction and dispute process govern? | Code cannot resolve legal disputes. | Governing law and dispute clause. |
| CEI-D10 | Will first implementation custody funds? | Custody changes security and regulatory risk. | Prefer non-custodial prototype; explicit later decision. |
| CEI-D11 | Which chain, token, and settlement rail are supported? | Needed for implementation and threat modeling. | Select after requirements and cost analysis. |
| CEI-D12 | Which external evidence sources or approvers attest to revenue and costs? | Chain code cannot verify off-chain invoices or platform statements by itself. | Evidence/oracle policy and accountable roles. |

## Current posture
Specified: 70/30 allocation concept, 12-month initial term, annual MATCH/DISCOUNT/DISCONTINUE decision, separate 5+ year agreement, creator ownership retention, bare-cost-first treatment within the 30% allocation, remainder tracked in a royalties pool, separate distribution/advertising adjustments, and management-overhead automation.

Not specified: exact accounting base, adjustment order, pool beneficiaries, expense thresholds, governing law, chain, token, custody, and final legal language.

Therefore: documentation bootstrap only. No production contract or fund movement.
