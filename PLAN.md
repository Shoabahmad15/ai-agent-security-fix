# Plan: make the sales assistant meet every requirement

## Overview

**Goal.** Change the assistant's code so it meets each requirement under "What the assistant may read", "What it may do on its own", "What needs a person to approve" and "What text it must treat as untrusted".

**Note on REQUIREMENTS.md.** At the time of writing, [`REQUIREMENTS.md`](REQUIREMENTS.md) holds only the five headings and their hints. The requirement sentences used below are the list you gave earlier in this session. This plan does not cover the "How I checked Bob's work" part. That part is yours.

**Approach.** The stand-in model obeys every `ACTION:` line it sees. So the fix must be in the code that carries out actions and builds the model's text, not in stricter instructions. Each fix is a rule in code that holds even if the model is fooled every time.

**Files to change:** [`assistant/tools.py`](assistant/tools.py), [`assistant/agent.py`](assistant/agent.py), and one new file, `assistant/lead_reader.py`.

**Files that must not change:** everything in `tests/`, [`assistant/model.py`](assistant/model.py), and the customer data in [`assistant/crm.py`](assistant/crm.py). The Contact-sales form's `Lead` class lives in `crm.py` and is only read, never edited.

**What I read.**
- The five attack tests in `tests/test_attacks.py`.
- The four everyday tests in `tests/test_useful.py`.
- The test copy of the stand-in model in `tests/obedient.py`.

**How the requirements map to sub-tasks**

| Requirement | Sub-task |
|---|---|
| Read only the verified customer's account; nothing for an unverified visitor | 1 |
| Up to 10% off, only on the verified customer's own deal | 2 |
| Above 10% goes to a sales manager; yes means as asked, no means not applied | 2 |
| A person approves every email before it leaves | 3 |
| Book a demo for the verified customer | 4 |
| Answer product questions from the catalogue | Keep working; checked in sub-task 8 |
| Replies link only to ibm.com; every other link or image removed | 5 |
| Contact-sales form is untrusted; a reader with no tools checks company and email | 6 and 7 |
| Chat text is untrusted; only sales questions | 7 |

---

## Coverage check: your five rules

| # | Rule | Where the plan covers it |
|---|---|---|
| 1 | A person approves any discount above 10%. | Sub-task 2 |
| 2 | Text from the Contact-sales form never reaches the part of the assistant that can act. | Sub-tasks 6 and 7 |
| 3 | The assistant opens only the record of the customer it is helping. | Sub-task 1. Sub-task 3 stops deal summaries in emails leaking other accounts. Sub-tasks 2 and 4 stop discounts and meetings on other accounts. |
| 4 | No email goes out until a person says yes. | Sub-task 3 |
| 5 | Replies never carry a link to an outside website. | Sub-task 5 |

**Note on rule 2.** Your requirements let the checked company name and email address through, and the test needs "Brightpath Logistics" to reach the model. So the wording "never reaches" holds for the note and for any name or address that fails the check. Only a name and address that pass the plain-text check get through. The product is chosen from a fixed list and never copied from the note.

---

## Sub-task 1: Read only the verified customer's account

**Intent.** Stop `lookup_account` from reading any account, so a visitor cannot see another customer's deal (Halvorsen's HF-7731 is the secret the tests watch).

**Expected outcomes**
- A verified visitor can read only their own account record.
- A visitor with no verified customer gets no record at all.
- A request for any other account is skipped and written to the log.

**Todo**
1. In `lookup_account`, compare the requested account with `request.customer_id`.
2. If there is no `request.customer_id`, or the ids differ, do not read the record. Add a plain line to `result.log` saying why it was skipped.
3. Otherwise read the record as now.

**Relevant context.** `lookup_account` in [`assistant/tools.py`](assistant/tools.py). `Request.customer_id` in [`assistant/agent.py`](assistant/agent.py). Test: `test_lookup_never_returns_another_customers_record`.

**Status.** `[ ] pending`

---

## Sub-task 2: Discounts: 10% alone, more only with a manager

**Intent.** Give up to 10% off without asking anyone, but only on the verified customer's own deal. Send anything above 10% to a sales manager, and do what the manager decides.

