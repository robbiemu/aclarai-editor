# aclarai-editor

The v1 interface plans paragraph edits locally and in memory. It has no provider,
inference client, vault access or approval authority. It requires Python 3.11+
and the v1 contracts and reasoning packages.

For the 0.2.0 beta, use the offline wheelhouse or, once published, run
this command in a fresh virtual environment.

```sh
python -m pip install aclarai-editor==0.2.0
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

The legacy Markdown transformations live in `aclarai_editor.legacy_markdown`. The host selects when to use them. Run `python -m pytest tests` against the installed package from a source distribution with its test extra.
