# 工作與驗收紀錄

按發生順序追加，每次沿用以下欄位。標題固定為 `## W四位流水號 P兩位階段編號 一行摘要`，逐筆遞增。人工決定欄只填「無」、「部分通過」、「退回」或「通過」，最後一項限使用者確認整個階段。

- 文件檢核起點：W0001
- 管理檢核起點：W0001
- 開工檢核起點：W0001

## W0001 P01 完成規劃與規則選定

- 時間與工作者：2026-12-22T00:30+08:00，Copilot（project-pilot plan 工作階段）
- 任務與狀態：規劃基線；P01～P09 全部為待開始、未授權；需求 R01～R10、N01～N08；決策 D01～D15
- 規格確認：V1 使用者明確核准確認摘要（範圍分兩層、規則與例外、LOCAL-01～LOCAL-03、P01～P09、將建立的檔案），2026-12-21
- 影響階段：P01、P02、P03、P04、P05、P06、P07、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：新增 ADR-001（本機單一 Flask＋spawn 子程序＋NDJSON，已採用）、ADR-002（範圍分展示必備與延伸兩層，已採用）、CT-001（前端 NDJSON 與 Flask API 契約，待實作驗證）
- 變更與原因：依使用者提供的「整合後 計畫書.md」（專案根目錄，v1.1 整合草案，原檔未修改）逐題訪談後建立 `AGENTS.md`、`CLAUDE.md`、`.github/copilot-instructions.md`、`README.md`、`.gitignore`、`docs/ai/` 下 RULES、SPEC、STATUS、WORKLOG、PLAYBOOK、phases/P01～P09、decisions/ADR-001～ADR-002、contracts/CT-001.json，並經同意複製 `docs/ai/sync.py`、`docs/ai/quality.py`；`quality.json` 因尚無可執行命令，排入 P01-T05 建立。初選規則 CORE、GIT、TEST、PY、FLASK、API、JS、WEB 及 LOCAL-01～LOCAL-03，例外 PY-04、FLASK-04、WEB-03 精簡版。
- 工作區：經同意執行 `git init`，尚無 commit；所有檔案未提交。現況依據：專案根目錄只有計畫書，無程式碼。
- 驗證：執行 `python3 docs/ai/sync.py --write`、`--check`、`--ready` 做結構檢查；未執行任何專案程式（尚不存在）。
- 人工決定：無
- 驗收依據：無
- 交接：規劃完成。第一個可做的動作：取得 P01 開工授權後，依 P01-T01 建立目錄骨架與 `pyproject.toml` 並執行 `ruff check .`。待決：組員名單、展示機規格、評估用原始影片來源（最晚 12/26，阻塞 P08）。
