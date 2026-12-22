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

## W0002 P01 開始實作 P01

- 時間與工作者：2026-12-22T08:59:54+08:00，Copilot（project-pilot implementation 工作階段）
- 開工確認：P01 核准工作範圍及 2026-12-22 開工
- 任務與狀態：P01 已取得開工授權；目前進行 P01-T01 建立目錄骨架與 `pyproject.toml`
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P01
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：使用者明確授權開始 P01，P01 狀態由待開始改為進行中；寫入開工授權並保存目前任務
- 工作區：分支 `main`；HEAD 尚無提交；工作區規劃文件為既有未提交變更，尚未實作程式骨架
- 驗證：執行 `python3 docs/ai/sync.py --ready` 通過結構檢查；尚未執行專案品質關卡
- 人工決定：無
- 驗收依據：尚未開始 P01 驗收
- 交接：下一步建立 P01 目錄骨架與 `pyproject.toml`，再依序建立固定依賴、環境檢查與測試、品質設定、授權及忽略規則文件。

## W0003 P01 完成骨架與品質關卡、固定環境驗收受阻

- 時間與工作者：2026-12-22T09:06:25+08:00，Copilot（project-pilot implementation 工作階段）
- 任務與狀態：P01-T01、P01-T03、P01-T04 已落實；P01-T02、P01-T05、P01-T06 待乾淨 Python 3.11 venv 驗證或解除相依後完成；P01 已阻塞
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P01
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：建立目錄骨架、固定依賴檔、環境檔案、Biome 設定、Node／pytest 案例、README／LICENSE／THIRD_PARTY_NOTICES 骨架及 quality.json
- 工作區：main;workspace=P01-W0002;head=none;working_tree=modified
- 關卡結果：{"baseline":"main;workspace=P01-W0002;head=none;working_tree=modified","config":"5a790e1ad7e7915e0089a6e7568f408468142ba78bf477138ebd961a3e07a9e5","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python3","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T01:06:25.066637+00:00"}
- 驗證：P01 品質關卡五項全 0；`git check-ignore -v` 確認 `datasets/x.mp4`、`tests/fixtures/a.mp4`、`.DS_Store` 被忽略；本機只有 Python 3.15，未找到 Python 3.11、FFmpeg／ffprobe，固定主依賴未完成乾淨環境匯入
- 人工決定：無
- 驗收依據：尚未人工確認 P01；P01-AC01、P01-AC02、P01-AC03、P01-AC04 未全通過
- 交接：解除方式為提供或安裝 Python 3.11、FFmpeg／ffprobe、建立 `.venv`、安裝固定主依賴與 CPU／CUDA 相容 PyTorch／TorchVision，再重跑匯入、環境檢查、格式錯誤反例與忽略規則驗收。

## W0004 P01 修復環境並完成自動驗收

- 時間與工作者：2026-12-22T09:29:43+08:00，Copilot（project-pilot implementation 工作階段）
- 任務與狀態：P01-T01～P01-T06 全部已落實；P01-AC01～P01-AC04 已有自動或實測證據；P01 轉待驗收
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P01
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：安裝 Python 3.11.9、FFmpeg 9.1；建立 `.venv`；安裝固定一般與開發套件及 CPU PyTorch 2.7.1／TorchVision 0.22.1；修正 `scripts/check_env.py` 與 `docs/ai/quality.py` 的 Windows UTF-8 輸出；更新 README 固定 CPU／CUDA 安裝指令；補 P01 實測證據
- 工作區：main;head=none;working_tree=modified;python=3.11.9;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=none;working_tree=modified;python=3.11.9;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T01:29:43.345681+00:00"}
- 驗證：Windows Python 3.11.9 匯入 flask、av、cv2、numpy、skimage、torch、torchvision 成功；check_env 列出 ffmpeg 9.1／ffprobe 9.1；缺工具反例與 pytest 替身通過；格式負例被 Ruff format 攔截；還原後完整關卡五項全 0；`.venv/`、影片、.DS_Store 被忽略，requirements.txt／pyproject.toml 未被忽略
- 人工決定：無
- 驗收依據：P01-AC01～P01-AC04 已保存實測或反例證據；人工簽收仍未確認
- 交接：P01 等待組長人工驗收；驗收通過後依規定只更新 P01人工驗收與已完成，未取得確認前不得開 P02。

## W0005 P01 文件同步後重驗全通過

- 時間與工作者：2026-12-22T09:32:31+08:00，Copilot（project-pilot implementation 工作階段）
- 任務與狀態：P01 保持待驗收；P01-T01～P01-T06 已全部落實，P01-AC01～P01-AC04 已有證據
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P01
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：文件同步後重跑 P01 專案與文件品質關卡；未變更需求、規則或驗收條件
- 工作區：main;head=none;working_tree=modified;python=3.11.9;ffmpeg=9.1;after_sync=W0004
- 關卡結果：{"baseline":"main;head=none;working_tree=modified;python=3.11.9;ffmpeg=9.1;after_sync=W0004","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T01:32:31.048373+00:00"}
- 驗證：五項專案檢查及文件一致性通過；契約不適用；未人工簽收
- 人工決定：無
- 驗收依據：P01-AC01～P01-AC04 已保存證據；人工決定欄仍為無
- 交接：等待組長人工驗收 P01；未確認前不得標已完成或開 P02。

## W0006 P01 修正 code review 環境檢查與測試

- 時間與工作者：2026-12-22T10:13+08:00，Copilot（code review fix 工作階段）
- 任務與狀態：P01 保持待驗收；修正審查發現的環境工具檢查與測試型別標註
- 開工確認：使用者明確要求修復，不變更 P01 範圍
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P01
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：集中 FFmpeg／FFprobe 探測與版本執行；依退出碼判定可用性；測試補無效執行檔反例並為公開測試函式標註型別
- 工作區：main;head=none;working_tree=modified;review_fix=W0006
- 關卡結果：{"baseline":"main;head=none;working_tree=modified;review_fix=W0006","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T02:15:38.534264+00:00"}
- 驗證：環境檢查紅燈轉綠燈，兩項 pytest 通過；Ruff lint、Ruff format、Biome、pytest、node test 全部 0
- 人工決定：無
- 驗收依據：P01-AC01～P01-AC04 原證據保留；本次修正未取得人工簽收
- 交接：P01 仍待人工驗收；修正已落實，未提交；未自行開啟 P02

## W0007 P01 人工驗收通過

- 時間與工作者：2026-12-22T10:16+08:00，Copilot（人工驗收工作階段）
- 任務與狀態：P01 已人工驗收完成；P01-T01～P01-T06 已全部完成，P01-AC01～P01-AC04 已通過
- 開工確認：使用者確認「P01我已驗收」；不包含 P02 開工授權
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P01
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：依使用者明確回覆，P01 人工驗收由未確認改為通過 W0007，階段由待驗收改為已完成
- 工作區：main;head=none;working_tree=modified
- 關卡說明：沿用 W0006 已通過的專案與文件關卡結果，本次人工簽收不改動關卡
- 驗證：P01 全部小任務與四項驗收證據已保存；人工決定為通過
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「P01我已驗收」
- 交接：P01 已完成並人工簽收；P02 仍為待開始，未取得開工授權不得實作
