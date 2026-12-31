---
name: bcd-design
description: Produce an implementation-ready technical design from confirmed requirements and repository context. Use for implementation plans, detailed technical designs, or the Design checkpoint of feature development; not for requirements discovery, visual design, code implementation, or general architecture explanation without a proposed change.
---

# BCD Design

Turn confirmed requirements into a design that leaves only local coding details open. Do not work the
requirements out again, and do not implement.

Whoever will write the code writes the design. Handed a design by someone else, they run bcd-design again
themselves, and code only once theirs is approved. Who hands the work out gives the goal, the scope and the
acceptance, not files or how to split them.

- A requirement is missing or contradictory and would change the implementation: return that gap.
- No decision is open: say so, write no design.
- 40 files or more: split into iterations, each building, passing and verifiable by itself; design the first
  in full, a line for each later one. Cannot be split: open with the file count and why.

Write it where the user asked; otherwise in the conversation.

## Expression

Natural language cannot be precise. Say each thing in the language that is exact for it, and never again in
prose. It is read in a terminal, as plain text.

| To state | Use |
|---|---|
| types, signatures, computed rules | code: the project's language, or TypeScript, Clojure, Scheme |
| stored data, protocols | Schema, DDL, DSL |
| invariants, guards, constraints | logic: `cancelledAt ≠ null ⇔ status = cancelled` |
| changes of state | `from --[condition]--> to` |
| dependencies; files | a graph with arrows; a tree |
| facts in rows and columns | a table |
| why, and what was given up | prose, short |

## Taste

The Zen of Python. An explicit call over background machinery; a plain file or a recomputation over a cache;
what exists over something new; a loud failure over a guess. A mechanism that needs a list of edge cases is
the wrong one. A guarantee (lock, isolation, uniqueness) comes from code you have read. A narrow gap is noted
as a known limitation, not closed with more code.

## Dependencies

The abstract does not depend on the concrete, nor the stable on the unstable. A name counts, not only an
import:

```text
A ──▶ B    A imports B
A ··▶ B    A writes B's name, path or field

exports/orders ──▶ shared/paging      ✓ concrete to abstract
check-deps     ··▶ exports/orders     ✗ abstract to concrete: a check for all exports names one
exports/orders ──▶ models/order       ✓ unstable to stable
models/order   ──▶ exports/orders     ✗ stable to unstable
app/entry      ──▶ every export       ✓ its job is to assemble them
```

A wrong arrow is turned by passing the concrete module in, or letting it register itself.

## Tests

List the ways the change can break that matter; cover each once, at the cheapest level that can fail for the
real reason. The number of tests follows from the list. The list is part of the design; a test not on it is not
written: one found missing while coding goes on the list first.

A test is the first user of the code: what is hard to test is hard to use, and shows where the design should
move. Many replacements, a long setup, a rule reached only through a page or a database: change the design,
not the test. Take the rule out of the reads and writes around it, or pass them in. Listing the tests while
designing brings this out before any code is written. Never an entry point only tests use.

- Inputs that take the same path are one case. Cases of one rule are rows of a table.
- Not covered again: what types or another test already hold. Not a test: a copy of configuration or wording.
- Our own modules run for real; replace only what lies outside: network, clock, third parties. SQL,
  transactions and concurrency need a real database.
- Interface: its rules as pure functions; a key flow in a real browser; looks are checked by eye, with a
  screenshot in the report, and leave no test.
- What only proves today's work is run, reported and deleted.

## Form

Only the parts the change affects, sized to it. Existing code is cited as `path:line`, from code you have read.

~~~~markdown
# Cancel an order within 30 minutes of paying

## 1. Dependencies               ← when modules change: a tree of how they lie, then the arrows

services/orders/                 ← owns the rule; web and admin share it
├── cancel.ts                    when an order may be cancelled
└── routes.ts                    its endpoints

web/order-page ───┬──[orderId]──▶ orders/routes ──▶ orders/cancel ──▶ models/order
                  ├──▶ shared/dialog
                  └──▶ countdown   (own)

## 2. Models and contracts       ← whatever is stored or crosses files or processes, exact

model Order {
  status      OrderStatus   // paid | cancelled
  paidAt      DateTime
  cancelledAt DateTime?     // ≠ null ⇔ status = cancelled
}

## 3. Constructs                 ← used by other files: signature, responsibility, side effects, failures

// orders/cancel.ts: the only place that knows when an order may be cancelled; writes orders
cancelOrder(tx: Tx, by: UserId, id: OrderId, now: Date): Promise<Order>   // NotFound | TooLate

## 4. Runtime semantics          ← state, failure, concurrency, access: what decides correctness

paid      --[by = userId ∧ now − paidAt ≤ 30 min]--> cancelled
paid      --[by = userId ∧ now − paidAt > 30 min]--> paid, TooLate
cancelled --[by = userId]--> cancelled, the same order returned
any       --[by ≠ userId]--> unchanged, NotFound
two at once: UPDATE … WHERE id = :id AND status = 'paid'; 0 rows: read again, apply the lines above

## 5. Tests                      ← always: each way it can break, and the one test that would catch it

| Breaks when | Caught by | Level |
|---|---|---|
| cancelled at 31 minutes, or refused at 30 | `cancel.test.ts`, table | pure function |
| cancelling again fails | same table | pure function |
| someone else's order is cancelled | same table | pure function |
| two at once both write | `cancel.test.ts` | real database |
| the button stays after the limit | by eye, a screenshot in the report | no test kept |

## 6. Sequence and validation    ← the order that is imposed; real commands

## 7. Implementation boundary    ← every file to write and no other; a review compares it with the code

services/orders/
├── schema.prisma     [M]  Order: + cancelledAt                             ~1
├── migrations/       [G]  pnpm prisma migrate dev --name order-cancel
├── cancel.ts         [A]  cancelOrder: the rule and the write             ~40
├── routes.ts         [M]  + POST /orders/:id/cancel                       ~15
└── cancel.test.ts    [A]  4 cases in one table; two at once               ~30
web/order-page/
└── cancel.tsx        [A]  the button, the dialog, the countdown           ~50

6 files, ~106 lines; tests ~30      [A] added [M] modified [D] deleted [G] generated

## Reasons                       ← not obvious ones: why, and the strongest alternative, a line each
~~~~

Where reuse is the point, add a table, layer × shared / end-only, and what is deliberately not shared.
