---
name: bcd-design
description: Produce an implementation-ready technical design from confirmed requirements and repository context. Use for implementation plans, detailed technical designs, or the Design checkpoint of feature development; not for requirements discovery, visual design, code implementation, or general architecture explanation without a proposed change.
---

# BCD Design

Turn confirmed requirements into a decision-complete design: the implementer may choose local
coding details, but must not need to decide behavior, models, contracts, construct boundaries,
dependency direction, persistence semantics, or failure behavior.

## Stage Boundary

Assume goal, scope, observable behavior, and interaction are confirmed. Do not repeat requirements
discovery or restate product background. If a missing or contradictory upstream decision would
change the implementation, stop and return that gap instead of guessing.

When the change leaves no decision open, say so instead of writing a design.

Produce only the design; do not implement it. Use the user's requested location; otherwise deliver
it in the conversation.

## Scale

One iteration writes fewer than 40 files, counting every entry of the boundary tree. When the change
needs more, decide before designing:

- Split it into iterations. Each leaves the repository building and passing its validation, with a
  verifiable result of its own. Design the current iteration in full; give each later one a line
  with its goal and the modules it touches.
- Or keep one iteration, and open the design with its file count and the specific reason it cannot
  be split.

Never meet the limit by merging files that should stay apart, or with an iteration that works only
once the next one lands.

## Expression

Natural language cannot be precise. Express the design in formal languages, which are both rich
and exact:

- Code: the project's language and types, or any programming language that states the design
  clearly (TypeScript, Clojure, Scheme).
- Schema: the project's Schema or DDL (Prisma, PostgreSQL), protocol, or DSL.
- Mathematics and logic: calculations, invariants, guards, cross-record constraints, and state
  changes such as `from --[condition]--> to`.
- Tables: facts that line up in rows and columns.

Whatever one of these can state, state it there. Use prose only for what they cannot carry, such as
the reason for a choice or a tradeoff, and keep it short. Never restate code, Schema, or a formula
in prose. The design is read in a terminal, so everything must read as plain text.

## Design Taste

The taste comes from PEP 20, the Zen of Python: when two designs both satisfy the requirements,
prefer the one it would choose.

- Prefer an explicit call over background machinery. The actor that changes something asks for the
  effect (run a reload, read a file when its value is needed) instead of the system watching for
  changes, keeping caches coherent, or inferring intent.
- Distrust clever mechanisms such as caches, watchers, and elaborate data structures when a plain
  file, a command, or a recomputation does the job.
- If explaining a mechanism needs a list of edge cases, look for a design without them.
- Make failures loud and specific: say what was wrong and how to fix it, and keep the last good
  state instead of guessing.
- Give each capability one obvious name and place.
- Reuse an existing mechanism or rule before adding one.
- A guarantee in the design (lock, isolation level, idempotency, uniqueness) must come from code you
  have read. Name the mechanism and state any remaining window.
- Record a narrow remaining gap as a known limitation instead of adding code to close it.

## Content

Include only what the change affects, sized to the change, in the order below. Cite each existing
construct the design relies on as `path:line`, from code you have read.

- **Dependencies.** Always name the owning module and the dependency direction kept. Only arrows of a kind
  marked ✓ are allowed between modules:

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

  Then draw what the change needs:

  | Draw | When | Shows |
  |---|---|---|
  | overview tree | packages, services or ends change; it comes first | affected directories, one-line role per file, `← role / who shares it` per subtree; unchanged siblings allowed for placement; no change markers, which belong to the boundary tree only |
  | small dependency graphs, one per concern | the same, after the tree | the arrows above, labelled with what is passed or called |
  | reuse table, layer × shared / end-only | reuse is the point | also what is deliberately not shared |

  An overview tree:

  ```text
  services/feature-x/              ← rules and data loading (shared by all ends)
  ├── rows.ts                      load order-item × employee rows
  └── report.ts                    build report rows
  apps/common/feature-x/schemas.ts API contract
  ```

  When cases are put together from shared parts, draw each with what it uses, its own parts marked:

  ```text
  exports/orders ───┬──▶ shared/paging
                    ├──▶ shared/date-range
                    ├──▶ shared/csv
                    └──▶ refund-rows          (own)

  exports/invoices ─┬──▶ shared/paging
                    ├──▶ shared/csv
                    └──▶ tax-summary          (own)
  ```

- **Models and contracts.** Exact definitions for anything that crosses files or processes, is
  persisted, carries business state or an invariant, or controls authorization or idempotency. For
  persistence, also the read scope, write predicates, transaction ownership, and concurrency.
- **Constructs.** Every added or changed cross-file construct with its exact signature,
  responsibility, inputs, outputs, side effects, failures, and dependencies. Name a private
  construct only when its responsibility or data flow is a design decision.
- **Runtime semantics.** Data flow, control flow, state transitions, and failure semantics where
  they determine correctness. Authorization, tenant scope, concurrency, idempotency, retry,
  timeout, compatibility, migration, and observability appear only when affected.
- **Implementation sequence.** The order imposed by dependencies, migrations, or compatibility, with
  a verifiable result per step.
- **Validation.** Proportionate to the real risks, with real repository commands.
- **Implementation boundary.** End with one annotated tree of every file to write, marked `[A]`
  added, `[M]` modified, `[D]` deleted, or `[G]` generated, each with its responsibility, concrete
  change, affected constructs, and roughly how many lines, and give its file count and total lines,
  tests apart. A review compares them with what was written. A `[G]` entry whose file name is not
  known in advance gives its generating command and output directory. This tree is the only file
  boundary.

Record only material, non-obvious reasons. For each material decision, give the strongest rejected
alternative and why it lost, in one line. No investigation logs, open option lists, or traceability
matrices.

Before finishing, check that every affected layer is covered, all relationships close, models and
types are exact, no material decision is left open, the boundary tree contains every planned
write, and its file count is under 40 or the reason is stated.