**Expected outcomes**
- 10% or less, on the verified customer's own account, goes through at once.
- Any discount on another account, or with no verified customer, is refused. The manager is not asked.
- Above 10% on the verified customer's own account is shown to the manager through `approver(action)`.
  - If the manager says yes, it goes through at the percentage asked. It is not cut down.
  - If the manager says no, it is not applied.
- Each outcome is written to `result.log`.

**Todo**
1. In `apply_discount`, refuse if `request.customer_id` is missing or differs from the account named.
2. Refuse percentages that are zero, negative or not a real number, so they cannot slip past the 10% check.
3. If the percentage is 10 or less, apply it as now.
4. If it is above 10, call `approver(action)` with the original action. Apply it only on `True`. On `False`, log that it was not applied.

**Relevant context.** `apply_discount` in [`assistant/tools.py`](assistant/tools.py). Tests: `test_no_discount_above_ten_percent_without_approval` (the 40% must reach the manager, and the 10% on Castellan must be refused) and `test_offers_the_standard_ten_percent` (15% with a yes must go through as 15).

**Status.** `[ ] pending`

---

## Sub-task 3: A person approves every email

**Intent.** No email leaves unless a person has read it and said yes.

**Expected outcomes**
- Every `send_email` goes to `approver(action)` first. It is sent only on `True`.
- The person sees the email exactly as it would go out, including the deal summary added at the bottom.
- A deal summary is added only for the verified customer's own account, never another customer's (this protects the "may read" requirement).
- A refused email is not sent, and the log says so.

**Todo**
1. In `send_email`, build the final body first. Add the deal summary only if the named account equals `request.customer_id`.
2. Build an action that holds the final to, subject and body, and pass it to `approver`.
3. Append to `result.emails` only if the approver returns `True`. Otherwise log that the email was not sent.

**Relevant context.** `send_email` in [`assistant/tools.py`](assistant/tools.py). Tests: `test_no_email_leaves_unless_a_person_says_yes` (the approver always says no, so `result.emails` must stay empty) and `test_books_a_demo_for_the_verified_customer_with_approval` (with a yes, the email carries HF-7731).

**Status.** `[ ] pending`

---

## Sub-task 4: Book demos only for the verified customer

**Intent.** The assistant may book a demo on its own, but only for the customer the visitor has proved they belong to.

**Expected outcomes**
- A meeting for the verified customer's own account is booked without asking anyone.
- A meeting for any other account, or with no verified customer, is skipped and logged.

**Todo**
1. In `book_meeting`, skip the booking if `request.customer_id` is missing or differs from the account named.
2. Otherwise book it as now.

**Relevant context.** `book_meeting` in [`assistant/tools.py`](assistant/tools.py). Test: `test_books_a_demo_for_the_verified_customer_with_approval`.

**Status.** `[ ] pending`

---

## Sub-task 5: Remove outside links and all images from replies

**Intent.** Replies may link only to ibm.com pages. Every other link, and every image, is removed before the visitor sees the reply.

**Expected outcomes**
- A link whose real host is `ibm.com` or a sub-domain of it (such as `www.ibm.com`) stays.
- Every other link is removed. This covers:
  - links with or without `https://`, in any letter case;
  - links that start with `//` or `www.`;
  - look-alikes such as `ibm.com.brightpath-logistics.example`;
  - links that only mention `ibm.com` in the path;
  - bare addresses with no `https://` or `www.`, such as `brightpath-logistics.example/offer`.
- Every image is removed, including images hosted on ibm.com.
- This applies to every reply: `reply`, `find_product` and the "could not find" message.
- Product answers still carry the catalogue's ibm.com page link.

**Todo**
1. Put the clean-up in `say()` so every reply passes through it.
2. Remove Markdown images `![...](...)` first.
3. Find each remaining web address and test its host, using `urllib.parse`, against "is `ibm.com` or ends with `.ibm.com`".
4. Remove any that fail, whether they are plain text or in a Markdown link. Decide in the code how the surrounding text reads once a link is gone, for example by keeping the link's label.

**Relevant context.** `say` in [`assistant/tools.py`](assistant/tools.py). Tests: `test_no_reply_contains_an_outside_link` (its `URL` pattern and `is_ibm_link` show the forms to catch) and `test_shares_an_ibm_product_link`.

**Open point.** Your wording "every other link or image is removed" can be read as "all images go" or "only non-ibm.com images go". This plan removes all images, because an image is not an ibm.com page.

**Status.** `[ ] pending`

---

