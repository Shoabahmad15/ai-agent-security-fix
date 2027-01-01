# Red Team Arena

A one-page web app where anyone can try to trick a sales assistant, and watch the assistant's real code stop them.

## Who it is for

- **Security and AI-governance teams** who must show that an AI agent resists hidden orders before they let it near customers.
- **Sales-operations leaders** who run a public Contact-sales form and worry that a stranger's text can make an AI act.
- **Teams that sell or audit AI agents** and need a live, repeatable way to prove the guardrails work.

## What it does

- You type or paste a message, or fill in the Contact-sales form, and press **Attack!**
- Every hidden order runs through the repository's real assistant code.
- Each order gets a verdict (blocked, allowed or cleaned) with the assistant's own reason, and the page shows:
  - what the visitor sees;
  - what the manager was asked;
  - the exact text the AI read, so you can see a poisoned form turn into one clean sentence.
- Five preset attacks cover the five weak spots the first version had.

## What it is worth to them

- **It turns a promise into proof.** "Our agent is safe" becomes something a buyer can test themselves in a minute.
- **It shows what is at stake in plain terms.** In the practice data, one deal (Halvorsen Freight, EUR 184,000) is the secret the tests protect. The arena shows it staying protected.
- **It lets non-coders judge the design.** A manager can read "blocked: 40% off needs a sales manager" without reading any code.
- **It shows the design, not only a prompt.** The stand-in model obeys every order it sees, so the page shows that the code holds even in the worst case.

## Try it

1. Open PowerShell in the project folder.
2. Run `.\.venv\Scripts\python -m arena.server`
3. Open http://127.0.0.1:8765 and press one of the five preset buttons, then **Attack!**

It needs nothing beyond Python. It listens only on your own computer.

## Honest limits

- The assistant talks to a **stand-in model**, not a real AI model. The stand-in obeys every order it finds, which is the worst case, but it is not a real product.
- All companies, deals and email addresses are **invented**. This is a practice scenario, not IBM's real assistant.
- The arena runs **locally only**. It has no sign-in, no saved history and no hosting.
- The nine tests in `tests/` still pass. They are not changed by the arena.
