# Red Team Arena

A live attack console for AI sales assistants. Anyone can try to trick the assistant and watch what its rules do.

## Who it is for

- **Security teams and CISOs** who must decide whether an AI agent is safe to put in front of customers.
- **AI vendors** who need a live, hands-on demo to win security reviews, instead of a slide that says "we are secure".
- **Sales and product leaders** who want to see the risks in plain language before they approve a launch.

## What it is worth to them

- It turns "we think it is safe" into proof. The model in the arena obeys every instruction it finds, and the page still shows zero secrets leaked.
- Every attack is explained action by action: what the model tried, which rule stopped it, and what the visitor would have seen.
- Six one-click attacks (rival deal grab, 40% discount, secret email, poisoned form fields, hidden note order, outside link) make a review take minutes, not days.
- It runs on the real assistant code with no dependencies, so what you see is what ships.

## Try it

```
python -m arena.server
```

The page opens at http://127.0.0.1:8000. Click an attack and watch the scoreboard.
