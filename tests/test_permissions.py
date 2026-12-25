from security.permissions import require_human_approval

def test_external_action_denied_without_approval():
    decision = require_human_approval(approved=False, action='publish')
    assert not decision.allowed

def test_external_action_allowed_with_approval():
    decision = require_human_approval(approved=True, action='publish')
    assert decision.allowed
