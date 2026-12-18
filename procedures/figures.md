# figures — Draw what a change does to the design, and a tour of its code

Read by `overview.md`, and by `review.md` and `plan.md` only when a diagram is wanted (`discipline.md` "Activation"). Two figures, in this order, each under its own heading:

1. **Design**: the same example before and after the change, so that the reader sees what moved, what was added and what is gone.
2. **Code tour**: which files and methods the change goes through, what passes between them, and where to read what.

Write both in the form below, hand them to the script in **one** command, and copy what it prints, character by character, into a plain code block (never Mermaid, never redrawn by hand):
```
python3 <plugin root>/scripts/figure.py <<'FIG'
== Before ── the price is worked out again by every caller
web: Web orderTotal | items 1000 | coupon 10% → 900
job: Invoice job | items 1000 | coupon not applied
db: orders.items | 1000
db > web: items
db > job: items
- the invoice says 1000 where the page said 900
== After ── the price is worked out once, when the coupon is put on
web: POST /orders/o1/coupon | code TEN
use: + applyCoupon | 1 read the order | 2 check the coupon | 3 total = 1000 − 10% | 4 save the order
db: ~ orders | items 1000 | + total 900
job: Invoice job | reads total 900
web > use: o1, TEN
use > db: total
db > job: total
==
r: orders/routes.ts | orderRoutes() | changed [1]
a: apply-coupon.ts | applyCoupon() | new [2]
c: coupon.ts | couponError() | new [3]
s: sqlite-order-store.ts | save() | changed [4]
i: invoice-job.ts | runInvoices() | changed [5]
r > a: order id, code
a > c: coupon, today
a > s: Order with total
s > i: total
FIG
```
`== heading` starts a figure (`==` alone for the tour, which has its heading above the block). `id: line | line` is a box, `id > id: label` an arrow, `- note` a line under the figure. The script places the boxes and breaks long lines; write them in the order to read them, and do not run it again to change how it looks.
No quotation marks, braces or backticks in the lines, and no pipe after the command: the permission check stops those.
When it refuses, change what it names and run it once more. If it cannot run at all (no `python3`), write each arrow as one line, `[from] ──label──▶ [to]`.

Headings (Design, Code tour, Before, After, Check, Stops too), marks, notes and descriptions are in the profile's `language`; names stay as they are in the code.

## Design

- **One example with real values**, the one that shows best what the change is about: an id, a number, an input that the code, a test or the request has. Follow one operation, with the same example, through both panels, to where it ends well; what is refused goes in a note. A value is what is there at that moment. What the code makes but this run cannot work out is named, not invented (`a new key`).
- **Each panel's heading says in a few words how it works**: before, then after. The two headings read one after the other are the change.
- **A box is a part that does something or holds something** (a screen, a function, a table, an outside service), by its name in the code where it has one. In the parts the change is about, number the steps inside the box, in the order they run. A box for a table or a store gives the conditions its query has, as the query writes them (`product_id = $1`, `id = ANY($2)`), and what is written; never how many rows are read or come back (not "one row", "all rows", "only"). Two operations with different steps never share a box: draw the one the change is about, and name the others in a note. At most 5 boxes a panel.
- In the after panel `+` marks what is new and `~` what works differently; what is unmarked works as before. A new route, method or table is `+`, also inside something that was there. What is gone is simply not there; what the example still uses stays, changed or not.
- **Notes**: at most two a panel, what follows from that design that the boxes do not show.
- **Nothing was there before** (a new feature that replaces nothing): no before panel; the heading of the only panel says that it is new.

## Code tour

- **One box per file the change goes through**, never two for the same file: the file, every method an arrow enters by, then `new`, `changed` or `as before`, and its stop `[n]`. A file not changed is drawn only when the way between two changed ones passes through it, and has no stop. The entry of the operation (the handler, the job, the screen) is always drawn. Test files are never boxes.
- **An arrow is a call, a read or a write that the code has**, from the one that calls to the one that is called (for a value sent or read later, from where it comes to where it goes). Its label is what passes, in words the reader knows without opening the file: the values, not "calls". It starts at the part whose code makes the call: a function that only checks or builds a value writes nothing and calls no store. A type that is only imported is no arrow. Calls that were there and still are stay as they are, beside the new ones.
- At most 9 boxes and 7 stops. For a larger change draw the operation it is about from its entry to its end, and put the rest in a note: how many files, and what they are for. No changed file that is not a test is left out without being counted there.
- Where a project rule states which way imports go, and an import the change added goes against it: a note, `against: <file> → <file> — <the rule in a few words>`.

**Under the tour, outside the code block**, two lists:

- **Check** — at most three lines, each pointing at a stop: what the reader should look at because no step takes care of it, and what then happens when the code shows it.
  Write one only after reading every step from the entry to the end of that operation, and what holds outside it (keys and limits of the table, the settings). Two requests at once are worth a line only when something waits (an `await`, another process) between the check and the write. With none, leave the list out.
- **Stops** — one entry per `[n]`, in the order to read them: `[n] method()  file:line — what it does`, and under it the steps inside that matter: the name of what it calls and what that does. The line is the one where that method begins, as it was read.
  Every condition on which the operation ends early is at the stop that has it, with what comes back: `<condition> → <result>`; conditions with the same result share one line.
  The operations are all the ones the change adds, and all the ones that reach a changed method: find who calls it, and read those too. Before writing, go through each from its entry to its end: who is calling, input that cannot be read or is of another type, every check before and after the changed part, every return, every error passed on or thrown (a limit of the table), every setting it depends on.
  A result is what that code gives back: a function that returns a reason returns a reason, and the status code is at the stop that answers with it. Where an error is turned into another on the way, write what comes out at the end.

**Only what this run read.** Each name, value, arrow, condition and line number is in code (or, in a plan, in the list) that was read; never how such code usually goes.
A changed method that is a box is read whole before drawing, from its first line to its last, not only around the changed lines: what a query reads or writes, and what a method checks, is said from all of it. The before panel comes from the `-` lines of the diff and the code around them. When a figure needs a file not read yet (the caller, or a step the change goes through), read those files together in one turn, five at most. What is still unknown is `…`.

**Nothing to draw**: no operation reaches the changed lines (nothing calls them, or only documents, tests or settings changed). Say so in one line; when only `diagram: on` wanted the figures, write nothing about it.

## In a plan

There is no code for the new parts yet:

- **Design**: before is today's code, after is what the list says. A part still to be written has no file or function name: `+` and what it does. A step or a result that waits for an answer is `Q<n>`.
- **Code tour** becomes **Where it goes in**: the files of today that the work goes through, with their methods, and one box per part to be added (`+ <what it does>`), joined by what will pass. Where today's code will itself be changed there is no extra box. Calls of today that stay are still drawn: a new part does not come between them. Stops point at today's `file:line` where there is one.
- No Check list: something left unchecked is a question or a decision in the list. Under **Stops**, each refusal is the one the list gives (a rule, a decision), and what waits for an answer is never written as settled. Go through the list's questions one by one: each one about an operation, also one about whether that operation exists at all, and every `?` cell of `## States`, is there as `Q<n>`.
