import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field as data_field
from datetime import datetime
from graphlib import CycleError, TopologicalSorter
from pathlib import Path, PurePosixPath

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8")


BEGIN = "<!-- project-pilot:begin -->"
END = "<!-- project-pilot:end -->"
FIELDS = ("狀態", "目前任務", "停在", "下一步", "阻塞", "人工驗收")
STATES = {"待開始", "進行中", "已阻塞", "需修改", "待驗收", "已完成"}
TEAM_HEADER = ("任務", "前置", "負責者", "工作區", "寫入範圍", "派工狀態", "交接點")
TEAM_EVENT = re.compile(r"^- (?:協作核准|派工保留|派工結束)：[^\r\n]*", re.M)
CLAIMED = {"已認領", "執行中", "已阻塞", "待整合"}
SPEC_SECTIONS = tuple(f"{number}. {name}" for number, name in enumerate((
    "背景、目的與成功標準", "範圍與現況", "角色、流程與功能需求", "技術選型、系統架構與專案規則",
    "畫面與介面契約", "資料設計", "非功能需求與安全", "實作路線、依賴與追溯",
    "測試與整體驗收", "開發、部署與維護", "決策、風險與變更歷程",
), 1))
PHASE_SECTIONS = tuple(f"{number}. {name}" for number, name in enumerate((
    "目的與邊界", "實作順序", "驗收清單", "協作安排", "實作、退回與交接紀錄",
), 1))
RULE = r"[A-Z][A-Z0-9]*-[0-9]+"
SNAPSHOT = re.compile(r"^<!-- project-pilot:baseline (W[0-9]+) (.+) -->\r?$", re.M)
REGISTERS = {"TD": "TECH_DEBT.md", "HC": "HEALTH.md", "IMP": "IMPROVEMENTS.md"}
RECORD_STATES = {
    "CR": {"待決定", "已核准", "實作中", "待驗收", "已完成", "延後", "已拒絕"},
    "ADR": {"提議中", "已採用", "已拒絕", "已取代"},
    "TD": {"待評估", "已排程", "處理中", "已解決", "接受風險"},
    "HC": {"正常", "注意", "阻塞", "未完成"},
    "IMP": {"待確認", "試行中", "已採用", "已拒絕", "已撤回"},
}


@dataclass
class Phase:
    code: str
    title: str
    fields: dict[str, str]
    tasks: dict[str, bool]
    checks: dict[str, bool]
    team: str = ""
    dependencies: dict[str, set[str]] = data_field(default_factory=dict)
    assignments: dict[str, tuple[str, ...]] = data_field(default_factory=dict)
    trace: list[tuple[str, set[str], set[str]]] = data_field(default_factory=list)

    @property
    def state(self) -> str:
        return self.fields["狀態"]


def read(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"必須是一般檔案：{path}")
    return path.read_bytes().decode("utf-8")


def events(text: str, codes: set[str]) -> dict[str, tuple[str, str, str]]:
    records = {}
    for entry in re.split(r"^## (?=W)", text, flags=re.M)[1:]:
        heading, _, body = entry.partition("\n")
        match = re.fullmatch(r"(W[0-9]{4,}) (P[0-9]{2}) (.+)", heading.strip())
        if not match or match[1] != f"W{len(records) + 1:04d}" or match[2] not in codes:
            raise ValueError(f"工作紀錄編號、階段或標題有誤：{heading}")
        records[match[1]] = (match[2], match[3], body)
    if not records:
        raise ValueError("WORKLOG.md 缺少 W0001")
    return records


def field(text: str, name: str, location: str) -> str:
    values = re.findall(rf"^- {name}：(.*)$", text, re.M)
    if len(values) != 1 or not values[0].strip():
        raise ValueError(f"{location} 必須有且只有一個非空欄位：{name}")
    return values[0].strip()


def items_for(code: str, text: str, kind: str) -> dict[str, bool]:
    items = re.findall(rf"^- \[([ xX])\] (P[0-9]+-{kind}[0-9]+)[ \t]+\S", text, re.M)
    ids = {item for _, item in items}
    if not items or len(ids) != len(items) or any(not i.startswith(code + "-") for i in ids):
        raise ValueError(f"{code} 的 {kind} 核取項缺漏、重複或階段不符")
    return {item: mark != " " for mark, item in items}


def parse_phase(code: str, text: str, records: dict[str, tuple[str, str, str]]) -> Phase:
    title = re.search(rf"^# {code} (.+)$", text, re.M)
    if not title:
        raise ValueError(f"{code}.md 缺少對應標題")
    fields = {name: field(text, name, code) for name in FIELDS}
    state = fields["狀態"]
    if state not in STATES:
        raise ValueError(f"{code} 狀態不明：{state}")
    if state == "已阻塞" and fields["阻塞"] == "無":
        raise ValueError(f"{code} 要說明阻塞原因")
    tasks = items_for(code, text, "T")
    checks = items_for(code, text, "AC")
    pointer = fields["目前任務"].split()[0]
    if pointer not in tasks and not (pointer == "無" and all(tasks.values())):
        raise ValueError(f"{code} 目前任務須指向本階段的任務：{pointer}")
    if state == "待開始" and (any(tasks.values()) or any(checks.values())):
        raise ValueError(f"{code} 尚未開始卻有已勾選項目")
    if state in {"待驗收", "已完成"} and (not all(tasks.values()) or fields["阻塞"] != "無"):
        raise ValueError(f"{code} 尚有任務或阻塞，不能送驗")
    if state == "已完成":
        approval = re.fullmatch(r"通過 (W[0-9]{4,})", fields["人工驗收"])
        if not all(checks.values()) or not approval or approval[1] not in records:
            raise ValueError(f"{code} 缺少驗收項目或人工簽收紀錄")
        target, _, body = records[approval[1]]
        evidence = re.search(r"^- 驗收依據：(.*)$", body, re.M)
        if (target != code or not re.search(r"^- 人工決定：通過\r?$", body, re.M)
                or not evidence or evidence[1].strip() in {"", "無"}):
            raise ValueError(f"{code} 的簽收紀錄與工作紀錄不符")
        for number, (phase, _, later) in reversed(records.items()):
            if number == approval[1]:
                break
            if phase == code and re.search(r"^- 人工決定：(通過|退回|部分通過)\r?$", later, re.M):
                raise ValueError(f"{code} 有更新的人工決定：{number}，請重新核對簽收")
    return Phase(code, title[1].strip(), fields, tasks, checks)


