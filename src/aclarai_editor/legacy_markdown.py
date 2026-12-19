"""In-memory transformations for legacy generated Markdown.

These formats predate review groups. The host supplies the text and decides
whether to save it. No transformation here grants approval to edit human notes.
"""

import logging
import re
from collections.abc import Iterable, Sequence

logger = logging.getLogger(__name__)

ACLARAI_ID_PATTERN = r"<!-- aclarai:id=(?P<id>[a-zA-Z0-9_]+)\s+ver=(?P<ver>\d+)\s*-->"
ACLARAI_SCORE_PATTERN_TEMPLATE = (
    r"<!-- aclarai:{score_name}=(?P<score>[0-9.]+|null)\s*-->"
)
_BLOCK = re.compile(ACLARAI_ID_PATTERN)
_VERSION = re.compile(r"(aclarai:id=[^\s]+)\s+ver=(\d+)")
_ANCHOR = re.compile(r"\^[a-zA-Z0-9_]+\s*$", re.MULTILINE)


def update_score(
    content: str, block_id: str, score_name: str, score_value: float | None
) -> tuple[str | None, str]:
    """Replace the preceding score line and bump only the specified block."""
    score = (
        "null" if score_value is None else f"{score_value:.2f}".rstrip("0").rstrip(".")
    )
    comment = f"<!-- aclarai:{score_name}={score} -->"
    previous = re.compile(
        ACLARAI_SCORE_PATTERN_TEMPLATE.format(score_name=re.escape(score_name))
    )
    lines: list[str] = []
    found = False
    for line in content.splitlines():
        match = _BLOCK.search(line)
        if match and match["id"] == block_id:
            found = True
            version = int(match["ver"]) + 1
            line = line[: match.start("ver")] + str(version) + line[match.end("ver") :]
            # A score may share a line with prose. Only remove a complete
            # score line, never discard surrounding text or other metadata.
            if lines and previous.fullmatch(lines[-1].strip()):
                logger.debug("Removing old score comment: %s", lines.pop())
            lines.append(comment)
        lines.append(line)
    if not found:
        return None, f"Block ID '{block_id}' not found in the Markdown content."
    return "\n".join(lines), f"Successfully updated score for block '{block_id}'."


def increment_versions(content: str) -> str:
    """Bump every version marker in a regenerated legacy file."""
    return _VERSION.sub(lambda m: f"{m[1]} ver={int(m[2]) + 1}", content)


def add_concept_links(content: str, concept_ids: Iterable[str]) -> str:
    """Insert each missing concept once, before the first anchor if present."""
    for concept_id in dict.fromkeys(concept_ids):
        link = f"[[{concept_id}]]"
        if not concept_id or link in content:
            continue
        anchor = _ANCHOR.search(content)
        section = f"\n\nSee also: {link}"
        if anchor:
            content = (
                content[: anchor.start()] + section + "\n\n" + content[anchor.start() :]
            )
        else:
            content += section
    return content


def add_subject_footer(content: str, subject_names: Sequence[str], title: str) -> str:
    """Keep an existing subject section or insert one before the metadata."""
    if not subject_names or re.search(
        rf"## {re.escape(title)}", content, re.IGNORECASE
    ):
        return content
    footer = f"\n\n## {title}\n\n" + "".join(
        f"- [[Subject:{name}]]\n" for name in subject_names
    )
    marker = re.search(r"<!-- aclarai:id=.*? -->", content, re.DOTALL)
    start = marker.start() if marker else len(content)
    return content[:start] + footer + content[start:]
