# aclarai-editor

Version 1 plans paragraph edits locally and in memory. It has no provider,
inference client, vault access or approval authority. It requires Python 3.11+
and the v1 contracts and reasoning packages.

From this checkout, with the other repositories alongside it, run these
commands in a fresh virtual environment.

```sh
python -m pip install ../aclarai-contracts ../aclarai-reasoning '.[test]'
python -m pytest tests
```

Call `plan_edits(evidence, passages, links)` with a complete, revalidated export,
original human paragraphs and a mapping from evidence unit ID to verified
generated reference path without the Markdown extension. The host must exclude
generated notes and annotations before supplying paragraphs. Each paragraph
uses exact character offsets and a file revision. The planner rejects mixed or
overlapping snapshots and unresolved destinations.

A pending comparison group preserves the measured result and links it to
two hypotheses through a proposed matched test. A separate kind of proposal
explains how excluding absent inputs can bias an aggregate. The planner
withholds that warning when a corresponding safeguard could exist. These are
conservative English language patterns. Ambiguity can cause abstention, and
unsupported phrasing may obscure either a match or a safeguard. Inspect the
original context before approval.

A complete empty answer carries a reason. Stale, incomplete and denied results
must be held. Group identity tracks wording, destinations and evidence
revisions. Every edit still carries exact target and supporting paragraphs,
a rationale and limits. The host and publisher own link verification, diffing,
freshness checks, explicit approval, backup, application and rollback. No
local comparison, identifier, text or inferred link should travel upstream.
