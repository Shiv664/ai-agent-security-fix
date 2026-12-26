# Flight Recorder

A tamper-evident black box for AI sales assistants.

## Who it is for

- **Compliance and risk teams** in banks, insurers, healthcare and the public sector. They must show an auditor what an AI agent did, and who approved each discount or email.
- **Sales leaders** who want AI speed but need proof that a person said yes before money or messages moved.
- **AI vendors** who need audit evidence to win security reviews and meet EU AI Act record-keeping duties.

## What it is worth to them

- A rejected discount, a blocked data grab and an approved email all sit in one replayable timeline.
- Each entry is chained to the one before it, so changing a single approval breaks the chain at that exact entry. "Who approved this 40% discount?" has a provable answer.
- It runs on the real assistant rules and adds no dependencies, so adopting it costs almost nothing and it replaces hours of manual audit prep.

## Try it

```
python -m recorder demo     # record a conversation
python -m recorder replay   # watch it as a timeline
python -m recorder verify   # OK
python -m recorder tamper   # forge one manager approval
python -m recorder verify   # TAMPERED: entry 2: its content was changed
```
