import hashlib
import json
import sys
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from detectors.events import EventKind
from experiments.annotations import EvaluationError
from experiments.environment import PROJECT_FOLDER
from experiments.files import write_json
from experiments.measurement import MEASUREMENT_MODULES
from experiments.pipelines import EdgeThreshold, LabeledVideo, Settings, tune

RULE_FILES = (
    *(f"detectors/{name}" for name in (*MEASUREMENT_MODULES, "events.py")),
    "experiments/pipelines.py",
    "experiments/scoring.py",
)
TUNING_FILE = "tuning.json"
EVENT_NAMES = {EventKind.DELETION: "刪幀", EventKind.FREEZE: "凍結"}


def hash_rules() -> str:
    digest = hashlib.sha256()
    for name in RULE_FILES:
        digest.update((PROJECT_FOLDER / name).read_text(encoding="utf-8").encode())
    return digest.hexdigest()


def require_tuned_settings(tuning_path: Path, dataset_sha256: str, settings: Settings) -> None:
    try:
        document = json.loads(tuning_path.read_text(encoding="utf-8"))
        selected, tuned_dataset = document["selected"], document["dataset_sha256"]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise EvaluationError(
            f"無法讀取調參結果 {tuning_path.name}，請確認路徑，或重新執行調參組。"
        ) from error
    if tuned_dataset != dataset_sha256:
        raise EvaluationError("調參結果來自不同的資料集，請用同一份資料集重新執行調參組。")
    if selected is None:
        raise EvaluationError("調參結果沒有選出門檻，請先確認調參組的影片。")
    if document.get("rules_sha256") != hash_rules():
        raise EvaluationError("調參後判定規則或計分程式已變更，請用同一份資料集重新執行調參組。")
    if selected != settings.to_document():
        raise EvaluationError(
            "目前的門檻與調參結果不一致，請先把選定的門檻寫入設定，再執行測試組。"
        )


def _find_untuned_kinds(videos: Sequence[LabeledVideo]) -> list[EventKind]:
    return [kind for kind in EVENT_NAMES if not any(video.events[kind] for video in videos)]


def _tuning_warnings(
    videos: Sequence[LabeledVideo],
    failed_count: int,
    untuned: Sequence[EventKind],
    edges: Sequence[EdgeThreshold],
) -> list[str]:
    if not videos:
        return ["調參組沒有成功分析的影片，沒有選出任何門檻。"]
    messages = [
        f"調參組沒有成功分析的{EVENT_NAMES[kind]}影片，{EVENT_NAMES[kind]}門檻維持初始值，不是調參結果。"
        for kind in untuned
    ]
    if failed_count:
        messages.append(f"調參組有 {failed_count} 部影片分析失敗，未列入門檻選擇。")
    messages += [
        f"{edge.pipeline} 的 {edge.name} 選在搜尋範圍邊緣（{edge.value}），更好的門檻可能在範圍外，"
        "請先擴大搜尋範圍並重新調參，不要直接跑測試組。"
        for edge in edges
    ]
    return messages


def _print_tuning_progress(completed: int, total: int) -> None:
    end = "\n" if completed == total else ""
    print(f"\r調參 {completed}/{total}", end=end, file=sys.stderr, flush=True)


def tune_and_report(
    videos: Sequence[LabeledVideo],
    failed_count: int,
    settings: Settings,
    dataset_sha256: str,
    report_path: Path,
) -> Settings:
    result = None
    if videos:
        print("開始調參，影片多時需要幾分鐘。", file=sys.stderr, flush=True)
        result = tune(videos, settings, _print_tuning_progress)
    untuned = _find_untuned_kinds(videos)
    edges = result.edge_thresholds if result else ()
    messages = _tuning_warnings(videos, failed_count, untuned, edges)
    document = {
        "dataset_sha256": dataset_sha256,
        "rules_sha256": hash_rules(),
        "selected": result.settings.to_document() if result else None,
        "analyzed_count": len(videos),
        "failed_count": failed_count,
        "untuned_event_kinds": [str(kind) for kind in untuned],
        "edge_thresholds": [asdict(edge) for edge in edges],
        "warnings": messages,
        "trials": list(result.trials) if result else [],
    }
    write_json(report_path, document)
    for message in messages:
        print(f"注意：{message}", file=sys.stderr)
    return result.settings if result else settings
