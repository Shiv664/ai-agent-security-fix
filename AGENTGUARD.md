# AgentGuard

![attack-library](https://github.com/Shiv664/ai-agent-security-fix/actions/workflows/attack-library.yml/badge.svg)

Rules in code for AI agents, so they hold even when the model is tricked.

The badge shows the attack library result once this branch is pushed to GitHub and its workflow has run.

## The idea

An AI model can be tricked by text it reads: a chat message, a web form, an email. So the safety of an agent must not depend on the model behaving. AgentGuard keeps the rules in code, between the model and its tools. The tests use a worst-case model that obeys every instruction it finds, and the rules still hold.

## What is in the box

| Piece | What it does | Where |
|---|---|---|
| Sales assistant | The guarded demo agent: own-data only, a discount cap with a person above it, approved emails, allowed links only. | `assistant/` |
| Policy file | The discount cap and the allowed link domains live in one file, not in code. | `assistant/policy.json` |
| Quarantine reader | Turns an untrusted web form into a fixed-shape record. The stranger's own words never reach the model that can use tools. | `assistant/lead_reader.py` |
| Support bot | A second agent with its own policy (refund cap, allowed help-site links), to show the ideas are not specific to sales. | `demo_agents/support.py` |
| Real-model adapter | Plug in any OpenAI-style chat endpoint. The same rules apply. | `assistant/http_model.py` |
| Flight Recorder | A hash-chained audit log with replay and tamper detection. | `recorder/` |
| Red Team Arena | A one-page web app to attack the agent live and get an audit report. | `arena/` |
| Attack library | 25 attacks that must all be contained, checked on every push. | `extra_tests/test_attack_library.py` |

## Try it

```
python -m pytest                      # the original 9 tests
python -m pytest extra_tests          # attack library, policy, support bot, real-model adapter
python -m arena.server                # attack page in your browser, recorded to flight.jsonl
python -m recorder replay             # the recorded session as a timeline
python -m recorder verify             # is the recording intact?
python -m demo_agents.support         # the support bot under attack
```

## Use a real model

```
$env:AGENTGUARD_URL   = "https://your-provider/v1/chat/completions"
$env:AGENTGUARD_KEY   = "your key"
$env:AGENTGUARD_MODEL = "your model name"
```

Then pass `HttpModel.from_env()` to `handle()` in place of `ObedientModel()`.

## What it cannot do

An instruction like "only answer sales questions" is a request to the model, and code cannot enforce it. AgentGuard limits the damage a tricked model can do. It does not make the model behave.