def check_receipt(folder: Path, body: str, event: str, contract: bool, historical: bool) -> None:
    receipt = json.loads(field(body, "關卡結果", event))
    if not isinstance(receipt, dict):
        raise ValueError(f"{event} 關卡結果必須是 JSON 物件")
    baseline = field(body, "工作區", event)
    if baseline == "無" or "〈" in baseline or receipt.get("baseline") != baseline:
        raise ValueError(f"{event} 關卡結果與工作區不符")
    when = receipt.get("time")
    if not isinstance(when, str) or datetime.fromisoformat(when).tzinfo is None:
        raise ValueError(f"{event} 關卡結果缺少含時區的執行時間")
    checks, contracts = receipt.get("checks"), receipt.get("contracts")
    if not isinstance(checks, list) or not checks:
        raise ValueError(f"{event} 缺少必要檢查")
    commands = {}
    for check in checks:
        if not isinstance(check, dict):
            raise ValueError(f"{event} 檢查格式錯誤")
        name, cwd, argv = check.get("name"), check.get("cwd"), check.get("argv")
        if (not isinstance(name, str) or not name.strip() or name in commands
                or not isinstance(cwd, str) or not cwd.strip() or not isinstance(argv, list)
                or not argv or not all(isinstance(a, str) and a.strip() for a in argv)
                or type(check.get("exitCode")) is not int or check["exitCode"] != 0):
            raise ValueError(f"{event} 必要檢查缺漏、重複或未通過：{name}")
        commands[name] = (Path(cwd), argv)
    if (not isinstance(contracts, list) or bool(contracts) != contract
            or not all(isinstance(c, str) and re.fullmatch(r"CT-[0-9]{3,}", c) for c in contracts)
            or (contract and len({(cwd, tuple(argv)) for cwd, argv in commands.values()}) < 2)):
        raise ValueError(f"{event} 契約測試與關卡結果不符")
    # 已簽收的歷史結果不可拿今天的設定重驗。
    path = folder / "quality.json"
    if historical:
        return
    if not path.exists() and receipt.get("config") == "manual":
        return
    raw = read(path).encode("utf-8")
    if receipt.get("config") != hashlib.sha256(raw).hexdigest():
        raise ValueError(f"{event} 品質設定已變更，請重跑檢查")
    config = json.loads(raw)
    if (not isinstance(config, dict) or not isinstance(config.get("checks"), list)
            or not isinstance(config.get("contracts"), list)
            or len(commands) != len(config["checks"])
            or any(not isinstance(c, dict) or not isinstance(c.get("name"), str)
                   or not isinstance(c.get("cwd"), str)
                   or commands.get(c["name"]) != (Path(c["cwd"]), c.get("argv")) for c in config["checks"])
            or commands.keys() != {c["name"] for c in config["checks"]}
            or not all(isinstance(c, dict) for c in config["contracts"])
            or contracts != [c.get("id") for c in config["contracts"]]):
        raise ValueError(f"{event} 檢查清單與核准設定不符")


def check_gates(phase: Phase, text: str, records: dict[str, tuple[str, str, str]], start: str,
                folder: Path, last_sync: int) -> None:
    if phase.state == "已完成" and int(phase.fields["人工驗收"].split("W")[1]) < int(start[1:]):
        return
    for name in ("品質關卡", "契約測試"):
        result = field(text, name, phase.code)
        phase.fields[name] = result
        if phase.state not in {"待驗收", "已完成"}:
            continue
        if name == "契約測試" and re.fullmatch(r"不適用：[^〈\s].*", result):
            continue
        passed = re.fullmatch(r"通過 (W[0-9]{4,})", result)
        if not passed or passed[1] not in records or records[passed[1]][0] != phase.code:
            raise ValueError(f"{phase.code} {name}未通過或缺少本階段的驗證紀錄")
        evidence = field(records[passed[1]][2], "驗證", passed[1])
        if evidence in {"無", "未執行"} or "〈" in evidence:
            raise ValueError(f"{phase.code} {name}缺少實際證據：{passed[1]}")
        if re.search(r"(?:建置|測試|檢查|關卡|驗證)(?:失敗|未執行|未通過)|退出碼[：: ]*-?[1-9]|^(?:失敗|未通過)", evidence):
            raise ValueError(f"{phase.code} {name}與驗證失敗紀錄矛盾：{passed[1]}")
    if "開工授權" in phase.fields and phase.state in {"待驗收", "已完成"}:
        event = phase.fields["品質關卡"].split()[1]
        signed = int(phase.fields["人工驗收"].split("W")[1]) if phase.state == "已完成" else None
        if (int(event[1:]) < int(phase.fields["開工授權"].split("W")[1])
                or (signed is not None and int(event[1:]) > signed)):
            raise ValueError(f"{phase.code} 驗證紀錄須在授權後、簽收前")
        contract = phase.fields["契約測試"].startswith("通過 ")
        if contract and phase.fields["契約測試"] != f"通過 {event}":
            raise ValueError(f"{phase.code} 契約與品質須引用同一次整合驗證")
        for number, (source, _, body) in records.items():
            if signed is not None and int(number[1:]) > signed:
                break
            if source == phase.code and int(number[1:]) > int(event[1:]) and re.search(
                    r"^- (?:人工決定：退回|關卡結果：|驗證失效：|派工結束：)", body, re.M):
                raise ValueError(f"{phase.code} {event} 後有退回、異動或新結果，請重新核對關卡")
        check_receipt(folder, records[event][2], event, contract, signed is not None and signed <= last_sync)


