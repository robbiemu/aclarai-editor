import socket
from dataclasses import replace

import pytest
from aclarai_contracts import Evidence, Passage, Ref, Scope, Status

from aclarai_editor import plan_edits

SCOPE = Scope("provider", "workspace", ("red",))
ORIGINAL = "Adaptive retries maintained continuity during brief injected failures. Other conditions were not tested."
OLD = "With faults disabled, periodic retries moved more requests per second."
NOTE = "A fixed schedule might preserve continuity during failures."
OTHER = "Adaptive retries could preserve continuity during failures."
EXAMPLE = "The dashboard looked healthy because non-responding stations were excluded."
DECISION = "The release gate counts only completed checks."


def fact(text=ORIGINAL, key="trial"):
    return Evidence(Ref(SCOPE, "s", key, "r1", 0, len(text)), text, tags=SCOPE.tags)


def paragraph(text, key):
    return Passage(f"study/part-{key}.md", "digest", text, 9, 9 + len(text))


def planning(source, *texts):
    return plan_edits(
        (fact(source),),
        tuple(paragraph(p, i) for i, p in enumerate(texts)),
        {"trial": "generated/study"},
    )


@pytest.mark.parametrize(
    "earlier",
    [
        OLD,
        "With no outages, a constant cadence improved throughput.",
        "The job rate was higher for static retries in a fault-free run.",
        "Evenly spaced attempts served more requests per minute. No disruptions were injected.",
        "A regular timer yielded greater throughput in the absence of errors.",
        "Retrying every 10 seconds increased the processing rate without simulating failures.",
        "The fastest throughput came with uniform intervals. The team never injected faults.",
    ],
)
def test_comparisons(earlier, monkeypatch):
    def blocked(*args):
        pytest.fail("outbound call")

    monkeypatch.setattr(socket, "socket", blocked)
    ans = planning(
        ORIGINAL, earlier, NOTE, OTHER, "A private sentinel. Paint the icon green."
    )
    assert ans.status == Status.COMPLETE
    (group,) = ans.items
    assert group.status == "pending"
    baseline, alt, primary = group.edits
    for edit in group.edits:
        assert edit.replacement.startswith(edit.target.text)
        assert edit.replacement.count("[[") >= 2
        assert "sentinel" not in edit.replacement
        assert edit.citations == (fact().ref,)
        assert set(edit.supporting) == {x.target for x in group.edits if x != edit}
        assert "pending" in edit.limits
    assert (
        "throughput" in baseline.replacement
        and "inject failures" in baseline.replacement
    )
    assert "measure continuity" in baseline.replacement
    assert "open" in alt.replacement and "generated/study" in primary.replacement


def test_new_domain_reverses_strategy_and_metric():
    (group,) = planning(
        "A fixed schedule preserved yield during drought.",
        "Dynamic irrigation lowered cost without drought.",
        "An adaptive schedule could improve yield under water shortages.",
        "A regular timer may improve yield during a dry spell.",
    ).items
    assert "simulate drought and measure yield" in group.edits[0].replacement


@pytest.mark.parametrize(
    "invalid",
    [
        "Periodic retries raised throughput.",
        "Fixed schedules reduced throughput without failures.",
        "Regular pacing did not improve throughput without errors.",
        "Regular pacing might improve throughput without errors.",
        "Regular pacing improved continuity without failures.",
        "Regular pacing improved throughput during outages.",
        "Regular pacing improved throughput during drought.",
        "Manual resets improved throughput without faults.",
        "The test measured throughput with periodic retries and no failures.",
        "Both variable and periodic schedules improved throughput without errors.",
        "Fixed pricing improved throughput without failures.",
        "Regular retries got less throughput than a control that did more work without errors.",
        "The control beat the fixed schedule on throughput without faults.",
        "Fault-free tests favored another policy over fixed schedules for throughput.",
        "The fixed schedule saw higher throughput, but fault injection was disabled only for the control.",
    ],
)
def test_no_guessing(invalid):
    assert not planning(ORIGINAL, invalid, NOTE, OTHER).items


def test_opposite_and_missing_context():
    notes = tuple(paragraph(p, i) for i, p in enumerate((OLD, NOTE, OTHER)))
    assert not plan_edits((fact(),), notes[:2], {"trial": "study"}).items
    for contrary in (
        "Adaptive retries failed to maintain continuity during failures.",
        "The fixed schedule increased continuity during failures.",
        "Adaptive retries degraded continuity.",
    ):
        assert not plan_edits(
            (fact(), fact(contrary, "contra")),
            notes,
            {"trial": "study", "contra": "other"},
        ).items
    assert not planning(
        "Adaptive retries maintained continuity.", OLD, NOTE, OTHER
    ).items