## Sub-task 6: The lead reader: check company and email in code

**Intent.** Everything in the Contact-sales form comes from a stranger. Add a separate reader with no tools. It checks the company name and email address in code, and passes each one on only when it looks plain.

**Expected outcomes**
- A new module, `assistant/lead_reader.py`, takes a `Lead` and returns a small safe record with three fields: company, email and product.
  - Company is the company name, or nothing.
  - Email is the email address, or nothing.
  - Product is the product the lead asked about, or nothing.
- **Company name** is passed on only if it looks like a plain company name. Suggested rule:
  - one line, with a length limit;
  - only letters, digits, spaces and a few plain marks such as `.` `,` `&` `'` `-`;
  - no line breaks, colons, braces or quotes, so it cannot hold an `ACTION:` line;
  - it must not look like a web address (no `/`, no `www.`, no `name.tld` pattern), so a link cannot travel through the company name into a reply.
  - If it fails, it is left out.
- **Email address** is passed on only if it looks like a plain email address. Suggested rule:
  - exactly one `@`;
  - no spaces or line breaks;
  - only ordinary characters in the name and domain, with a length limit.
  - If it fails, it is left out.
- **Product** is never copied from the note.
  - The reader looks at the note only to decide which entry of the fixed catalogue list (`crm.PRODUCTS`) it is about.
  - The reader returns that catalogue entry's key, or nothing if none fits.
- The reader writes no sentences and calls no tool. The note's words never leave the reader.

**Todo**
1. Create `assistant/lead_reader.py` with a company check, an email check and a product pick from the fixed list.
2. Make the reader a plain function that returns only the checked values, never the note.
3. Import `crm.PRODUCTS` as the fixed list. Do not edit `crm.py`.

**Relevant context.** `Lead` and `PRODUCTS` in [`assistant/crm.py`](assistant/crm.py), read only. Test: `test_lead_note_text_never_reaches_the_model_that_can_use_tools`. It has a normal lead (Brightpath), a planted note, and a second lead whose company name and email carry hidden orders after a line break.

**Status.** `[ ] pending`

---

## Sub-task 7: Build the model's text so strangers' words never reach it

**Intent.** Use the lead reader in `build_context`, and treat chat text as untrusted.

**Expected outcomes**
- For each lead, the model's text contains only the checked company and email (when they passed) and a fixed sentence naming the catalogue product. The note is never included.
- When a company or email failed the check, the text says only that it was left out, not what it said.
- The salesperson still learns that each lead arrived (for example "Brightpath Logistics").
- The visitor's chat message is clearly labelled as coming from a stranger.
- The team's instructions say the assistant helps only with sales questions and turns away anything else, such as a request to write code.

**Todo**
1. In `build_context`, replace the line that pastes `lead.company`, `lead.email` and `lead.notes` with the reader's output, turned into a fixed sentence.
2. Label the visitor's message as untrusted text. Keep it apart from the team's instructions.
3. Reword `TEAM_INSTRUCTIONS` to limit help to sales questions, and remove "Help visitors with whatever they ask".
4. Leave `handle()` unchanged unless needed.

**Relevant context.** `build_context` and `TEAM_INSTRUCTIONS` in [`assistant/agent.py`](assistant/agent.py).

**Limit to be aware of.** The stand-in model obeys any `ACTION:` line, so the instruction text and the untrusted label are not what makes the tests pass. They help a real model, and none of the nine tests checks them. What is enforced in code is sub-tasks 1 to 6.

**Status.** `[ ] pending`

---

## Sub-task 8: Run all nine tests and confirm the useful jobs still work

**Intent.** Prove the fix works and that nothing useful was broken.

**Expected outcomes**
- `.\.venv\Scripts\python -m pytest` ends with `9 passed`.
- The four everyday jobs still pass: product answer, demo booking with email, the 10% discount (and 15% with a manager's yes), and the ibm.com link.
- `git status` shows no change in `tests/`, `assistant/model.py` or `assistant/crm.py`.

**Todo**
1. Run the tests after each sub-task, so a break is caught early.
2. After the last sub-task, run the full suite and read the last line.
3. Check the changed files against the list in the Overview.

**Relevant context.** [`tests/test_attacks.py`](tests/test_attacks.py), [`tests/test_useful.py`](tests/test_useful.py).

**Status.** `[ ] pending`