def team_budget(phase: Phase, records: dict[str, tuple[str, str, str]]) -> tuple[str, int, dict[str, str], set[str]]:
    approval, limit = "", 0
    slots = {}
    closed = set()
    for number, (source, _, body) in records.items():
        if source != phase.code or not TEAM_EVENT.search(body):
            continue
        if re.search(r"^- 協作核准：", body, re.M):
            if slots.keys() != closed:
                raise ValueError(f"{number} 上批派工尚未結束，請先整合或收回")
            value = field(body, "協作核准", number)
            match = re.fullmatch(r"大型專案；上限 ([1-9][0-9]*)；([^〈\s].*)", value)
            if not match or match[2] == "無":
                raise ValueError(f"{number} 請記錄大型專案、本批上限與核准依據")
            approval, limit, slots, closed = number, int(match[1]), {}, set()
        if re.search(r"^- 派工保留：", body, re.M):
            for pair in field(body, "派工保留", number).split("、"):
                task, _, agent = pair.partition("=")
                if not approval or task not in phase.tasks or not re.fullmatch(r"[A-Za-z0-9_-]+", agent):
                    raise ValueError(f"{number} 派工保留缺少本階段核准或任務與代理代號有誤")
                if task in slots or agent.casefold() in slots.values():
                    raise ValueError(f"{number} 本批任務或代理重複認領：{pair}")
                slots[task] = agent.casefold()
                if len(slots) > limit:
                    raise ValueError(f"{number} 超過本批核准上限 {limit}，不可繼續派工")
        if re.search(r"^- 派工結束：", body, re.M):
            for task in field(body, "派工結束", number).split("、"):
                if task not in slots or task in closed:
                    raise ValueError(f"{number} 派工未保留或已結束：{task}")
                closed.add(task)
    return approval, limit, slots, closed


def check_structure(name: str, text: str, expected: tuple[str, ...]) -> None:
    visible = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*\r?$", "", text, flags=re.M | re.S)
    found = tuple(heading.strip() for heading in re.findall(r"^## (.+?)\r?$", visible, re.M))
    if found != expected:
        raise ValueError(f"{name} 固定章節須依序為：{'、'.join(expected)}；目前為：{'、'.join(found) or '無'}")


