# The technical report on a pull request

For the user, who decides on the merge without reading the code. Having read it, they have reviewed the
change from above: they know how it works, why so, what it costs, and can disagree. A list of checks
that passed lets them only trust and agree: it is not a report.

- Its writer did not write the code. One who set or approved the design says so at the top.
- It is made from the request, the design and the code, each read by the writer. The PR's description
  and what the author says are claims to check.
- It is in the user's language, in plain words, a term explained where it is first used. Types, Clojure,
  models, formulas and ASCII drawings are welcome where they are clearer than words, each with a line
  saying what it shows.

## Top

The verdict in one line, never to merge while one of the first four aspects is in doubt; what the change
does in two. Then the **choices**: where one could decide
otherwise, what it does now, what that costs, your advice. This is what the user decides on.

## The seven aspects

Always these, in this order, each opening with its judgement: good, in doubt, wrong.

| Aspect | Shown as |
|---|---|
| 1. Request | a table: what was asked, the place that does it, whether it holds; what is missing or extra |
| 2. Approach | how it worked before and what was wrong with that; the steps now, as a small diagram; for each key decision the problem, the way taken, why not the obvious other, the cost |
| 3. Shape | the tree with lines added and what each part does, beside the one expected; then what it says: cohesive or scattered, anything missed, whether the largest part does the job itself; where parts are combined, the two drawings side by side |
| 4. Proportion | a table: each thing done, its lines, whether that fits; what could be cut, and what is lost with it |
| 5. Correctness | a table: what may happen, what comes of it; what it does not cover; what was wrong and whether it is fixed |
| 6. Cleanliness | a few sentences: what is well made, what is not; the one or two functions worth reading |
| 7. Verification | a table: what, who, how; what no one tried in bold |

Last, **after the merge**: what changes for whom, and what has to be done first.

## Length

By what there is to decide, not by lines changed.

- A small fix: all seven, a line for one with nothing to say; half a page to a page in all.
- A large or risky change: readable in about ten minutes.

## Before handing it over

- Every number, name and place in it was looked up in the code or a run, at the commit it names, and the
  tree adds up to the diff.
- A test another ran is theirs in the table, not yours.
- Each choice can be answered as it stands, without the code.
