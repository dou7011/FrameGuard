import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


def project_path(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value.strip() or Path(value).is_absolute():
        raise ValueError(f"必須指定專案相對路徑：{value!r}")
    path = (root / value).resolve(strict=True)
    if not path.is_relative_to(root):
        raise ValueError(f"路徑超出專案：{value}")
    return path


def load_checks(root: Path, config: dict) -> list[tuple[str, Path, list[str]]]:
    if not isinstance(config, dict) or not isinstance(config.get("checks"), list) or not config["checks"]:
        raise ValueError("quality.json 至少需要一個核准的必要檢查")
    commands = {}
    for entry in config["checks"]:
        if not isinstance(entry, dict):
            raise ValueError("checks 每一項都要提供 name、cwd 與 argv")
        name, argv = entry.get("name"), entry.get("argv")
        if not isinstance(name, str) or not name.strip() or name in commands:
            raise ValueError(f"檢查名稱空白或重複：{name!r}")
        if not isinstance(argv, list) or not argv or not all(isinstance(a, str) and a.strip() for a in argv):
            raise ValueError(f"{name} 的 argv 必須是非空字串陣列")
        cwd = project_path(root, entry.get("cwd"))
        if not cwd.is_dir():
            raise ValueError(f"{name} 的 cwd 不是目錄")
        commands[name] = (cwd, argv)

    contracts = config.get("contracts")
    reason = config.get("noContractsReason")
    if not isinstance(contracts, list) or not contracts and (not isinstance(reason, str) or not reason.strip()):
        raise ValueError("須列 contracts；無契約時填 [] 並提供 noContractsReason")
    ids = set()
    for case in contracts:
        if not isinstance(case, dict):
            raise ValueError("契約必須提供 id、fixture、consumer 與 provider")
        code = case.get("id")
        if not isinstance(code, str) or not re.fullmatch(r"CT-[0-9]{3,}", code) or code in ids:
            raise ValueError(f"契約 ID 格式錯誤或重複：{code!r}")
        ids.add(code)
        sides = (case.get("consumer"), case.get("provider"))
        if not all(isinstance(side, str) and side in commands for side in sides):
            raise ValueError(f"{code} 缺少已登記的消費端或提供端檢查")
        if commands[sides[0]] == commands[sides[1]]:
            raise ValueError(f"{code} 的兩側必須各自驗證，不得重用同一命令")
        fixture = project_path(root, case.get("fixture"))
        if not fixture.is_file() or not fixture.read_bytes().strip():
            raise ValueError(f"{code} 必須有非空的共用契約檔案")
        if fixture.suffix == ".json":
            data = json.loads(fixture.read_text(encoding="utf-8"))
            if not isinstance(data, dict) or not data:
                raise ValueError(f"{code} 的 JSON 契約不可空白")
            if "cases" in data and (data.get("id") != code or not isinstance(data["cases"], list)
                                    or not data["cases"]):
                raise ValueError(f"{code} 的契約案例或 ID 不符")
        print(f"{code}：{sides[0]} ↔ {sides[1]}（{case['fixture']}）", flush=True)
    if not contracts:
        print(f"契約不適用：{reason}", flush=True)
    return [(name, cwd, argv) for name, (cwd, argv) in commands.items()]


def run(root: Path, docs_only: bool, project_only: bool, baseline: str | None = None) -> int:
    checks = []
    receipt = None
    if not project_only:
        sync = project_path(root, "docs/ai/sync.py")
        checks.append(("文件一致性", root, [sys.executable, str(sync), "--check"]))
    if not docs_only:
        raw = project_path(root, "docs/ai/quality.json").read_bytes()
        config = json.loads(raw.decode("utf-8"))
        checks.extend(load_checks(root, config))
        if baseline is not None:
            if not project_only or not baseline.strip() or baseline.strip() == "無" or len(baseline.splitlines()) != 1:
                raise ValueError("--baseline 只搭配 --project，請提供本次工作區識別")
            receipt = {"baseline": baseline.strip(), "config": hashlib.sha256(raw).hexdigest(),
                       "contracts": [case["id"] for case in config["contracts"]], "checks": []}
    if not checks:
        raise ValueError("未選定任何檢查")
    for name, cwd, argv in checks:
        print(f"執行：{name}（{cwd.relative_to(root)}）", flush=True)
        executable = shutil.which(argv[0]) if sys.platform == "win32" else None
        try:
            code = subprocess.run([executable or argv[0], *argv[1:]], cwd=cwd, timeout=900).returncode
        except subprocess.TimeoutExpired:
            code = None
        if receipt is not None:
            receipt["checks"].append({"name": name, "cwd": cwd.relative_to(root).as_posix(),
                                      "argv": argv, "exitCode": code})
        if code != 0:
            reason = "超過 900 秒" if code is None else f"退出碼 {code}"
            print(f"未通過：{name}（{reason}），後續檢查未執行", file=sys.stderr)
            break
    if receipt is not None:
        receipt["time"] = datetime.now(timezone.utc).isoformat()
        print("- 關卡結果：" + json.dumps(receipt, ensure_ascii=False, separators=(",", ":")))
    if code != 0:
        return 1
    print(f"本次選定的 {len(checks)} 項檢查通過，不代表人工驗收。")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="執行已檢視並核准的 Project Pilot 品質關卡")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--docs", action="store_true", help="只執行文件一致性檢查")
    group.add_argument("--project", action="store_true", help="只執行專案檢查及雙方契約測試")
    parser.add_argument("--baseline", help="搭配 --project，輸出含工作區識別的單行關卡結果")
    args = parser.parse_args()
    if args.baseline is not None and not args.project:
        parser.error("--baseline 須搭配 --project")
    try:
        folder = Path(__file__).resolve().parent
        if folder.parts[-2:] != ("docs", "ai"):
            raise ValueError("請先安裝至目標專案的 docs/ai/，並確認命令可信")
        sys.exit(run(folder.parent.parent, args.docs, args.project, args.baseline))
    except (OSError, ValueError) as error:
        sys.exit(f"品質關卡失敗：{error}")
