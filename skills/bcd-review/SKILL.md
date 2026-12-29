---
name: bcd-review
description: Review the current code changes, from whether the approach is right and the size fits the job down to correctness and cleanliness, and write the technical report the user decides on a merge by. Use when the user explicitly invokes bcd-review or asks for a correctness-and-cleanliness code review; do not use for general explanations or implementation-only requests.
---

# BCD Review

What is to be done and the code that does it map onto each other. A review looks for where they do not:
first from above, then in the lines.

## Terms

| Term | Definition |
|---|---|
| Request | what the user asked for or approved: their words, the issue, the design; not the PR's description, nor an idea still waiting for their answer |
| Baseline | the code before the change |
| Change | all since the baseline: committed, staged, unstaged, untracked |
| Expectation | written before the change is seen: the fewest steps that do what is asked, the files they touch, roughly how many lines |
| Shape | the tree of files the change touches, with what it adds, edits and removes in each |
| Owner | the one module a rule belongs to |
| Finding | `file:line`, what goes wrong and when, the fix |
| Blocking | a finding that makes the change wrong, unsafe or unasked for; the rest are minor |
| Drift | the change bends the design instead of growing within it |
| Question | what the request leaves open and only the user can settle; not a finding |

## Seven aspects

| Aspect | Asks |
|---|---|
| 1. Request | is all that was asked for done, and nothing else? |
| 2. Approach | is it the right road, or is there a better one? |
| 3. Shape | does the code sit where it belongs? |
| 4. Proportion | does the job need this much? |
| 5. Correctness | is it right, also when things fail or someone means harm? |
| 6. Cleanliness | will it be easy to change? |
| 7. Verification | what was really tried, by whom, and what was not? |

Judge each: **good**, **in doubt**, or **wrong**. The first four decide whether the rest is worth the
time: with one of them wrong, stop, report that, and leave the lines for later. With one of them in
doubt, the verdict is not to merge yet, however clean the lines are.

## Steps

1. **Scope**: find the request, the baseline, the repository's instructions. No request found: report it.
2. **Expect**: from the request and the baseline alone, write the expectation down. Do not open the
   change, nor list its files, yet: once seen, they look reasonable. Where parts are combined or reused,
   or modules' borders move, draw what each uses, with arrows: from the design, or, where it has
   none, your own, marked as inferred.
3. **Compare** it with `git diff --stat` and the untracked files. Far apart: settle why first.
4. **Judge** the aspects in order, by the sections below.
5. **Validate**: the smallest checks that support the conclusion. Passing is no proof; a broken
   environment is no finding.
6. **Report**.

## Request

Each behavior a user would notice traces to the request, and each thing asked for to the place that does
it. A change true to its design may still miss what the user wanted: check against both.

## Approach

The design is under review too, all the more when you wrote or approved it. Ask what it takes for
granted, as an order of steps or a part that has to exist, and what the change would be without that.
A complex way needs proof that the plainest one was tried and failed.
Name the better way and what it saves, or say why the obvious other one was not taken. Not tried, it is a
question to settle, not a verdict.

A design is reviewed by the same seven, before any code: it should state the tree and the lines it
expects, the failures it covers, and how it will be tried.

## Shape

| Change (the closest, or a mix) | Its shape |
|---|---|
| New feature | new code, or an existing construct reused, joined once per client or entry it must reach |
| One more case of a kind | an entry where the kinds are listed, and its implementation |
| Change of behavior | the place that decides it, once |
| Bug fix | the wrong lines, or the missing check, in the owner |
| Contract or model | the definition, then its consumers |
| Refactor | code moved within the modules named; no behavior changed |
| Removal | deletions, and edits where it was used; nothing left that only it used |

| The tree shows | It mostly means |
|---|---|
| one new directory large, a few lines elsewhere | cohesive: good |
| a slice in each of many files | one matter scattered |
| a small bug, many directories | fixed where it shows, not where it is |
| one more of a kind, registered in many places | no single place to join it |
| the largest file is not about the job itself | a roundabout approach |

