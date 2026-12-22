import hashlib
from collections.abc import Iterable
from enum import StrEnum


class Split(StrEnum):
    TUNE = "tune"
    TEST = "test"


def assign_splits(source_ids: Iterable[str], seed: int, tune_sources: int) -> dict[str, Split]:
    ranked = sorted(
        source_ids, key=lambda name: hashlib.sha256(f"{seed}:{name}".encode()).hexdigest()
    )
    tune_count = min(tune_sources, len(ranked) // 2)
    return {
        name: Split.TUNE if rank < tune_count else Split.TEST for rank, name in enumerate(ranked)
    }
