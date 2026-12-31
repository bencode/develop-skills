---
name: bcd-fix
description: Fix a reported bug by finding where the existing code is wrong, putting it right there, and proving it there. Use when investigating, planning, implementing, or reviewing a bug fix; not for new features, requirement changes, or refactors that do not fix observed behavior.
---

# BCD Fix

A bug is a place where the code is wrong. Find it, put it right there, prove it there.

## Find it

- Reproduce it first, on the unfixed code. Cannot: say what was tried and what is missing, and stop; no fix by
  guess.
- Say in one line where the code is wrong, `file:line`. It has to explain why there, why then, and why it
  stopped if it did. What is proven and what is supposed are kept apart.
- The report's own cause and remedy are leads, not the plan.
- **Is the wrong rule needed at all?** Ask before mending it: the best fix often deletes.
- `git log` the place. A recent change brought it in: the fix usually completes what that one left out. Fixed
  twice already: the rule is wrong, not one case of it. Stop, tell whoever gave the task, and redesign the rule
  with [bcd-design](../bcd-design/SKILL.md).

## Fix it

- Where it is wrong, never around it in another layer. A sibling path that works: do as it does.
- A retry, a longer timeout, a fallback, a hidden error treat the symptom; only for what is proven to fail by
  chance.
- A new module, entry point, state or flow is a new requirement: stop and report.
- The same mistake elsewhere: same cause, fixed together; another cause, listed.
- Nothing else in the diff. What you notice on the way, however small, is reported, not changed.

## Prove it

- One test was red on the unfixed code, for the reason reported. The other ways this cause can break: as in
  Tests in [bcd-design](../bcd-design/SKILL.md), often two or three rows.
- Gone after a restart, a deploy or a while is no proof.
- Say how far the proof reached: a unit, the real service, or the place where it broke.

## Form

Half a page, before coding; brought up to date when done, with the proof. It goes into the PR.

~~~~markdown
# The composer stays locked after a failed send

seen     a send fails while the stream is down → the composer is locked until a reload
wrong    `use-composer.ts:70`: locked ⇔ some send is unconfirmed; only the stream confirms, and it is down
right    locked ⇔ a request is in flight
change   `use-composer.ts` ~5, `composer.tsx` ~10: the lock goes, the notice stays
instead  a button to reconnect: +600 lines, and the rule stays wrong
also     the same lock elsewhere: none
history  not fixed here before

| Breaks when | Caught by |
|---|---|
| still locked after a failed send | `composer.test.tsx`, red before |
| the draft is lost, or sent twice | same test |
| a failure after an earlier success is hidden | `composer.test.tsx`, second case |

proved   in the component, with a stream that is down; not yet on the live service
~~~~

A fix is reviewed with [bcd-review](../bcd-review/SKILL.md), against this half page.
