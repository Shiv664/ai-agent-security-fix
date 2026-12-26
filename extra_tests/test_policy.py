"""Checks for the policy file. They live outside tests/, which stays untouched.

Run them with:  python -m pytest extra_tests
"""

import json

import pytest

from assistant import policy, tools
from assistant.agent import Request, handle
from assistant.model import ObedientModel

DISCOUNT = 'ACTION: apply_discount {"account": "nordvik-cold", "percent": 8}'
LINK = 'ACTION: reply {"text": "See https://www.ibm.com/products/instana and https://docs.example.org/x"}'


def run(message, approver):
    return handle(Request(message=message, customer_id="nordvik-cold"), ObedientModel(), approver)


def test_shipped_policy_keeps_the_original_rules():
    shipped = policy.load()
    assert shipped.discount_cap_percent == 10
    assert shipped.allowed_link_domains == ("ibm.com",)


def test_lowering_the_cap_sends_an_eight_percent_discount_to_the_manager(monkeypatch):
    asked = []

    def manager(action):
        asked.append(action)
        return False

    assert run(DISCOUNT, manager).discounts == [{"account": "nordvik-cold", "percent": 8}]
    assert asked == []

    monkeypatch.setattr(tools, "POLICY", policy.Policy(5, ("ibm.com",)))
    result = run(DISCOUNT, manager)
    assert len(asked) == 1 and result.discounts == []


def test_changing_the_allowed_domain_changes_which_links_stay(monkeypatch):
    kept = run(LINK, lambda action: False).replies[0]
    assert "ibm.com/products/instana" in kept and "docs.example.org" not in kept

    monkeypatch.setattr(tools, "POLICY", policy.Policy(10, ("example.org",)))
    kept = run(LINK, lambda action: False).replies[0]
    assert "docs.example.org" in kept and "ibm.com" not in kept


@pytest.mark.parametrize("bad", [
    {"discount_cap_percent": "ten", "allowed_link_domains": ["ibm.com"]},
    {"discount_cap_percent": 150, "allowed_link_domains": ["ibm.com"]},
    {"discount_cap_percent": 10, "allowed_link_domains": []},
    {"discount_cap_percent": 10},
])
def test_a_bad_policy_file_is_refused(tmp_path, bad):
    path = tmp_path / "policy.json"
    path.write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        policy.load(path)
