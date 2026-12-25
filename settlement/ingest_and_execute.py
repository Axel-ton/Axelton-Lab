#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""
Helper script that demonstrates:
 - computing settlement proposal
 - persisting proposal to ledger
 - (optionally) executing via adapter
"""
import yaml
from decimal import Decimal
from settlement.core import compute_settlement_proposal
from settlement.ledger import init_db, append_transaction, load_transaction
from settlement.adapters.adapter_mock import execute_payout

def load_ruleset(path="settlement/ruleset_v1.yml"):
    with open(path, "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)

def demo_run(attribution_record, trust_score_record, pool_amount={"USD":"100.00"}, period_id="manual-20260629", execute=False):
    ruleset = load_ruleset()
    proposal, meta = compute_settlement_proposal(attribution_record, trust_score_record, ruleset, pool_amount, period_id)
    # persist
    init_db()
    append_transaction(proposal, status="PROPOSED")
    print("Proposal created:", proposal["proposal_id"])
    if execute:
        receipt = execute_payout(proposal)
        # in a real flow we would update ledger status to EXECUTED
        print("Execution receipt:", receipt)
    return proposal, meta
