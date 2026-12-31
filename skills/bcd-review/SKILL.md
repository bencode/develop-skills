---
name: bcd-review
description: Review the current code changes, from whether the approach is right and the size fits the job down to correctness and cleanliness, and write the technical report the user decides on a merge by. Use when the user explicitly invokes bcd-review or asks for a correctness-and-cleanliness code review; do not use for general explanations or implementation-only requests.
---

# BCD Review

What is to be done and the code that does it map onto each other. A review looks for where they do not:
first from above, then in the lines.

## Expect first

Before opening the change or listing its files, write down from the request and the baseline alone: the fewest
steps that do what is asked, the files they touch, roughly how many lines, and what depends on what. Once
seen, any change looks reasonable. A design that states these is the expectation.

The request is what the user asked for or approved, in their words; not the PR's description.

## Eight aspects

Judge each **good**, **in doubt** or **wrong**, with evidence. One of the first four wrong: stop and report.
One in doubt: not to merge yet.

| Aspect | Asks | Look for |
|---|---|---|
| 1. Request | all that was asked for, and nothing else? | against the user's words, not only the design |
| 2. Approach | is there a better road? | the design is under review too, all the more when you approved it; a complex way needs proof that the plainest failed |
| 3. Shape | does the code sit where it belongs? | one matter scattered over many files; a bug fixed where it shows, not where it is; one more of a kind registered in many places |
| 4. Proportion | does the job need this much? | lines by what they do. Wanted by no one: cut. A need no one stated: ask the user. Over twice the expectation: stop, back to the approach |
| 5. Correctness | also when things fail or someone means harm? | access checked where the data is reached; two at once |
| 6. Cleanliness | will it be easy to change? | design, then code; the repository's own rules |
| 7. Tests | is each way it can break covered, once? | Tests below; on every change to code, however small |
| 8. Verification | what was really tried, by whom? | what no one tried, said as plainly |

Easily missed:

- **Direction**: an arrow added that is ✗ under Dependencies in [bcd-design](../bcd-design/SKILL.md).
- **Drift**: the design is bent, here or before. Proposed as a separate task, never a refactor inside this
  change.
- **A constraint loosened**: follow every consumer down the line.

Not findings: many files alone, a function merely long, an extension point no one needs yet, taste.

## Tests

Held against the list under Tests in bcd-design, the design's own when it has one. In a scratch copy, break the
change in the three to five places that matter, fewer when it has fewer, one at a time, and run its tests.

- None goes red: a test is missing.
- It repeats another, copies configuration, breaks on a rename or matches source text: delete it.
- More test lines than code, or more setup than assertions: go through them one by one.

The review gives the table of what was broken and what caught it; without it the review is not done. Tests to cut
or add are findings, fixed by whoever wrote them before the user is asked to merge.

## Report

Findings, blocking first, each with `file:line`, what goes wrong and when, the fix; none is a fine answer. Then
questions only the user can settle, problems outside the request, and what was not checked. On a pull request
the user decides on, write [the technical report](report.md) too.

Read-only, unless the user asks for fixes, a commit or a PR; fixes stay within the approved scope, and are
reviewed again.
