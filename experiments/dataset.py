from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from enum import StrEnum

from experiments.edits import ACTIVE_PIXEL_RATIO, CHANGED_GRAY_LEVEL, Deletion, Edit, Freeze
from experiments.encoding import CRF, PIXEL_FORMAT, PRESET, VIDEO_CODEC
from experiments.placement import CONTEXT_PAIRS, MIN_ACTIVE_PAIRS
from experiments.reasons import Reason, ReasonCode
from experiments.sources import Source
from experiments.splits import Split

SCHEMA_VERSION = 1
NORMAL_VARIANT = "normal"


class DatasetError(Exception):
    pass


class VersionStatus(StrEnum):
    GENERATED = "generated"
    NOT_GENERATED = "not_generated"
    VERIFICATION_FAILED = "verification_failed"


@dataclass(frozen=True)
class Variant:
    edit_type: type[Edit] | None = None
    length: int = 0

    @property
    def name(self) -> str:
        return f"{self.edit_type.kind}_{self.length}" if self.edit_type else NORMAL_VARIANT


VARIANTS = (
    Variant(),
    *(Variant(Deletion, length) for length in (5, 15, 30)),
    *(Variant(Freeze, length) for length in (15, 30, 60)),
)


def _reason_entry(reason: Reason | None) -> dict[str, str] | None:
    return asdict(reason) if reason else None


@dataclass(frozen=True)
class Version:
    source: Source
    split: Split
    variant: Variant
    status: VersionStatus
    file: str | None = None
    frame_count: int | None = None
    sha256: str | None = None
    edit: Edit | None = None
    placement_issue: ReasonCode | None = None
    is_position_confirmed: bool | None = None
    reason: Reason | None = None

    @property
    def is_low_discernibility(self) -> bool | None:
        if self.status == VersionStatus.NOT_GENERATED:
            return None
        return self.placement_issue == ReasonCode.NO_VISIBLE_CHANGE

    @property
    def notices(self) -> list[str]:
        reasons = [self.reason] if self.reason else []
        if self.placement_issue:
            reasons.append(Reason.of(self.placement_issue))
        if self.is_position_confirmed is False:
            reasons.append(Reason.of(ReasonCode.POSITION_UNCONFIRMED))
        return [reason.message for reason in reasons]

    def _shared_entry(self) -> dict[str, object]:
        return {
            "file": self.file,
            "source_id": self.source.source_id,
            "split": str(self.split),
            "variant": self.variant.name,
            "fps": self.source.info.fps,
            "frame_count": self.frame_count,
            "sha256": self.sha256,
            "is_low_discernibility": self.is_low_discernibility,
        }

    def to_manifest_entry(self) -> dict[str, object]:
        issue = Reason.of(self.placement_issue) if self.placement_issue else None
        return self._shared_entry() | {
            "status": str(self.status),
            "reason": _reason_entry(self.reason),
            "placement_issue": _reason_entry(issue),
            "is_position_confirmed": self.is_position_confirmed,
        }

    def to_annotation(self) -> dict[str, object]:
        rate = self.source.info.nominal_rate
        return self._shared_entry() | {
            "modified_length": self.variant.length,
            "events": [self.edit.to_event(rate)] if self.edit else [],
        }


def _source_entry(source: Source, split: Split) -> dict[str, object]:
    return {
        "file_name": source.path.name,
        "source_id": source.source_id,
        "split": str(split),
        "width": source.info.width,
        "height": source.info.height,
        "fps": source.info.fps,
        "frame_count": source.info.frame_count,
        "reason": None,
    }


@dataclass(frozen=True)
class RejectedSource:
    file_name: str
    reason: Reason
    split: Split | None = None

    def to_manifest_entry(self) -> dict[str, object]:
        return {
            "file_name": self.file_name,
            "source_id": None,
            "split": str(self.split) if self.split else None,
            "reason": _reason_entry(self.reason),
        }


@dataclass(frozen=True)
class SourceSelection:
    sources: Sequence[Source]
    rejected: Sequence[RejectedSource]
    splits: Mapping[str, Split]
    requested_tune: int | None = None


@dataclass(frozen=True)
class Dataset:
    seed: int
    selection: SourceSelection
    versions: Sequence[Version]

    @property
    def split_sizes(self) -> Counter[Split]:
        return Counter(self.selection.splits.values())

    def to_manifest(self) -> dict[str, object]:
        return {
            "schema_version": SCHEMA_VERSION,
            "seed": self.seed,
            "splits": {
                "requested_tune": self.selection.requested_tune,
                "tune": self.split_sizes[Split.TUNE],
                "test": self.split_sizes[Split.TEST],
            },
            "encoder": {
                "codec": VIDEO_CODEC,
                "preset": PRESET,
                "crf": CRF,
                "pixel_format": PIXEL_FORMAT,
                "audio": "removed",
            },
            "selection": {
                "context_pairs": CONTEXT_PAIRS,
                "min_active_pairs": MIN_ACTIVE_PAIRS,
                "changed_gray_level": CHANGED_GRAY_LEVEL,
                "active_pixel_ratio": ACTIVE_PIXEL_RATIO,
            },
            "sources": [
                *(
                    _source_entry(source, self.selection.splits[source.source_id])
                    for source in self.selection.sources
                ),
                *(rejected.to_manifest_entry() for rejected in self.selection.rejected),
            ],
            "versions": [version.to_manifest_entry() for version in self.versions],
        }

    def to_annotations(self) -> dict[str, object]:
        return {
            "schema_version": SCHEMA_VERSION,
            "seed": self.seed,
            "versions": [
                version.to_annotation()
                for version in self.versions
                if version.status == VersionStatus.GENERATED
            ],
        }
