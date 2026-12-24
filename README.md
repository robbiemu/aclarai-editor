# aclarai-editor

This library proposes paragraph edits for people reviewing a Hindsight or Neo4j workspace in [aclarai](https://github.com/robbiemu/aclarai). It compares passages in memory. The user decides whether to apply a group. Ordinary chat publication leaves handwritten notes alone.

## Install the planner

The default client includes the editor. For standalone development on Python 3.11+, use a fresh environment and the extracted 0.6.3 kit. This version requires `aclarai-contracts==0.4.0` and `aclarai-reasoning==0.4.3`. The host links edits to source summaries. Generated subject and concept pages stay outside the set of editable notes.

```sh
python -m pip install --no-index --find-links ./wheels aclarai-editor==0.4.3
```

## Prepare a proposal

Call `plan_edits(evidence, passages, links)` with a complete, revalidated export,
original human paragraphs and a mapping from evidence unit ID to verified
generated reference path without the Markdown extension. The host must exclude
generated notes and annotations before supplying paragraphs. Both
`aclarai-generated` and `hindsight-generated` mark generated material. Each paragraph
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
