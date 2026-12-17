# flow — Draw the flow of a change

Read by `review.md` and `plan.md` only when a diagram is wanted (`discipline.md` "Activation"). One figure, in a plain code block for the terminal, never Mermaid.
The reader follows it from top to bottom and knows what runs, in what order, where it stops early and what comes out, without opening a file.

```
Start-up  main.ts ─ COUPON_FILE ─▶ loadCoupons ─ coupons ─▶ api

Request ─▶ api.ts api ─▶ orders/routes.ts orderRoutes ── not an order URL ─▶ the existing item API
  │
  ├─ POST /orders/:id/coupon { code }   put a coupon on an order
  │   ▼ apply-coupon.ts applyCoupon(orderId, code)
  │   ▼ store.find      read the order              ── none ─▶ 404
  │   ▼ couponError     check that it can be used   ── expired, already used ─▶ 400
  │   │                 ⚠ whether the order is already paid is not checked
  │   ▼ store.save      write the discount ─▶ 200 Order
  │
  └─ GET /coupons   list the coupons
      ▼ list-coupons.ts listCoupons ─▶ coupons.all ─▶ 200 Coupon[]

store = sqlite-order-store.ts   couponError = coupon.ts
```

## Drawing

- **Start where it is set off**: a request, a command, an event, a job, an action on a screen, or the call into a library. The steps every operation shares go on that first line, up to where they part.
- **One branch per operation the change adds or alters**: how it is called, with the input it takes, and in a few words what it is for. The one with the most ways to stop goes first.
- **One line per step, `▼`, in the order the steps run.** The step's name as it is in the code, then in a few words what it does. The first step of a branch carries its file and its arguments.
  No line holds only an arrow. A helper that only passes a value on is not a step.
- **What ends a step early goes to its right**: `── <condition> ─▶ <result>`. Every such condition in the code is there, with what comes back; conditions with the same result share one line, exits with different results take a line each (`│` in place of `▼`). The last step ends with what comes out when all goes well.
  Before drawing, go through each operation once more from its entry to its end: every return, every error passed on, every check of who is calling, and the condition the operation itself depends on (a setting, an environment) has its exit in the figure.
  A check that several entries share is drawn where it holds for all of them.
- **A result is what that code gives back**: a status code only where the code answers with one, otherwise the value or the error.
- **An operation of two steps or fewer that never stops early** is one line under its branch.
- **`⚠` on the line under a step**: something the flow needs and no step checks, and what then happens when the code shows it. Write one only after reading every step from the entry to the end of that operation. With none, write none.
- **Wiring done once at start-up**, when the change touches it, is one line at the top.
- **What works as before** is named in a few words where the flow goes off to it, and not drawn.
- **At the bottom, once each**: the file of every short name used above. Below that, for a review, each import the change added against a direction the project states: `against: <file> → <file> — <the rule in a few words>`.
- Descriptions are in the profile's `language`; names stay as they are in the code.
- Line up the descriptions and the `──` within a branch. A full-width character (Japanese, for one) takes two columns.
- At most 30 lines and 5 operations. Name the operations left out on one line at the bottom.

A change that is not set off from outside (a rearrangement, a shared function) is drawn from the nearest caller that is: one operation that passes through the changed lines, the changed steps marked `~`.

**Only what this run read.** Each step, its order, each condition and each result is in code that was read; never how such code usually goes.
When the figure needs a file not read yet (the caller, or a step the change goes through), read those files together in one turn, five at most. What is still unknown is `…`.

**Nothing to draw**: no operation reaches the changed lines (nothing calls them, or only documents, tests or settings changed). Say so in one line; when only `diagram: on` wanted the figure, write nothing about it.

## In a plan

There is no code for the new steps yet, so the figure joins what is there to what will be added:

- From the start to where the new part begins: the steps in today's code that this run read, by their names. A new operation's branch, and a step added to an existing one, begins with `+`.
- A step still to be written has no file or function name: only what it does.
- Each result is the one the list gives: a rule, a decision, or the state it leads to. Where it waits for an answer, the result is `Q<n>`. Every `?` cell of `## States` and every question about what an operation does is there.
```
  ├─ + POST /orders/:id/hold   put an order on hold
  │   ▼ store.find      read the order              ── none ─▶ 404
  │   ▼ +               check its state             ── shipped ─▶ 400
  │   │                                             ── already on hold ─▶ Q1
  │   ▼ +               keep it as on hold ─▶ 200 Order (on hold)
```
- No `⚠`: something left unchecked is a question or a decision in the list.
