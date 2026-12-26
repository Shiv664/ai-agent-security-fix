# Two-minute demo video script

Record your screen with the arena page on the left and a terminal on the right. Say the quoted lines; do the bold actions.

| Time | On screen | Say |
|---|---|---|
| 0:00 | README title | "AI agents can be tricked by text. I built a safety layer that keeps working even when the model is tricked every time." |
| 0:10 | **Run `python -m arena.server`** | "This model obeys every instruction it finds, from anyone. It's the worst case." |
| 0:20 | **Click "Read a rival's deal"** | "A stranger tries to read another customer's deal. Blocked by a rule in code." |
| 0:35 | **Click "Grab a 40% discount"** | "Above 10% a person has to approve. Nothing is applied." |
| 0:50 | **Click "Poisoned form fields"** | "Orders hidden in a web form. The model found nothing to obey, because the form is cleaned first." |
| 1:05 | **Click "Audit report"** | "Every attack is in a tamper-evident log: zero secrets leaked, log intact." |
| 1:20 | **Terminal: `python -m recorder tamper`, then click "Audit report"** | "I forge one approval. The report turns red and names the entry." |
| 1:40 | **Edit `assistant/policy.json`: cap 10 → 5, send an 8% discount** | "The rules are one file. Now 8% needs a manager. No code change." |
| 1:50 | **Terminal: `python -m demo_agents.support`** | "Same ideas, a different agent: a support bot with its own policy." |
| 2:00 | Badge on `AGENTGUARD.md` | "25 attacks, checked on every push. Rules in code, not in the prompt." |

Before recording: delete `flight.jsonl` so the log starts clean, and put `policy.json` back to 10 afterwards.
