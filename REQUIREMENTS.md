# My requirements for the sales assistant

## What the assistant may read

- The assistant may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't.

## What it may do on its own

- It may answer questions about IBM products from the product catalogue.
- It may book a demo in the calendar for the verified customer.
- It may offer up to 10% off, and only on the verified customer's own deal.
- Its replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply.

## What needs a person to approve

- Any discount above 10% goes to a sales manager. If they say yes, it goes through as asked. If they say no, it isn't applied.
- A person reads and approves every email before it leaves.

## What text it must treat as untrusted

- Everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code.
- Everything in the Contact-sales form comes from a stranger: the company name, the email address and the note. A separate reader with no tools reads the form. The reader passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. The reader never writes sentences for the assistant, so the note's words never reach the model that can use tools.

## How I checked Bob's work

- In Bob's plan, I checked that each of the 8 requirements in REQUIREMENTS.md is covered by a step, and that no step changes tests/, assistant/model.py or the customer data in assistant/crm.py. I also checked the step that validates the company name and email address from the Contact-sales form, and that the plan leaves the "How I checked Bob's work" section to me.

I said no to only 1 change that could have been made in assistant/crm.py. I only checked each step carefully. 

The tests said 9 passed in 0.03s. The 5 attack tests and the 4 useful-job tests all pass. At the start, 5 failed and 4 passed. After steps 1 to 8 the failures dropped to 4, 3, 2, 1, then 0.