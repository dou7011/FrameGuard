import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from detectors.events import EventKind
from experiments.generate_test import ANNOTATIONS_FILE
from experiments.scoring import Span
from experiments.splits import Split


class EvaluationError(Exception):
    pass


@dataclass(frozen=True)
class AnnotatedVideo:
    file: str
    variant: str
    is_low_discernibility: bool
    sha256: str
    events: Mapping[EventKind, Sequence[Span]]

    @classmethod
    def from_annotation(cls, entry: Mapping[str, object]) -> "AnnotatedVideo":
        events: dict[EventKind, list[Span]] = {EventKind.DELETION: [], EventKind.FREEZE: []}
        for event in entry["events"]:
            kind = EventKind(event["kind"])
            if kind == EventKind.DELETION:
                span = (event["frame"], event["frame"])
            else:
                span = (event["start_frame"], event["end_frame_exclusive"])
            events[kind].append(span)
        return cls(
            file=entry["file"],
            variant=entry["variant"],
            is_low_discernibility=bool(entry["is_low_discernibility"]),
            sha256=entry["sha256"],
            events=events,
        )

    @property
    def event_count(self) -> int:
        return sum(len(spans) for spans in self.events.values())


def load_annotated_videos(dataset_path: Path, split: Split) -> tuple[int, list[AnnotatedVideo]]:
    path = dataset_path / ANNOTATIONS_FILE
    try:
        document = json.loads(path.read_text(encoding="utf-8"))
        versions = [
            AnnotatedVideo.from_annotation(entry)
            for entry in document["versions"]
            if entry["split"] == split
        ]
        seed = document["seed"]
    except FileNotFoundError as error:
        raise EvaluationError(
            f"找不到 {ANNOTATIONS_FILE}，請先用 python -m experiments.generate_test 產生資料集。"
        ) from error
    except (ValueError, KeyError, TypeError) as error:
        raise EvaluationError(f"{ANNOTATIONS_FILE} 格式不正確，請重新產生資料集。") from error
    if not versions:
        raise EvaluationError(f"資料集沒有 {split} 組的影片，請確認來源數量與分組。")
    return seed, versions