Against the expectation, not by the looks alone: a new field rightly runs from the model to the page.

Where the expectation has such a drawing, draw the same from the code, by its imports (`──▶`), the names it
writes of modules it does not import (`··▶`) and the places where things are registered, never copied from
the design. Then compare, and mark what differs:

```text
exports/invoices ─┬──▶ shared/paging
                  ├──▶ shared/csv
                  ├──▶ tax-summary          (own)
                  └──▶ date-range           (own)   ✗ shared/ has one

shared/csv ──────────▶ exports/orders               ✗ points back
scripts/check-deps ··▶ exports/orders               ✗ general, yet names one case
```

A difference is no fault yet: ask why first. A part own in two cases may be alike in name only.

## Proportion

Give every part of the change the thing it does, and count the lines by that; tests, comments and moved
lines apart. What maps to nothing asked for is one of three:

| It is | Then |
|---|---|
| wanted by no one | a finding: cut it |
| a need no one stated, as surviving a power cut | a question: the user decides whether it is worth its lines |
| the cost of a roundabout way | back to the approach |

Much code is no finding when the job needs it; say what for. But over twice the lines the design
expected, stop: go back to the approach with the user before any more fixes.

## Correctness

Check the rows that apply, and say what the change does not cover.

| Check | Holds when |
|---|---|
| Contracts | inputs validated, responses as declared, older clients still served |
| A constraint loosened | every consumer down the line still holds with what it now lets through, as an empty file or a null |
| Access | permission and tenant checked where the data is reached; new data followed to everyone who can read it |
| State | transitions, transactions, idempotency, concurrent edits |
| Failure | errors seen and told, none swallowed; realistic edge cases |
| Requests from a page | no stale answer shown, no double submit, refetched after a write |
| What a page shows | loading, error, empty; refresh and back; narrow, long, many |

## Cleanliness

In this order: design, tests, code. While an earlier one is wrong, do not polish a later one.

### Design

After the change, the design still holds: each rule in its owner, dependencies one way, new things
joined where such things are joined.

Check every arrow between modules that the change adds or touches:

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

| Finding | When |
|---|---|
| Direction | the change adds an arrow of a kind marked ✗ above: name both ends; pass the concrete module in as input, or let it register itself |
| Design | a simpler way would not need it: name that way |
| Misplaced | it is not in its owner: name the owner |
| Drift | one decision edited in many places, a special case around the extension point, an old dependency pointing back, a module doing another's job. The fix is a separate task that restores the design without changing behavior, proposed to the user; never a refactor inside this change |
| Dependency | a new library or service the change could do without |

### Tests

| Finding | When |
|---|---|
| Test | it guards no real regression; or it binds to how the code is written, so a rename or a move breaks it; or it matches source text (a schema, a config) where a validator or a real run would check it |

### Code

Each file, down to a type, a branch, a name, a comment: names, duplication, leftovers, comments, types,
the repository's written conventions, functional style. Judge them by the repository's rules and its
code-guide skills, where installed.

Not findings: many files alone, as in a rename; an extension point no real change needs yet; a file or
function that is merely long; taste.

## Verification

Each thing tried, by whom, how: for real, with a stand-in, by reading. What no one tried is said as
plainly.

## Report

To the one who fixes it, or who asked for this review:

1. The aspects not good, and why; where the shape and the size differ from those expected.
2. Findings, blocking first; none is a fine answer.
3. Questions for the user, and problems found outside the request: listed, not fixed, not blocking
   this change.
4. What was not checked, and the risk left.

On a pull request the user decides on, write them the technical report too, by [report.md](report.md),
once the findings are settled, or at once when one of the first four aspects is wrong.

## Limits

- Read-only, unless the user asks for fixes, a commit or a PR.
- Fixes stay within the approved scope; a file outside it needs the design updated first. Then validate
  and go through the aspects again.
- Commit or open a PR "if clean" only with all aspects judged, the first four good, and no blocking
  finding; stage only the files reviewed.