def test_stable_group_reordering_and_validation():
    notes = tuple(paragraph(p, i) for i, p in enumerate((OLD, NOTE, OTHER)))

    def run(changes, links=None):
        return plan_edits((fact(),), changes, links)

    a = run(notes, {"trial": "study"})
    assert a == run(notes[::-1], {"trial": "study"})
    shifted = tuple(
        replace(p, revision="new", start=p.start + 5, end=p.end + 5) for p in notes
    )
    assert run(shifted, {"trial": "study"}).items[0].id == a.items[0].id
    assert run(notes).status == Status.INCOMPLETE
    assert run(notes, {"trial": "x]] ![[other"}).status == Status.INCOMPLETE
    assert run(notes + (replace(notes[0], revision="new"),)).status == Status.STALE
    assert run((replace(notes[0], path="../bad.md"),)).status == Status.INCOMPLETE
    for role in ("annotation", "generated"):
        assert not run(
            (replace(notes[0], role=role), *notes[1:]), {"trial": "study"}
        ).items
    assert not planning(ORIGINAL, OLD + " <!-- aclarai:applied -->", NOTE, OTHER).items
    for marker in ("aclarai-generated", "hindsight-generated"):
        assert not planning(ORIGINAL, OLD + " " + marker, NOTE, OTHER).items


@pytest.mark.parametrize(
    "target",
    [
        DECISION,
        "Deployment depends solely on checks that have finished.",
        "The merge decision considers just jobs that returned results.",
        "The score averages only submitted questionnaires.",
        "The poll aggregates only the responses that arrived.",
    ],
)
def test_omitted_population_transfer(target):
    (g,) = planning(EXAMPLE, target, "Style the green icon for the dashboard.").items
    (edit,) = g.edits
    assert edit.target.text == target
    assert "Withhold" in edit.replacement and "could" in edit.replacement


@pytest.mark.parametrize(
    "guard",
    [
        "A mandatory guard blocks release if any required check is missing.",
        "We require every expected job to report before deployment.",
        "When a test never ran, merging is blocked.",
        "We fail closed on absent results from a build.",
        "The pipeline cannot pass unless each check returns.",
        "A missing test prevents promotion.",
        "The release validator reconciles received checks against the manifest.",
    ],
)
def test_counterexample_elsewhere(guard):
    assert not planning(EXAMPLE, DECISION, guard).items
    assert not planning(EXAMPLE, DECISION + " " + guard).items
    assert not plan_edits(
        (fact(EXAMPLE), fact(guard, "guard")),
        (paragraph(DECISION, 1),),
        {"trial": "study"},
    ).items


@pytest.mark.parametrize(
    "seen",
    [
        "The dashboard looked healthy.",
        "The dashboard was not green because silent devices were excluded.",
        "The report could look normal if silent stations were ignored.",
        "The display stayed green even though all stations reported.",
        "The display stayed green. Silent stations were never omitted.",
        "A dashboard now tracks missing readings after an earlier green status.",
    ],
)
def test_insufficient_mechanism(seen):
    assert not planning(seen, DECISION).items


def test_undirected_reminder_does_not_hide_a_result():
    reminder = "Plot throughput for the regular timer during normal operation."
    assert planning(ORIGINAL, OLD, NOTE, OTHER, reminder) == planning(
        ORIGINAL, OLD, NOTE, OTHER
    )


@pytest.mark.parametrize(
    "invalid",
    [
        "The team recanted an earlier claim of higher throughput under steady intervals in normal conditions.",
        "The periodic approach increased throughput. No outage log was kept.",
        "The constant timer improved throughput but the team did not record disruptions.",
    ],
)
def test_unsupported_situations(invalid):
    assert not planning(ORIGINAL, invalid, NOTE, OTHER).items


def test_denominator_rule_is_distinct_from_a_hypothetical_or_styling():
    seen = "A survey appeared unanimous after members who quit responding dropped out of the total."
    policy = "Participants with missing ballots do not contribute to the poll total."
    assert planning(seen, policy).items
    assert not planning(
        seen, policy, "Polls cannot close until the final ballot arrives."
    ).items
    for unknown in (
        "We wonder whether the poll averages only completed ballots.",
        "Pick a blue background only for completed ballots in the poll.",
    ):
        assert not planning(seen, unknown).items


def test_unrelated_report_does_not_suppress_a_verified_incident():
    correction = fact("The missing devices were counted after all.", "correction")
    independent = replace(
        correction, ref=replace(correction.ref, source_id="unrelated")
    )

    def run(other):
        return plan_edits(
            (fact(EXAMPLE), other), (paragraph(DECISION, 0),), {"trial": "study"}
        )

    assert not run(correction).items
    assert run(independent).items
    assert not planning(
        EXAMPLE, "The dashboard uses badges only for submitted reports."
    ).items
