---
name: bcd-design
description: Produce an implementation-ready technical design from confirmed requirements and repository context. Use for implementation plans, detailed technical designs, or the Design checkpoint of feature development; not for requirements discovery, visual design, code implementation, or general architecture explanation without a proposed change.
---

# BCD Design

Turn confirmed requirements into a design that leaves the implementer only local coding details to
choose: no behavior, model, contract, construct boundary, dependency direction, persistence semantics or
failure behavior is left to decide.

| Term | Definition |
|---|---|
| Construct | a function, type, component, endpoint, table or job that has a name in the code |
| Abstract | says nothing of any one case; its opposite is concrete |
| Stable | many rely on it and it rarely changes; its opposite is unstable |
| Material decision | choosing otherwise would change behavior, a contract, stored data or a border between modules |
| Overview tree | the directories affected and what each file is for: how the parts lie |
| Boundary tree | every file to write, and nothing else: what the change may touch |

## Before designing

Goal, scope, observable behavior and interaction are taken as confirmed; do not work them out again or
retell the product background.

| Found | Then |
|---|---|
| a requirement missing or contradictory, and the answer would change the implementation | stop and return that gap; do not guess |
| no decision is open | say so; write no design |
| the boundary tree would have 40 entries or more | split into iterations; or, where that is impossible, open the design with the file count and the specific reason |
| otherwise | design, and do not implement |

An iteration leaves the repository building and passing its validation, and has a result of its own to
verify. Design the current one in full; give each later one a line with its goal and the modules it
touches. Never get below 40 by merging files that should stay apart, or with an iteration that works only
once the next one lands.

Write the design where the user asked for it; otherwise in the conversation.

## Expression

Natural language cannot be precise. Say each thing in the language that is exact for it:

| To state | Use |
|---|---|
| types, signatures, a rule that is computed | code: the project's language, or any that states it clearly (TypeScript, Clojure, Scheme) |
| stored data, a protocol | the project's Schema, DDL or DSL (Prisma, PostgreSQL) |
| an invariant, a guard, a calculation, a constraint across records | mathematics and logic: `cancelledAt ≠ null ⇔ status = cancelled` |
| a change of state | `from --[condition]--> to` |
| who depends on whom; which files | a graph with arrows; a tree |
| facts that line up in rows and columns | a table |
| why this way, and what was given up | prose, short |

Never say again in prose what one of these has said. The design is read in a terminal: everything must
read as plain text.

## Taste

It comes from PEP 20, the Zen of Python: of two designs that both meet the requirements, take the one it
would choose.

| Prefer | Over |
|---|---|
| an explicit call: whoever changes something asks for the effect (run a reload, read the file when its value is needed) | background machinery that watches for changes, keeps caches coherent or infers intent |
| a plain file, a command, a recomputation | a cache, a watcher, an elaborate data structure |
| a mechanism that needs no list of edge cases | one that cannot be explained without it |
| a loud, specific failure: what was wrong, how to fix it, the last good state kept | a guess |
| one obvious name and place for each capability | several |
| an existing mechanism or rule | a new one |
| a guarantee (lock, isolation level, idempotency, uniqueness) from code you have read, its mechanism named and any remaining window stated | one that is assumed |
| a narrow gap written down as a known limitation | code to close it |

## Content

Include only what the change affects, sized to the change, in the order below. Cite each existing construct
the design relies on as `path:line`, from code you have read. From the second part on, the examples are of
one change: a buyer may cancel an order within 30 minutes of paying.

### 1. Dependencies

Always name the owning module and the dependency direction kept. Only arrows of a kind marked ✓ are allowed
between modules:

```text
A ──▶ B    A depends on B: A imports B
A ··▶ B    A depends on B: A writes B's name, path or field, without importing it

exports/orders ──▶ shared/paging      ✓ concrete to abstract
shared/paging  ──▶ exports/orders     ✗ abstract to concrete
check-deps     ··▶ exports/orders     ✗ abstract to concrete: a check for all exports names one
exports/orders ──▶ models/order       ✓ unstable to stable
models/order   ──▶ exports/orders     ✗ stable to unstable
app/entry      ──▶ every export       ✓ its job is to assemble them
```

To turn a wrong arrow, pass the concrete module in as input, or let it register itself.

