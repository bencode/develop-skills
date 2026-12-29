# The technical report on a pull request

For the user, who decides on the merge by it. It is written like a design: in code, types, logic, graphs and
tables, by the table under Expression in [bcd-design](../bcd-design/SKILL.md). Every statement has a place,
a type, a condition or a number, so that the reader can check it and disagree.

| Not | But |
|---|---|
| good, suitable, clear | the judgement and its evidence: `file:line` or a number |
| cancelling twice might be a problem | `status = cancelled ∧ cancel again → 500`, `cancel.ts:31` |
| the upload logic was adjusted | `use-upload.ts:19`: concurrency unlimited → ≤ 6 for each instance |
| tests pass | which tests, run by whom, at which commit, 7/7 |

- Its writer did not write the code. One who set or approved the design says so at the top, and has another,
  who did neither, review too: knowing the design, one reads the code along it. There is still one report;
  the other's findings go in once checked against the code.
- It is made from the request, the design and the code, each read by the writer. The PR's description
  and what the author says are claims to check.
- What prose is left, as reasons and advice, is short and in the user's language. Names stay as in the code.

The parts come in this order. The examples are of one change: a buyer may cancel an order within 30 minutes
of paying.

## Top

```text
does     a buyer cancels an order within 30 minutes of paying; no new table, one new column
scope    1a2b3c4..5d6e7f8, 3 commits; design: docs/order-cancel.md
writer   X; did not write the code, approved the design
size     expected 3 files, +65; actual 4 files, +75 -6
verdict  merge once F1 is fixed
```

Never to merge while one of the first four aspects is in doubt or wrong. Then all seven, a line each:

| Aspect | Judgement | Evidence |
|---|---|---|
| 1. Request | good | 3 of 3 asked for: `cancel.ts:12`, `routes.ts:40`, `cancel.ts:20` |
| 5. Correctness | **wrong** | F1, `cancel.ts:31` |

## 1. Implementation

How it works now, read from the code, not copied from the design, and only what the change touches:

| Show | As |
|---|---|
| the way across browser, server and other services, when it crosses them | a graph first, each arrow labelled with what is passed |
| the way through the code | a call tree, each step with `file:line`, and where it stops with what |
| an interface | its type signature; what is valid, as `⇔` and `∧`; a table of status, code and condition |
| writes | their order, the transaction, and the invariant that holds in between |
| behavior that existed before | a table: place, before, now, who else is reached by it |
| each key decision | a table: the problem, the way taken, the obvious other and why not, the cost |

```text
POST /orders/:id/cancel                              routes.ts:40
└─ cancelOrder(tx, by, id, now)                      cancel.ts:12
     ├─ order of by?               no → 404          cancel.ts:18
     ├─ now − paidAt ≤ 30 min?     no → 409 TooLate  cancel.ts:20
     └─ UPDATE … WHERE status = 'paid'               cancel.ts:27
```

## 2. Files

One line for every file, never several put together, with its real path:

```text
git diff -M --numstat 1a2b3c4 5d6e7f8

                              actual  expected  does
orders/
├── cancel.ts          [A]  +38  -0        40   the rule and the write
├── routes.ts          [M]  +14  -2        15   the new endpoint
├── cancel.test.ts     [A]  +22  -0        10   one test for each case
└── format-date.ts     [R]   +1  -4   not planned   moved here, now shared
```

`[A]` added, `[M]` modified, `[D]` deleted, `[R]` moved. Paths and lines come from that command and the
marks from the same with `--name-status`, never from memory. The expected lines come from the design; where
none were written, say so.

Below it, a table with the reason for every file not planned and every one far over what was expected, and
what could be cut, with what is lost by it.

## 3. Dependencies

Every arrow between modules that the change adds or touches, `✓` or `✗` by the graph in
[SKILL.md](SKILL.md); for a `✗`, why and the way to turn it. Where parts are combined, the drawing expected
and the actual one side by side.

```text
orders/cancel ──▶ models/order        ✓ unstable to stable
shared/csv    ──▶ orders/format-date  ✗ abstract to concrete: move format-date to shared/
```

## 4. Findings

Numbered. A blocking one in full:

> **F1 A second cancel fails** · `orders/cancel.ts:31`
>
> ```ts
> if (rows === 0) throw new Error('not updated')   // also when already cancelled
> ```
>
> - When: `status = cancelled ∧ by = userId`, as after a double click.
> - Then: 500; the design says the same order is returned.
> - Fix: on 0 rows read the order again and apply the state table; a test for it.
> - Found by Y, reproduced by X.

The others in a table: number, place, `condition → result`, advice, and whether it was reproduced or only
read; "leave it" is advice too, with its reason. None is a fine answer. Last, what was found and is already
fixed, with its commit.

## 5. To decide

Only what the user alone can settle, each to be answered as it stands: what it does now, what that costs, the
other way, your advice.

## 6. Verification

| What | By | At | Result |
|---|---|---|---|
| `cancel.test.ts` | X | `5d6e7f8` | 4/4 |
| cancel in the browser | the author | `4c5d6e7` | passes; not repeated |
| **two cancels at once** | — | — | **not tried** |

A test that fails is named, with whether the change touches it and whether it fails on the baseline too.

## 7. After the merge

Migrations, configuration, what has to be done first, how to go back, and what changes for whom.

## Length

By what there is to decide, not by lines changed. A small fix has the top and parts 2, 4 and 6, half a page to
a page; the others only when they have something to say. A large or risky change is readable in about ten
minutes.

## Before handing it over

- Every number, name and place was looked up in the code or a run, at the commit it names; the files add up
  to the diff.
- No judgement stands without evidence.
