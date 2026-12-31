# The technical report on a pull request

For the user, who decides on the merge by it. Written like a design, by the Expression table in
[bcd-design](../bcd-design/SKILL.md). Every judgement carries its evidence, a `file:line` or a number.

- Its writer did not write the code. One who approved the design has another, who did neither, review too, and
  puts the findings, once checked against the code, into this one report.
- What the PR or its author says is a claim to check.
- Only the parts with something to say; a small fix fits on half a page.

This is the form:

~~~~markdown
# #12 Cancel an order

does     a buyer cancels an order within 30 minutes of paying; one new column
scope    1a2b3c4..5d6e7f8; design: docs/order-cancel.md
writer   X, approved the design; Y reviewed on their own
size     expected 3 files, +65; actual 4 files, +75 -6
verdict  merge once F1 is fixed

| Aspect | Judgement | Evidence |              ← all eight
|---|---|---|
| Request | good | 3 of 3: `routes.ts:40`, `cancel.ts:18`, `cancel.ts:20` |
| Correctness | **wrong** | F1, `cancel.ts:31` |

## 1. Implementation                          ← read from the code, not from the design

POST /orders/:id/cancel                              routes.ts:40
└─ cancelOrder(tx, by, id, now): Promise<Order>      cancel.ts:12
     ├─ by = order.userId?         no → 404          cancel.ts:18
     ├─ now − paidAt ≤ 30 min?     no → 409 TooLate  cancel.ts:20
     └─ UPDATE … WHERE status = 'paid'               cancel.ts:27

invariant: cancelledAt ≠ null ⇔ status = cancelled

| Existing behavior | Before | Now | Reaches |
|---|---|---|---|
| `format-date.ts:3` | local time | UTC | every order page |

| Decision | Instead of | Because | Cost |
|---|---|---|---|
| condition in the UPDATE | a row lock | no waiting | 0 rows has to be told apart |

## 2. Files                                   ← printed by file-tree.py, beside this file; one line a file

                              actual  expected  does
orders/
├── cancel.ts          [A]  +38  -0        40   the rule and the write
├── routes.ts          [M]  +14  -2        15   the new endpoint
├── cancel.test.ts     [A]  +22  -0        10   a table of the cases; two at once
└── format-date.ts     [R]   +1  -4   not planned   moved here

not planned: `format-date.ts`, the reply needs it. Could be cut: nothing.

## 3. Dependencies                            ← arrows added or touched

orders/cancel ──▶ models/order        ✓
shared/csv    ──▶ orders/format-date  ✗ abstract to concrete: move it to shared/

## 4. Findings                                ← blocking in full, the rest in a table; then those fixed

**F1 A second cancel fails** · `cancel.ts:31` · found by Y, reproduced by X

    if (rows === 0) throw new Error('not updated')

status = cancelled ∧ cancel again → 500; the design: the same order.
Fix: on 0 rows read the order again; a test for it.

| # | Place | Condition → result | Advice |
|---|---|---|---|
| F2 | `routes.ts:44` | id not a number → 500; only read | leave: the page sends numbers |

## 5. To decide                               ← only what the user can settle

| Question | Now | Cost | Advice |
|---|---|---|---|
| may the shop cancel too? | only the buyer | support does it by hand | leave it for now |

## 6. Tests                                   ← always; broken on purpose in a scratch copy

code +53, tests +22; to cut: nothing

| Broken on purpose | Caught by |
|---|---|
| 30 minutes read as 31 | `cancel.test.ts`, table |
| the owner not checked | same table |
| a second cancel throws | **none: F1, add a case** |

## 7. Verification                            ← a failing test: named; also on the baseline?

| What | By | At | Result |
|---|---|---|---|
| `cancel.test.ts` | X | 5d6e7f8 | 4/4 |
| **two cancels at once** | — | — | **not tried** |

## 8. After the merge                         ← migration, configuration, order, way back
~~~~