| Draw | When |
|---|---|
| an overview tree, first; then small graphs, one per concern, each arrow labelled with what is passed or called | packages, services or ends change |
| each case with what it uses, its own parts marked | cases are put together from shared parts |
| a reuse table, layer × shared / end-only, and what is deliberately not shared | reuse is the point |

An overview tree. Unchanged siblings may stand in it to show the place; `[A]` and the like may not:

```text
services/feature-x/              ← rules and data loading (shared by all ends)
├── rows.ts                      load order-item × employee rows
└── report.ts                    build report rows
apps/common/feature-x/schemas.ts API contract
```

Cases put together from shared parts:

```text
exports/orders ───┬──▶ shared/paging
                  ├──▶ shared/date-range
                  ├──▶ shared/csv
                  └──▶ refund-rows          (own)

exports/invoices ─┬──▶ shared/paging
                  ├──▶ shared/csv
                  └──▶ tax-summary          (own)
```

### 2. Models and contracts

Exact definitions of whatever crosses files or processes, is stored, carries business state or an invariant,
or controls authorization or idempotency.

```prisma
model Order {
  userId      Int
  status      OrderStatus   // paid | cancelled
  paidAt      DateTime
  cancelledAt DateTime?     // ≠ null ⇔ status = cancelled
}
```

For stored data, also what is read, the condition of each write, who owns the transaction, and what happens
when two write at once:

```sql
-- in the caller's transaction; 0 rows: read the order again and apply part 4
UPDATE orders SET status = 'cancelled', "cancelledAt" = :now
WHERE id = :id AND "userId" = :by AND status = 'paid' AND "paidAt" >= :now - interval '30 minutes'
```

### 3. Constructs

Every construct added or changed that other files use: signature, responsibility, side effects, failures,
dependencies. A private one only when what it is responsible for, or how data flows through it, is a design
decision.

```ts
// orders/cancel.ts: the only place that knows when an order may be cancelled
// writes orders; uses models/order; fails with NotFound | TooLate
cancelOrder(tx: Tx, by: UserId, id: OrderId, now: Date): Promise<Order>
```

### 4. Runtime semantics

Data flow, control flow, state changes and failures, where they decide whether the result is correct.

```text
paid      --[by = userId ∧ now − paidAt ≤ 30 min]--> cancelled
paid      --[by = userId ∧ now − paidAt > 30 min]--> paid, TooLate
cancelled --[by = userId]--> cancelled, the same order returned
any       --[by ≠ userId]--> unchanged, NotFound
```

Only when affected: authorization, tenant scope, concurrency, idempotency, retry, timeout, compatibility,
migration, observability.

### 5. Implementation sequence

The order that dependencies, migrations or compatibility impose, each step with a result to verify:

| Step | Must come first because | Verified by |
|---|---|---|
| 1. add `cancelledAt` | the code writes it | the migration runs on a copy of the data |
| 2. `cancelOrder` | the route calls it | its tests pass |
| 3. the route | | a request cancels an order |

### 6. Validation

In proportion to the real risks, with commands that exist in the repository.

### 7. Implementation boundary

End with the boundary tree. A review compares it with what was written.

```text
orders/
├── schema.prisma     [M]  Order: + cancelledAt                             ~1
├── migrations/       [G]  pnpm prisma migrate dev --name order-cancel
├── cancel.ts         [A]  cancelOrder: the rule and the write             ~40
├── routes.ts         [M]  + POST /orders/:id/cancel, calls cancelOrder    ~15
└── cancel.test.ts    [A]  one test for each line of part 4                ~60

5 files, ~56 lines; tests ~60
```

`[A]` added, `[M]` modified, `[D]` deleted, `[G]` generated. Each file has its responsibility, the concrete
change, the constructs affected and roughly how many lines. A `[G]` whose file name is not known yet has the
command and the output directory instead.

### Reasons

For each material decision that is not obvious: why, and the strongest alternative with why it lost, in one
line. No investigation logs, lists of open options or traceability matrices.

## Before finishing

| Check | Holds when |
|---|---|
| Layers | every layer the change affects is covered |
| Relationships | whatever one part names is defined in another, or cited as `path:line` |
| Definitions | models and types can be copied into the code as they stand |
| Decisions | no material decision is left open |
| Boundary | the tree has every file to write; fewer than 40, or the reason is stated |
