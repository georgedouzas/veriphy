"""List the claims the records name with `--claim`, each with the highest level its records grant."""

from dataclasses import dataclass
from pathlib import Path

from veriphy.core import level_order, level_trust, resolve
from veriphy.steps import RecordStore, read_record

CLAIM_INPUT = 'claim'
NO_LEVEL = 'none'


@dataclass(frozen=True)
class ClaimRow:
    """A claim the records name.

    Args:
        claim: The claim's name, as `--claim` gave it.
        level: The highest level its records grant, `none` when none grants one.
        trust: That level's trust class, empty for `none`.
        records: How many records name the claim.
    """

    claim: str
    level: str
    trust: str
    records: int

    @property
    def shown_level(self) -> str:
        """The level with its trust class, as reports show it: `robust (reproduction)`, or `none`."""
        return f'{self.level} ({self.trust})' if self.trust else self.level


def list_claims(root: Path) -> list[ClaimRow]:
    """Return each claim some record names, with its highest level, sorted by name.

    Args:
        root: The workspace root.

    Returns:
        The claims.

    Examples:
        >>> import tempfile
        >>> list_claims(Path(tempfile.mkdtemp()))
        []
    """
    resolved = resolve(root)
    rank = {level: position for position, level in enumerate(level_order(resolved))}
    trust = level_trust(resolved)
    found: dict[str, list[str]] = {}
    for path in RecordStore(root).all():
        record = read_record(path)
        claim = record.inputs.get(CLAIM_INPUT)
        if isinstance(claim, str) and claim:
            found.setdefault(claim, []).append(str(record.level or NO_LEVEL))
    rows = []
    for claim, levels in sorted(found.items()):
        best = max(levels, key=lambda level: rank.get(level, -1))
        rows.append(ClaimRow(claim, best, trust.get(best, ''), len(levels)))
    return rows
