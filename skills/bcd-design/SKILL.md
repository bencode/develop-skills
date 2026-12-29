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
- Composition and dependencies: when the change combines or reuses parts, or moves the borders between
  modules, list in Clojure what each case is made of, and who may use whom. Choose the words, and say
  first what each place in them is; `{}` where many fields would be mixed up. It is read and compared,
  not run: the structure alone, no implementation. Not for a bug fix, a wording, or a change within one
  module.

  ```clojure
  ;; (export name shared-parts own-parts)   (may-use module modules)
  (def shared '[paging date-range csv])

  (export orders   [paging date-range csv] [refund-rows])
  (export invoices [paging csv]            [tax-summary])

  (may-use exports [shared])
  (may-use shared  [])
  ```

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

- Start from the plainest way, and ask of each part whether the change could do without it. Take the
  more complex way only once the plain one was tried and failed, and say how it failed.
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

- **Dependencies.** Always name the owning module and the dependency direction kept. When packages,
  services, or ends change, open with an overview tree of the affected directories (unchanged
  siblings allowed for placement; one-line role per file; `← role / who shares it` per subtree; no
  change markers, which belong to the boundary tree only), then small plain-text graphs per
  concern: arrows from dependent to dependency, edge labels for what is passed or called. Add a
  reuse table (layer × shared / end-only) when reuse is the point, and name what is deliberately
  not shared.

  ```text
  services/feature-x/              ← rules and data loading (shared by all ends)
  ├── rows.ts                      load order-item × employee rows
  └── report.ts                    build report rows
  apps/common/feature-x/schemas.ts API contract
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
