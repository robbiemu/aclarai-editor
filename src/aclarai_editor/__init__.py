"""Pure local planning. There are deliberately no clients, callbacks or file I/O."""

import hashlib
import json
import re

from aclarai_contracts import (
    API_VERSION,
    Answer,
    Edit,
    EditGroup,
    Evidence,
    Passage,
    Status,
    to_dict,
)
from aclarai_reasoning import Comparison, Risk, compare, originals, risks

__all__ = ["API_VERSION", "plan_edits"]


def _link(path: str, label: str) -> str:
    return f"[[{path.removesuffix('.md')}|{label}]]"


def _safe(path: str) -> bool:
    return bool(
        path and not re.search(r"[\x00-\x1f\[\]#|^\\:<>]|^/|(?:^|/)\.\.?(?:/|$)", path)
    )


def _group(edits: tuple[Edit, ...], rationale: str) -> EditGroup:
    # Offsets and file hashes move after independent edits. The proposed
    # change retains its identity, but every edit still pins its own base.
    content = [
        (e.target.path, e.target.text, e.replacement, e.citations) for e in edits
    ]
    key = json.dumps(to_dict(content), ensure_ascii=True, sort_keys=True)
    return EditGroup(hashlib.sha256(key.encode()).hexdigest(), edits, rationale)


def _comparison(c: Comparison, links: dict[str, str]) -> EditGroup:
    a, b, old = c.primary_frame, c.alternative_frame, c.result_frame
    trial = _link(links[c.evidence[0].ref.unit_id], "observed trial")
    previous = _link(c.result.path, f"{old.measure} trial")
    first = _link(c.primary.path, a.phrase)
    second = _link(c.alternative.path, b.phrase)
    stress = a.stress
    test = f"inject {stress}" if stress == "failures" else f"simulate {stress}"
    pending = f"{test} and measure {a.measure}"
    limits = (
        f"The comparison remains open. The original {old.measure} test excluded {stress}. "
        "A matched rerun is pending and supplies no result yet."
    )
    rationale = f"The studies measured different outcomes. Only the {a.measure} trial tested {stress}."
    targets = (c.result, c.alternative, c.primary)
    prose = (
        (
            f"This result favors {second} for {old.measure} alone. "
            f"To compare it with {first}, rerun this test against both approaches, {pending}."
        ),
        (
            f"The {previous} favors this approach without {stress}. "
            f"Whether it matches {first} on {a.measure} remains open until the proposed rerun with {stress}."
        ),
        (
            f"The {trial} favors this approach for {a.measure} under the tested conditions. "
            f"The {previous} measured a different outcome, so the comparison with {second} remains open. "
            f"The proposed rerun would {pending}."
        ),
    )
    citations = tuple(e.ref for e in c.evidence)
    return _group(
        tuple(
            Edit(
                p,
                p.text + " " + sentence,
                citations,
                tuple(x for x in targets if x != p),
                rationale,
                limits,
            )
            for p, sentence in zip(targets, prose, strict=True)
        ),
        rationale,
    )


def _risk(risk: Risk, links: dict[str, str]) -> EditGroup:
    p = risk.decision
    example = _link(links[risk.evidence[0].ref.unit_id], "omitted inputs")
    reason = (
        "A decision based only on returned inputs can mistake silence for success. "
        "A separate completeness check could prevent this."
    )
    text = (
        f"As in the case of {example}, a missing {risk.item} could escape the count. "
        f"Withhold a required {risk.item} in a test and verify that the decision stays pending."
    )
    edit = Edit(
        p,
        p.text + " " + text,
        tuple(e.ref for e in risk.evidence),
        (),
        reason,
        "This analogy identifies a possible failure mode. No failure here has been demonstrated.",
    )
    return _group((edit,), reason)


def plan_edits(
    evidence: tuple[Evidence, ...],
    passages: tuple[Passage, ...],
    links: dict[str, str] | None = None,
) -> Answer[EditGroup]:
    """Plan against one complete authorized export and a local paragraph snapshot."""
    source = originals(evidence)
    if source.status != Status.COMPLETE:
        return Answer(source.status, reason=source.reason)
    paragraphs = sorted(set(passages), key=lambda p: (p.path, p.start, p.end))
    kept = []
    previous = None
    for p in paragraphs:
        if p.role.lower() in {"generated", "annotation"} or re.search(
            r"<!--\s*aclarai|(?:hindsight|aclarai)-generated", p.text, re.IGNORECASE
        ):
            continue
        if (
            not _safe(p.path)
            or not p.revision
            or p.start < 0
            or p.end - p.start != len(p.text)
        ):
            return Answer(Status.INCOMPLETE, reason="Unsafe or unresolved target.")
        if (
            previous
            and previous.path == p.path
            and (previous.revision != p.revision or previous.end > p.start)
        ):
            return Answer(Status.STALE, reason="Conflicting passage snapshot.")
        kept.append(p)
        previous = p
    local = tuple(kept)
    candidates = (*compare(source.items, local), *risks(source.items, local))
    if not candidates:
        return Answer(
            Status.COMPLETE,
            reason="No unambiguous, unguarded comparison with sufficient context.",
        )
    if not links or any(
        not _safe(links.get(e.ref.unit_id, "")) for c in candidates for e in c.evidence
    ):
        return Answer(Status.INCOMPLETE, reason="A verified reference link is missing.")
    groups = []
    targets = set()
    for candidate in candidates:
        group = (
            _comparison(candidate, links)
            if isinstance(candidate, Comparison)
            else _risk(candidate, links)
        )
        if any(edit.target in targets for edit in group.edits):
            return Answer(
                Status.INCOMPLETE, reason="Competing proposals for one paragraph."
            )
        targets.update(e.target for e in group.edits)
        groups.append(group)
    return Answer(Status.COMPLETE, tuple(groups))