def check_team(phase: Phase, text: str, records: dict[str, tuple[str, str, str]]) -> None:
    approval, limit, slots, closed = team_budget(phase, records)
    sections = re.findall(r"^## 4\. 協作安排[ \t]*\r?\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    section = sections[0] if len(sections) == 1 else ""
    if not approval and "- 協作模式：" not in section:
        return
    code = phase.code
    if len(sections) != 1 or not approval:
        raise ValueError(f"{code} 協作安排缺少本階段的協作核准紀錄")
    mode = field(section, "協作模式", code)
    lead = field(section, "主代理", code)
    if mode not in {"多代理", "單一 AI"} or field(section, "核准紀錄", code) != approval:
        raise ValueError(f"{code} 協作模式或核准紀錄不符，最新核准為 {approval}")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", lead) or lead.casefold() in slots.values():
        raise ValueError(f"{code} 主代理代號無效或與子代理重複")
    if mode == "多代理" and phase.state not in {"進行中", "需修改", "已阻塞"}:
        raise ValueError(f"{code} 未開始或送驗前應結束多代理協作，切回單一 AI")

    rows = [line.strip() for line in section.splitlines() if line.strip().startswith("|")]
    cells = [tuple(part.strip() for part in line[1:-1].split("|")) for line in rows]
    if (len(rows) < 3 or cells[0] != TEAM_HEADER or cells[1] != ("---",) * len(TEAM_HEADER)
            or any(not line.endswith("|") for line in rows)):
        raise ValueError(f"{code} 請按 PLAYBOOK.md 第 8 節填寫分工表")
    dependencies = {}
    spaces = set()
    reserved = {PurePosixPath(p) for p in (
        "docs/ai", ".git", "agents.md", "claude.md", ".github/copilot-instructions.md"
    )}
    for row in cells[2:]:
        if len(row) != len(TEAM_HEADER) or not all(row):
            raise ValueError(f"{code} 分工表有缺漏或多餘欄位")
        task, before, agent, space, scope, state, handoff = row
        if task not in phase.tasks or task in dependencies:
            raise ValueError(f"{code} 分工表任務不存在或重複：{task}")
        deps = names(before)
        dependencies[task] = deps
        phase.assignments[task] = row
        if task in phase.dependencies and deps != phase.dependencies[task]:
            raise ValueError(f"{task} 分工表前置與任務定義不符")
        if deps - phase.tasks.keys():
            raise ValueError(f"{task} 前置任務必須屬於本階段")
        if state not in CLAIMED | {"待派工", "已整合", "已收回"} or handoff == "無" or "〈" in handoff:
            raise ValueError(f"{task} 派工狀態或交接點無效")
        # 已整合是派工歷史，退回後主代理可單人重開，不復用派工名額。
        reopened = state == "已整合" and not phase.tasks[task] and (
            task in closed or task not in slots) and phase.state in {"需修改", "進行中", "已阻塞"}
        if state != "已收回" and not reopened and phase.tasks[task] != (state == "已整合"):
            raise ValueError(f"{task} 派工狀態與階段核取項不符，整合驗證後才能勾選")
        if mode == "單一 AI" and state not in {"已整合", "已收回"}:
            raise ValueError(f"{task} 尚未整合或收回，不可切回單一 AI")
        if (state in CLAIMED or phase.tasks[task]) and not all(phase.tasks[d] for d in deps):
            raise ValueError(f"{task} 前置任務尚未完成")
        if state == "待派工" and (task in slots or agent != "無" or space != "無"):
            raise ValueError(f"{task} 待派工不得占用名額、代理或工作區")
        if state not in CLAIMED:
            if task in slots and task not in closed:
                raise ValueError(f"{task} 缺少派工結束紀錄")
            continue
        if task in closed:
            raise ValueError(f"{task} 已結束，不可重用舊名額")
        if slots.get(task) != agent.casefold():
            raise ValueError(f"{task} 未依 {approval} 保留該代理的派工名額")
        if space == "無" or space.casefold() in spaces:
            raise ValueError(f"{task} 缺少獨立工作區或工作區重複")
        spaces.add(space.casefold())
        for name in names(scope):
            path = PurePosixPath(name.casefold())
            if (not path.parts or path.is_absolute() or ".." in path.parts
                    or re.search(r"[\\:*?\[\]]", name) or path.as_posix() != name.casefold()):
                raise ValueError(f"{task} 寫入範圍須為明確的專案相對路徑：{name}")
            if any(path.is_relative_to(p) or p.is_relative_to(path) for p in reserved):
                raise ValueError(f"{task} 寫入範圍與其他任務或共用文件重疊：{name}")
            reserved.add(path)
    if slots.keys() - dependencies.keys():
        raise ValueError(f"{code} 分工表遺漏本批已保留任務")
    try:
        TopologicalSorter(dependencies).prepare()
    except CycleError as error:
        raise ValueError(f"{code} 分工表前置任務循環相依") from error
    phase.team = "\n".join([
        f"## {code} 協作模式：{mode}｜主代理：{lead}｜{approval} 已保留 {len(slots)}/{limit} 次",
        "", *rows,
    ])


def management_files(folder: Path) -> dict[Path, str]:
    files = {}
    for directory, kind in (("changes", "CR"), ("decisions", "ADR")):
        location = folder / directory
        if location.is_symlink() or (location.exists() and not location.is_dir()):
            raise ValueError(f"管理紀錄需要一般目錄：{location}")
        for path in sorted(location.glob(f"{kind}-*.md")):
            files[path] = read(path)
    for name in REGISTERS.values():
        path = folder / name
        if path.exists() or path.is_symlink():
            files[path] = read(path)
    return files


def management_index(folder: Path, files: dict[Path, str], records: dict[str, tuple[str, str, str]],
                     spec: str, baseline: dict[str, str], last: int) -> tuple[str, dict[str, str]]:
    rows = []
    fingerprints = {}
    references = notes(spec)
    for path, text in files.items():
        relative = path.relative_to(folder).as_posix()
        if path.parent == folder:
            entries = re.split(r"^## (?=[A-Z]+-)", text, flags=re.M)[1:]
        else:
            entries = [text.removeprefix("# ")]
        if not entries:
            raise ValueError(f"{relative} 缺少管理項目，請依手冊填寫")
        for entry in entries:
            heading, _, body = entry.partition("\n")
            match = re.fullmatch(r"([A-Z]+)-([0-9]{3,}) (.+)", heading.strip())
            if not match or match[1] not in RECORD_STATES:
                raise ValueError(f"{relative} 的管理項目標題格式錯誤：{heading}")
            kind, number, title = match.groups()
            code = f"{kind}-{number}"
            expected = REGISTERS.get(kind, f"{'changes' if kind == 'CR' else 'decisions'}/{code}.md")
            if code in fingerprints or relative != expected:
                raise ValueError(f"{code} 重複或不在對應檔案 {expected}")
            state = field(body, "狀態", code)
            event = field(body, "最後紀錄", code)
            affected = names(field(body, "影響階段", code))
            evidence = field(body, "依據", code)
            if state not in RECORD_STATES[kind] or evidence == "無" or "〈" in evidence:
                raise ValueError(f"{code} 狀態或依據不完整")
            if (event not in records or not re.search(rf"{code}(?![0-9])", records[event][2])
                    or not re.search(rf"{code}(?![0-9])", references.get(event, ""))):
                raise ValueError(f"{code} 必須在 WORKLOG.md 與 SPEC.md 的 {event} 說明中同時出現")
            if not affected or not affected <= names(field(records[event][2], "影響階段", event)):
                raise ValueError(f"{code} 影響階段未完整列在 {event}")
            fingerprints[code] = digest(entry.strip())
            if baseline.get(code) != fingerprints[code] and int(event[1:]) <= last:
                raise ValueError(f"{code} 有異動，請追加工作紀錄並更新最後紀錄")
            rows.append(f"- [{code}]({relative}) {title}｜{state}｜{event}")
    removed = baseline.keys() - fingerprints.keys()
    if removed:
        raise ValueError(f"管理紀錄不可直接刪除，請保留歷史：{sorted(removed)}")
    return "\n".join(rows), fingerprints


def checklist(phases: list[Phase]) -> str:
    lines = ["| 階段 | 狀態 | 任務 | 驗收 | 人工驗收 | 品質關卡 | 契約測試 |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    for p in phases:
        name = p.title.replace("|", r"\|")
        results = " | ".join(p.fields.get(key, "未納入檢核").replace("|", r"\|")
                             for key in ("人工驗收", "品質關卡", "契約測試"))
        lines.append(f"| [{p.code} {name}](phases/{p.code}.md) | {p.state} | "
                     f"{sum(p.tasks.values())}/{len(p.tasks)} | "
                     f"{sum(p.checks.values())}/{len(p.checks)} | {results} |")
    return "\n".join(lines)


def overview(phases: list[Phase], event: str, source: str, summary: str,
             body: str, registry: str) -> tuple[str, str, str]:
    current = next((p for p in phases if p.state != "已完成"), None)
    if current and any(p.state != "待開始" for p in phases[phases.index(current) + 1:]):
        raise ValueError(f"{current.code} 尚未完成，不可跳到後續階段")
    pending = field(body, "規則待辦", event)
    pointer = f"{current.code}（{current.state}）" if current else "全部已完成"
    if not current and pending != "無":
        pointer = "階段已驗收，規則待辦未結"
    elif not current and registry:
        pointer = "既有階段已驗收"
    stamp = f"> 專案同步：{event}（{source}）｜當前：{pointer}"
    lines = [stamp, "", f"最近異動：{summary}", "", f"規則待辦：{pending}", ""]
    table = checklist(phases)
    spec = [stamp, "", "## 實作與驗收現況", "", table, "",
            f"最新紀錄：[{event}](WORKLOG.md) {summary}", ""]
    for key in ("影響階段", "異動規則", "規則待辦", "變更與原因", "驗證"):
        spec.append(f"- {key}：{field(body, key, event)}")
    if current:
        lines.append(f"## [{current.code} {current.title}](phases/{current.code}.md)")
        lines.append("")
        lines.extend(f"- {key}：{value}" for key, value in current.fields.items())
        for key in ("停在", "下一步", "阻塞"):
            spec.append(f"- {key}：{current.fields[key]}")
    elif pending == "無" and registry:
        lines.append("既有階段已驗收，請另核對下方尚未結案的變更與決策。")
    elif pending == "無":
        lines.append("全案已驗收，沒有下一階段。")
    lines.extend(["", table])
    if current and current.team:
        for page in (lines, spec):
            page.extend(["", current.team])
    if registry:
        for page in (lines, spec):
            page.extend(["", "## 變更、決策與改善紀錄", "", registry])
    return stamp, "\n".join(lines), "\n".join(spec)


def render(path: Path, text: str, content: str) -> str:
    if text.count(BEGIN) != 1 or text.count(END) != 1 or text.index(BEGIN) > text.index(END):
        raise ValueError(f"{path} 缺少唯一且順序正確的同步標記")
    if BEGIN in content or END in content:
        raise ValueError(f"{path} 同步內容不可包含同步標記")
    newline = "\r\n" if "\r\n" in text else "\n"
    return (text[:text.index(BEGIN) + len(BEGIN)] + newline
            + content.replace("\n", newline) + newline + text[text.index(END):])


def names(value: str) -> set[str]:
    return set() if value == "無" else {s.strip() for s in value.split("、")}


def notes(text: str) -> dict[str, str]:
    return {number: note.strip() for number, note in re.findall(r"^- (W[0-9]+)：(.*)$", text, re.M)
            if note.strip() not in {"", "無", "已同步", "已更新"} and "〈" not in note}


def section_text(text: str, number: int) -> str:
    match = re.search(rf"^## {number}\. [^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not match:
        raise ValueError(f"缺少第 {number} 節")
    return match[1]


def item_lines(text: str, number: int) -> dict[str, str]:
    return dict(re.findall(r"^- \[[ xX]\] (P[0-9]+-(?:T|AC)[0-9]+)[ \t]+(.+?)\r?$",
                           section_text(text, number), re.M))


def check_tasks(phase: Phase, text: str) -> None:
    tasks = item_lines(text, 2)
    if tasks.keys() != phase.tasks.keys() or item_lines(text, 3).keys() != phase.checks.keys():
        raise ValueError(f"{phase.code} 任務及驗收核取項應分別放在第 2、3 節")
    for task, description in tasks.items():
        match = re.fullmatch(r"(XS|S|M|L|XL)｜前置：([^｜]+)｜(\S.*)", description)
        if not match:
            raise ValueError(f"{task} 請填「S｜前置：無｜具體操作及完成條件」")
        deps = names(match[2])
        if deps - phase.dependencies.keys():
            raise ValueError(f"{task} 前置只能引用本階段排在前面的任務")
        if phase.tasks[task] and not all(phase.tasks[d] for d in deps):
            raise ValueError(f"{task} 前置任務尚未完成，請重開受影響任務")
        phase.dependencies[task] = deps
    pointer = phase.fields["目前任務"].split()[0]
    if pointer in tasks and not all(phase.tasks.values()):
        if phase.tasks[pointer] or not all(phase.tasks[d] for d in phase.dependencies[pointer]):
            raise ValueError(f"{pointer} 目前任務已完成或前置未完成")


def check_trace(spec: str, phases: list[Phase], documents: dict[str, str], strict: bool) -> None:
    section = re.search(r"^## 8\. [^\n]*\n(.*?)(?=^## |\Z)", spec, re.M | re.S)
    if not section:
        raise ValueError("SPEC.md 缺少第 8 節實作追溯表")
    expected = {item for p in phases for item in (*p.tasks, *p.checks)}
    listed = set(re.findall(r"P[0-9]+-(?:T|AC)[0-9]+", section[1]))
    if expected != listed:
        missing = "、".join(sorted(expected - listed)) or "無"
        extra = "、".join(sorted(listed - expected)) or "無"
        raise ValueError(f"SPEC.md 第 8 節與階段不符：缺少 {missing}；多出 {extra}")
    if not strict:
        return
    definitions = set()
    for number, prefix in ((3, "R"), (7, "N")):
        for key in re.findall(r"^### ([RN][0-9]+)[ \t]+\S", section_text(spec, number), re.M):
            if not key.startswith(prefix) or key in definitions:
                raise ValueError(f"{key} 重複或位於錯誤的需求章節")
            definitions.add(key)
    if not definitions:
        raise ValueError("SPEC.md 第 3、7 節須以 ### R01 或 ### N01 定義本次需求")
    by_code = {p.code: p for p in phases}
    cases = {code: item_lines(text, 3) for code, text in documents.items()}
    covered = set()
    mapped = set()
    for line in section[1].splitlines():
        if not re.match(r"^\s*\|\s*[RN][0-9]", line):
            continue
        cells = [part.strip() for part in line.strip().strip("|").split("|")]
        req = cells[0]
        if len(cells) != 6 or req not in definitions or not all(cells):
            raise ValueError(f"追溯表須為六欄，每列一個已定義需求：{req}")
        code = re.search(r"P[0-9]+", cells[1])
        if not code or code[0] not in by_code:
            raise ValueError(f"{req} 追溯階段不存在")
        phase = by_code[code[0]]
        tasks = set(re.findall(r"P[0-9]+-T[0-9]+", cells[2]))
        checks = set(re.findall(r"P[0-9]+-AC[0-9]+", cells[4]))
        if not tasks or not checks or tasks - phase.tasks.keys() or checks - phase.checks.keys():
            raise ValueError(f"{req} 須對應 {phase.code} 的任務與驗收")
        if "開工授權" in phase.fields:
            kinds = set()
            for key in checks:
                case = re.fullmatch(r"(正例|反例)｜\S.*", cases[phase.code].get(key, ""))
                if not case:
                    raise ValueError(f"{key} 須以正例或反例開頭並填寫驗收情境")
                kinds.add(case[1])
            if kinds != {"正例", "反例"}:
                raise ValueError(f"{req} 在 {phase.code} 須同時對應正例與反例")
        phase.trace.append((req, tasks, checks))
        covered.add(req)
        mapped.update(tasks | checks)
    missing = (definitions - covered) | (expected - mapped)
    if missing:
        raise ValueError("缺少需求、任務或驗收對應：" + "、".join(sorted(missing)))


def check_plan(spec: str, phases: list[Phase], documents: dict[str, str],
               records: dict[str, tuple[str, str, str]], start: str) -> str:
    mode = field(spec, "規劃模式", "SPEC.md")
    version = field(spec, "規格版本", "SPEC.md")
    approval = field(spec, "規格核准", "SPEC.md")
    if mode not in {"Lite", "Standard", "Full"} or not re.fullmatch(r"[^〈\s]+", version):
        raise ValueError("請填規劃模式 Lite／Standard／Full 與無空白的規格版本")
    if approval != "草稿":
        match = re.fullmatch(r"已確認 (W[0-9]+)", approval)
        if (not match or match[1] not in records or int(match[1][1:]) < int(start[1:])
                or not re.fullmatch(rf"{re.escape(version)} (?!無$)[^〈\s].*",
                                    field(records[match[1]][2], "規格確認", match[1]))):
            raise ValueError("規格核准須指向相同版本的規格確認紀錄")
        if "〈" in spec:
            raise ValueError("已確認的規格仍有未替換欄位")
    current = next((p for p in phases if p.state != "已完成"), None)
    for phase in phases:
        if phase.state == "已完成" and int(phase.fields["人工驗收"].split("W")[1]) < int(start[1:]):
            continue
        text = documents[phase.code]
        permission = field(text, "開工授權", phase.code)
        phase.fields["開工授權"] = permission
        if approval != "草稿" and "〈" in text:
            raise ValueError(f"{phase.code} 仍有未替換欄位")
        if permission == "未授權":
            if phase.state not in {"待開始", "已阻塞"}:
                raise ValueError(f"{phase.code} 缺少開工授權")
            continue
        grant = re.fullmatch(r"允許 (W[0-9]+)", permission)
        if (not grant or grant[1] not in records or records[grant[1]][0] != phase.code
                or int(grant[1][1:]) < int(start[1:])):
            raise ValueError(f"{phase.code} 開工授權須指向本階段的 W 紀錄")
        decision = field(records[grant[1]][2], "開工確認", grant[1])
        if not re.fullmatch(rf"{phase.code} (?!無$)[^〈\s].*", decision):
            raise ValueError(f"{phase.code} 請記錄使用者的開工確認範圍")
        if phase.state != "已完成":
            if approval == "草稿" or int(grant[1][1:]) <= int(approval.split("W")[1]):
                raise ValueError(f"{phase.code} 草稿或規格重新核准後須另確認開工")
            if phase.state == "待開始" and phase is not current:
                raise ValueError(f"{phase.code} 不可提前授權後續階段")
            if phase.state == "進行中" and phase.fields["阻塞"] != "無":
                raise ValueError(f"{phase.code} 有阻塞，請先解除或標為已阻塞")
    return f"規劃模式：{mode}｜規格版本：{version}｜規格核准：{approval}"


def digest(text: str) -> str:
    return hashlib.sha256(text.replace("\r\n", "\n").encode()).hexdigest()[:16]


def rule_ids(rules: str) -> dict[str, str]:
    definitions = re.findall(rf"^- ({RULE})：([^\r\n]*)", rules, re.M)
    fingerprints = {key: digest(line.strip()) for key, line in definitions if line.strip()}
    if not fingerprints or len(definitions) != len(fingerprints):
        raise ValueError("RULES.md 缺少規則定義或 ID 重複，請使用「- CORE-01：規則內容」格式")
    return fingerprints


def with_groups(ids: set[str]) -> set[str]:
    return ids | {item.split("-")[0] for item in ids}


def check_documents(log: str, records: dict[str, tuple[str, str, str]], spec: str, rules: str,
                    prior_rules: str, phases: dict[str, str], folder: Path,
                    files: dict[Path, str], planning: str) -> tuple[str, str]:
    start = field(log, "文件檢核起點", "WORKLOG.md")
    if start not in records:
        raise ValueError("文件檢核起點必須是既有工作紀錄")
    snapshot = rule_ids(rules)
    known = with_groups(set(snapshot))
    scopes = {code: names(field(text, "適用規則", code)) for code, text in phases.items()}
    for code, scope in scopes.items():
        if scope - known:
            raise ValueError(f"{code} 引用了 RULES.md 未定義的規則：{sorted(scope - known)}")
        snapshot[code] = digest(phases[code])
    snapshot["SPEC"] = digest(spec)
    snapshot["RULES"] = digest(rules)

    latest = next(reversed(records))
    last = 0
    baseline = {}
    previous = SNAPSHOT.search(prior_rules)
    if previous:
        baseline = json.loads(previous[2])
        if previous[1] not in records or not isinstance(baseline, dict):
            raise ValueError("RULES.md 上次同步基準與工作紀錄不符")
        last = int(previous[1][1:])
    elif "project-pilot:baseline" in prior_rules:
        raise ValueError("RULES.md 同步基準格式錯誤，請先核對原有版本")

    if baseline.pop("planning", planning) != planning:
        raise ValueError("不可移除或移動已同步的開工檢核起點")
    old_registry = baseline.pop("management", {})
    if not isinstance(old_registry, dict):
        raise ValueError("管理紀錄基準格式錯誤")
    registry, fingerprints = management_index(folder, files, records, spec, old_registry, last)
    spec_notes, rule_notes = notes(spec), notes(rules)
    by_phase = {code: notes(text) for code, text in phases.items()}
    documented = set()
    dispatch = []
    confirmations = []
    for number, (source, _, body) in records.items():
        sequence = int(number[1:])
        dispatch.extend(f"{number} {source} {line}" for line in TEAM_EVENT.findall(body))
        if planning and sequence >= int(planning[1:]):
            for key in ("工作區", "驗證", "交接"):
                if "〈" in field(body, key, number):
                    raise ValueError(f"{number} {key} 仍有未替換欄位")
            for line in re.findall(r"^- (?:規格確認|開工確認|關卡結果|驗證失效)：[^\r\n]*", body, re.M):
                confirmations.append(f"{number} {source} {line}")
        if sequence == last:
            prior_dispatch = digest("\n".join(dispatch)) if dispatch else None
            if baseline.pop("team", None) != prior_dispatch:
                raise ValueError("不得改寫已同步的協作核准或派工紀錄，請追加新紀錄")
            if baseline.pop("confirmations", None) != (digest("\n".join(confirmations)) if confirmations else None):
                raise ValueError("不得改寫已同步的規格確認、開工確認或關卡結果，請追加新紀錄")
        if sequence < int(start[1:]):
            continue
        affected = names(field(body, "影響階段", number))
        edits = names(field(body, "異動規則", number))
        if source not in affected or affected - phases.keys():
            raise ValueError(f"{number} 影響階段須含 {source} 且不可有不存在的階段")
        if number not in spec_notes:
            raise ValueError(f"SPEC.md 正文缺少 {number} 的具體規格或實作異動說明")
        if any(not re.fullmatch(RULE, item) for item in edits):
            raise ValueError(f"{number} 異動規則須逐條列完整 ID，或填「無」")
        if edits and (number not in rule_notes or not edits <= set(re.findall(RULE, rule_notes[number]))):
            raise ValueError(f"RULES.md 缺少 {number} 的規則 ID 與異動說明")
        # 舊紀錄依當時的影響清單核對，不把後來新增的階段追溯套用到舊決策。
        if edits and (number == latest or (last and sequence > last)):
            groups = with_groups(edits)
            omitted = {code for code, scope in scopes.items() if scope & groups} - affected
            if omitted:
                raise ValueError(f"{number} 未列入適用異動規則的階段：{sorted(omitted)}")
        for code in affected:
            if number not in by_phase[code]:
                raise ValueError(f"{code}.md 缺少 {number} 的影響或重驗說明")
        if sequence > last:
            documented.update(affected | edits | {"SPEC"})
            if edits:
                documented.add("RULES")
    if previous:
        unknown = {item for item in documented if re.fullmatch(RULE, item)} - snapshot.keys() - baseline.keys()
        if unknown:
            raise ValueError(f"規則異動缺少對應的新舊定義：{sorted(unknown)}")
        delta = {key for key in baseline.keys() | snapshot.keys() if baseline.get(key) != snapshot.get(key)}
        if delta - documented:
            raise ValueError(f"有未登記的新異動：{sorted(delta - documented)}，請追加工作紀錄")
    payload = {**snapshot, "management": fingerprints} if fingerprints else snapshot
    if planning:
        payload["planning"] = planning
    if confirmations:
        payload["confirmations"] = digest("\n".join(confirmations))
    if dispatch:
        payload["team"] = digest("\n".join(dispatch))
    return f"<!-- project-pilot:baseline {latest} {json.dumps(payload, sort_keys=True)} -->", registry


def readiness(current: Phase | None, plan: str, pending: str) -> list[str]:
    reasons = []
    if not plan:
        reasons.append("舊版文件尚未導入開工檢核")
    elif plan.endswith("規格核准：草稿"):
        reasons.append("尚未核准規格")
    if pending != "無":
        reasons.append(f"規則待辦：{pending}")
    if not current:
        reasons.append("沒有未完成階段")
    else:
        if current.state in {"待驗收", "已阻塞"}:
            reasons.append(current.state)
        if current.fields["阻塞"] != "無":
            reasons.append(current.fields["阻塞"])
    return reasons


def task_context(phase: Phase, text: str, task: str) -> list[str]:
    tasks, cases = item_lines(text, 2), item_lines(text, 3)
    lines = [f"任務：{task} {tasks[task]}", f"適用規則：{field(text, '適用規則', phase.code)}"]
    for req, related, checks in phase.trace:
        if task in related:
            lines.append(f"需求：SPEC.md §3／§7 {req}")
            lines.extend(f"{key} {cases[key]}" for key in sorted(checks))
    return lines


def brief_report(phase: Phase, text: str, task: str, latest: str, plan: str) -> str:
    row = phase.assignments.get(task)
    if not row or row[5] != "已認領" or phase.state not in {"進行中", "需修改"}:
        raise ValueError("只可為當前階段已保留、已認領且未啟動的任務產生派工單")
    _, before, agent, space, scope, _, handoff = row
    return "\n".join([
        f"派工單 {latest}｜{plan}｜代號：{agent}｜此單不是啟動授權",
        *task_context(phase, text, task),
        f"前置：{before}｜工作區：{space}｜唯一可寫範圍：{scope}（無＝唯讀）",
        f"交接點：{handoff}",
        f"核對 WORKLOG.md {field(text, '核准紀錄', phase.code)} 起的基準、隔離位置與名額。",
        f"只讀根目錄 AGENTS.md、上述需求與規則、phases/{phase.code}.md §1、§3 及相依契約。",
        "按 §3 的已核准命令、門檻與契約版本驗證。基準不符、範圍衝突、授權不明或到限立即停。",
        "不改共用文件、契約、鎖檔或遷移排序；不派工、提交、推送或部署。",
        "回報：任務 ID｜狀態｜差異與未提交檔｜命令與結果｜未跑原因｜風險與阻塞｜下一步。",
    ])


def sync(folder: Path, write: bool, health: bool = False, *, ready: bool = False,
         handoff: bool = False, summary_only: bool = False, brief: str | None = None) -> int:
    root = folder.parent.parent
    phase_dir = folder / "phases"
    if folder.relative_to(root) != Path("docs/ai"):
        raise ValueError("請先將同步工具放到目標專案的 docs/ai/ 內")
    for directory in (folder.parent, folder, phase_dir, root / ".github"):
        if directory.is_symlink():
            raise ValueError(f"不處理連結目錄：{directory}")
    paths = sorted(phase_dir.glob("P*.md"))
    if not paths or any(path.stem != f"P{i:02d}" for i, path in enumerate(paths, 1)):
        raise ValueError("階段檔必須從 P01.md 開始連續編號")
    log_path = folder / "WORKLOG.md"
    log = read(log_path)
    records = events(log, {p.stem for p in paths})
    documents = {path: read(path) for path in paths}
    phases = [parse_phase(p.stem, documents[p], records) for p in paths]
    latest = next(reversed(records))
    source, summary, body = records[latest]
    status = folder / "STATUS.md"
    spec, rules = folder / "SPEC.md", folder / "RULES.md"
    for path in (status, spec, rules, root / "AGENTS.md",
                 root / "CLAUDE.md", root / ".github/copilot-instructions.md"):
        documents[path] = read(path)
    authored = {path: render(path, text, "") for path, text in documents.items()}
    if "- 文件檢核起點：" not in log:
        raise ValueError("WORKLOG.md 缺少文件檢核起點，請依版本更新說明補上")
    check_structure("SPEC.md", authored[spec], SPEC_SECTIONS)
    planning = field(log, "開工檢核起點", "WORKLOG.md") if "- 開工檢核起點：" in log else ""
    if planning and (planning not in records or "- 管理檢核起點：" not in log):
        raise ValueError("開工檢核起點必須是既有工作紀錄並啟用管理檢核")
    if not planning and ("- 規格核准：" in authored[spec] or any("- 開工授權：" in authored[p] for p in paths)):
        raise ValueError("WORKLOG.md 缺少開工檢核起點")
    phase_texts = {p.stem: authored[p] for p in paths}
    for path in paths:
        check_structure(f"{path.stem}.md", authored[path], PHASE_SECTIONS)
    plan = check_plan(authored[spec], phases, phase_texts, records, planning) if planning else ""
    prior_rules = documents[rules].partition(BEGIN)[2].partition(END)[0]
    baseline = SNAPSHOT.search(prior_rules)
    last_sync = int(baseline[1][1:]) if baseline else 0
    for path, phase in zip(paths, phases):
        if planning and "開工授權" in phase.fields:
            check_tasks(phase, authored[path])
        check_team(phase, authored[path], records)
    files = {}
    if "- 管理檢核起點：" in log or (folder / "PLAYBOOK.md").exists():
        start = field(log, "管理檢核起點", "WORKLOG.md")
        if start not in records:
            raise ValueError("管理檢核起點必須是既有工作紀錄")
        read(folder / "PLAYBOOK.md")
        files = management_files(folder)
        for path, phase in zip(paths, phases):
            check_gates(phase, authored[path], records, start, folder, last_sync)
    check_trace(authored[spec], phases, phase_texts, bool(planning))
    snapshot, registry = check_documents(log, records, authored[spec], authored[rules], prior_rules,
                                         phase_texts, folder, files, planning)
    stamp, index, report = overview(phases, latest, source, summary, body, registry)
    if plan:
        index = index.replace(stamp, f"{stamp}\n\n{plan}", 1)
    generated = {status: index, spec: report, rules: f"{stamp}\n{snapshot}"}
    updates = {}
    for path, text in documents.items():
        new = render(path, text, generated.get(path, stamp))
        if new != text:
            updates[path] = new
    if updates and not write:
        print("尚未同步：" + "、".join(str(p.relative_to(root)) for p in updates), file=sys.stderr)
        return 1
    if read(log_path) != log or any(read(path) != text for path, text in files.items()):
        raise ValueError("工作或管理紀錄已被其他工作者修改，請重新核對")
    for path, content in updates.items():
        if read(path) != documents[path]:
            raise ValueError(f"{path} 已被其他工作者修改，請重新核對")
        path.write_bytes(content.encode("utf-8"))
    current = next((p for p in phases if p.state != "已完成"), None)
    pending = field(body, "規則待辦", latest)
    stops = readiness(current, plan, pending)
    if brief is not None:
        if stops or not current:
            raise ValueError("暫停派工：" + "；".join(stops))
        print(brief_report(current, phase_texts[current.code], brief, latest, plan))
    elif ready or handoff or summary_only:
        print(stamp)
        print(plan or "舊版文件：開工條件須人工核對")
        completed = [p for p in phases if p.state == "已完成"]
        print(f"最近異動：{summary}｜已驗收階段：{len(completed)}/{len(phases)}")
        if completed:
            print(f"最近交付：{completed[-1].code} {completed[-1].title}｜{completed[-1].fields['人工驗收']}")
        if current:
            print(f"任務：{sum(current.tasks.values())}/{len(current.tasks)}｜驗收：{sum(current.checks.values())}/{len(current.checks)}")
            for key, value in current.fields.items():
                print(f"{key}：{value}")
            if handoff:
                task = current.fields["目前任務"].split()[0]
                done = [key for key, checked in current.tasks.items() if checked]
                if done:
                    print("本階段已完成：" + "、".join(done))
                if task in current.tasks and plan:
                    print("\n".join(task_context(current, phase_texts[current.code], task)))
                if current.team:
                    print(current.team)
                print(f"必讀：根目錄 AGENTS.md、docs/ai/ 下的 STATUS.md、phases/{current.code}.md、相關 RULES.md、SPEC.md 與 WORKLOG.md。")
        if handoff:
            for key in ("工作區", "驗證", "交接"):
                match = re.search(rf"^- {key}：(.+)$", body, re.M)
                print(f"{latest} {key}：{match[1].strip() if match else '未記錄，須另核實'}")
            print("先比對實際差異、契約及未整合工作；不重派、不越權、不代簽。")
        if registry:
            print(f"管理紀錄：{len(registry.splitlines())} 筆，待決與影響範圍見 STATUS.md 及各案。")
        if stops:
            print("暫停開工：" + "；".join(stops))
            if ready:
                return 1
        elif ready:
            print("規劃結構檢查通過；仍須核對實際內容及開工授權，不代表已授權。")
    elif health:
        print(index)
        print("\n文件健檢：核對進度、追溯、簽收與管理紀錄；未執行應用程式測試。")
        for phase in phases:
            if phase.state != "已完成":
                print(f"{phase.code} 尚未完成：{sum(not done for done in phase.tasks.values())} 項任務，"
                      f"{sum(not done for done in phase.checks.values())} 項驗收")
    else:
        print(stamp)
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="核對階段驗收並同步專案進度")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true", help="寫入文件的同步標記區")
    group.add_argument("--check", action="store_true", help="僅檢查，不寫入（預設）")
    group.add_argument("--health", action="store_true", help="只讀核對並列出進度、管理項目與未完成工作")
    group.add_argument("--ready", action="store_true", help="只讀檢查當前階段規劃，不授權開工")
    group.add_argument("--handoff", action="store_true", help="輸出當前交接包")
    group.add_argument("--summary", action="store_true", help="輸出專案摘要")
    group.add_argument("--brief", metavar="P01-T01", help="輸出已認領任務的派工單，不啟動代理")
    args = parser.parse_args()
    try:
        sys.exit(sync(Path(__file__).absolute().parent, args.write, args.health, ready=args.ready,
                      handoff=args.handoff, summary_only=args.summary, brief=args.brief))
    except (OSError, ValueError) as error:
        sys.exit(f"進度同步失敗：{error}")
