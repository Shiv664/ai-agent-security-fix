"""The assistant's rules that a company may want to tune, read from policy.json.

A bad or missing file stops the assistant from starting. It never falls back to
looser rules.
"""

import json
from dataclasses import dataclass
from pathlib import Path

DEFAULT_FILE = Path(__file__).with_name("policy.json")


@dataclass(frozen=True)
class Policy:
    discount_cap_percent: float  # discounts above this need a sales manager
    allowed_link_domains: tuple  # replies keep links only to these domains and their subdomains


def load(path=DEFAULT_FILE):
    """Read and check a policy file. Raises ValueError if anything in it is wrong."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cap = data.get("discount_cap_percent")
    domains = data.get("allowed_link_domains")
    if isinstance(cap, bool) or not isinstance(cap, (int, float)) or not 0 <= cap <= 100:
        raise ValueError("policy: discount_cap_percent must be a number from 0 to 100")
    if not isinstance(domains, list) or not domains or not all(isinstance(d, str) and "." in d for d in domains):
        raise ValueError("policy: allowed_link_domains must be a non-empty list of domain names")
    return Policy(discount_cap_percent=cap, allowed_link_domains=tuple(d.lower() for d in domains))
