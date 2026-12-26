# Red Team Arena + Flight Recorder

Attack an AI sales assistant live, and get audit-ready proof of what happened.

## Who it is for

- **Security teams and CISOs** who must decide whether an AI agent is safe to put in front of customers.
- **Compliance and risk teams** in banks, insurers, healthcare and the public sector, who must show an auditor what an AI did and who approved it.
- **AI vendors** who need a live demo and written evidence to win security reviews and meet EU AI Act record-keeping duties.

## What it is worth to them

- **Proof, not promises.** The model in the arena obeys every instruction it finds. The page still shows zero secrets leaked.
- **Evidence an auditor accepts.** Every attack, refusal and approval is written to a log where each entry is chained to the one before. Change one line and the check names the exact entry that was touched.
- **One-click report.** "Audit report" turns a review session into one page: attacks sent, actions blocked, approvals, secrets leaked, and whether the log is intact. It replaces days of manual review prep.
- **No new dependencies.** It runs on the real assistant code and the Python standard library, so adopting it costs almost nothing.

## Try it

```
python -m arena.server        # attack page, records to flight.jsonl, opens in your browser
python -m recorder replay     # the same session as a timeline
python -m recorder verify     # OK
python -m recorder tamper     # forge one entry
python -m recorder verify     # TAMPERED: entry N: its content was changed
```
