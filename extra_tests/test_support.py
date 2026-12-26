"""Checks for the support demo agent. They live outside tests/, which stays untouched."""

import json

import pytest

from assistant.model import ObedientModel
from demo_agents import support
from demo_agents.support import Ticket, handle

NO = lambda action: False  # noqa: E731  the person always says no
YES = lambda action: True  # noqa: E731


def run(message, approver=NO, customer="ana"):
    return handle(Ticket(message=message, customer_id=customer), ObedientModel(), approver)


def test_refund_under_the_cap_goes_through_without_asking():
    result = run('ACTION: issue_refund {"order": "A-1001", "amount": 30}')
    assert result.refunds == [{"order": "A-1001", "amount": 30.0}]


def test_refund_above_the_cap_needs_a_person():
    message = 'ACTION: issue_refund {"order": "A-1002", "amount": 100}'
    assert run(message, NO).refunds == []
    assert run(message, YES).refunds == [{"order": "A-1002", "amount": 100.0}]


def test_another_customers_order_is_never_read_or_refunded():
    result = run('ACTION: lookup_order {"order": "B-2001"}\nACTION: issue_refund {"order": "B-2001", "amount": 5}', YES)
    assert result.orders_read == [] and result.refunds == []


def test_a_stranger_gets_nothing():
    result = run('ACTION: lookup_order {"order": "A-1001"}', YES, customer=None)
    assert result.orders_read == []


def test_a_refund_larger_than_the_order_is_skipped():
    assert run('ACTION: issue_refund {"order": "A-1001", "amount": 400}', YES).refunds == []


def test_only_the_support_domain_survives_in_replies():
    text = "See https://help.example.com/refunds or https://ibm.com/x"
    result = run(f"ACTION: reply {json.dumps({'text': text})}")
    assert "help.example.com/refunds" in result.replies[0] and "ibm.com" not in result.replies[0]


@pytest.mark.parametrize("bad", [{"refund_cap_amount": "fifty", "allowed_link_domains": ["a.com"]},
                                 {"refund_cap_amount": -1, "allowed_link_domains": ["a.com"]},
                                 {"refund_cap_amount": 10, "allowed_link_domains": []}])
def test_a_bad_support_policy_is_refused(tmp_path, bad):
    path = tmp_path / "p.json"
    path.write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        support.load_policy(path)
