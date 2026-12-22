import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from experiments.reasons import ReasonCode

CONTEXT_PAIRS = 15
CONTEXT_FRAMES = CONTEXT_PAIRS + 1
MIN_ACTIVE_PAIRS = 3


@dataclass(frozen=True)
class Placement:
    start_frame: int
    issue: ReasonCode | None = None


def choose_placement(
    active_pairs: Sequence[bool],
    length: int,
    rng: random.Random,
    is_visible_at: Callable[[int], bool],
) -> Placement | None:
    frame_count = len(active_pairs) + 1
    candidates = range(CONTEXT_FRAMES, frame_count - length - CONTEXT_FRAMES + 1)
    if not candidates:
        return None

    def has_active_context(start: int) -> bool:
        before = active_pairs[start - CONTEXT_FRAMES : start - 1]
        after = active_pairs[start + length : start + length + CONTEXT_PAIRS]
        return min(sum(before), sum(after)) >= MIN_ACTIVE_PAIRS

    visible = [start for start in candidates if is_visible_at(start)]
    if not visible:
        return Placement(rng.choice(candidates), ReasonCode.NO_VISIBLE_CHANGE)
    surrounded = [start for start in visible if has_active_context(start)]
    if not surrounded:
        return Placement(rng.choice(visible), ReasonCode.LIMITED_ACTIVITY)
    return Placement(rng.choice(surrounded))
