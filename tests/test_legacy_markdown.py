"""Generated-file transformations operate solely on supplied strings."""

from aclarai_editor.legacy_markdown import (
    add_concept_links,
    add_subject_footer,
    increment_versions,
    update_score,
)


def test_score_targets_only_one_block_and_keeps_other_metrics():
    original = (
        "Other. <!-- aclarai:id=blk_10 ver=2 -->\n"
        "<!-- aclarai:coverage_score=0.98 -->\n"
        "<!-- aclarai:entailed_score=0.70 -->\n"
        "Target. <!-- aclarai:id=blk_1 ver=9 -->\n^blk_1\n"
    )
    updated, _ = update_score(original, "blk_1", "entailed_score", 0.856)
    assert updated == original.rstrip().replace("0.70", "0.86").replace(
        "ver=9", "ver=10"
    )
    second, _ = update_score(updated, "blk_1", "entailed_score", None)
    assert second == updated.replace("0.86", "null").replace("ver=10", "ver=11")
    assert update_score(second, "blk", "entailed_score", 1.0)[0] is None


def test_score_never_drops_prose_on_previous_line():
    prose = "A result. <!-- aclarai:coverage_score=0.3 -->"
    content = f"{prose}\nOther. <!-- aclarai:id=blk ver=1 -->"
    updated, _ = update_score(content, "blk", "coverage_score", 1.0)
    assert updated == (
        f"{prose}\n<!-- aclarai:coverage_score=1 -->\nOther. <!-- aclarai:id=blk ver=2 -->"
    )


def test_insert_links_once_in_submission_order_and_keep_anchors():
    content = "A [[known]] reference.\n<!-- aclarai:id=c ver=1 -->\n^c\n"
    ids = ["first", "known", "next", "first"]
    updated = add_concept_links(content, ids)
    assert updated == (
        "A [[known]] reference.\n<!-- aclarai:id=c ver=1 -->\n"
        "\n\nSee also: [[first]]\n\n\n\nSee also: [[next]]\n\n^c\n"
    )
    assert add_concept_links(updated, ids) == updated
    assert add_concept_links("Body", ["A"]) == "Body\n\nSee also: [[A]]"


def test_subject_footer_precedes_metadata_and_respects_existing_section():
    footer = "<!-- aclarai:id=concept_a ver=4 -->\n^concept_a"
    body = "## Concept: A\n\n"
    original = body + footer
    updated = add_subject_footer(original, ["One", "Two"], "Topics (related)")
    section = "\n\n## Topics (related)\n\n- [[Subject:One]]\n- [[Subject:Two]]\n"
    assert updated == body + section + footer
    assert add_subject_footer(updated, ["More"], "TOPICS (RELATED)") == updated
    assert add_subject_footer(original, [], "Topics") == original
    assert (
        add_subject_footer(body, ["One", "Two"], "Topics (related)") == body + section
    )
    assert increment_versions(updated + "\n<!-- aclarai:id=x ver=1 -->") == (
        updated.replace("ver=4", "ver=5") + "\n<!-- aclarai:id=x ver=2 -->"
    )
