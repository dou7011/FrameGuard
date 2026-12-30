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

## W0008 P02 開始實作 RAFT 與 Farneback 雙光流

- 時間與工作者：2026-12-22T10:21:37+08:00，Copilot（project-pilot implementation 工作階段）
- 開工確認：P02 實作篩圍由待開始進入進行中，依 P02-T01～P02-T03 及 P02-AC01～P02-AC04
- 任務與狀態：P02 已取得開工授權；目前進行 P02-T01，階段由待開始改為進行中
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P02
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：開始實作離線 RAFT Small 權重準備、Farneback 與 RAFT 雙光流、裝置回退及 benchmark
- 工作區：main;head=b9413b6;working_tree=modified
- 關卡結果：尚未執行 P02 品質關卡
- 驗證：開工規格與授權已保存；尚未有 P02 測試或實作證據
- 人工決定：無
- 驗收依據：P02-AC01～P02-AC04 尚未執行
- 交接：下一步先建立 P02 正反例測試，再實作離線載入、兩種光流、效能量測與實測紀錄

## W0009 P02 完成實作與自動驗收、等待人工驗收

- 時間與工作者：2026-12-22T10:39+08:00，Copilot（project-pilot implementation 工作階段）
- 任務與狀態：P02-T01～P02-T03 已落實；P02-AC01～P02-AC04 已有實測或反例證據；P02 保持進行中，等待人工驗收
- 開工確認：沿用 W0008 使用者授權範圍，未變更需求與驗收條件
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P02
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：新增離線 RAFT 權重準備、Farneback 與 RAFT 雙光流模組、CUDA CPU 回退、benchmark 與 4 項 pytest 正反例
- 工作區：main;head=b9413b6;working_tree=modified;python=3.11.9;torch=2.7.1+cpu;torchvision=0.22.1+cpu
- 關卡結果：{"baseline":"main;head=b9413b6;working_tree=modified;p02=W0008-venv","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T02:39:49.330021+00:00"}
- 驗證：P02 聚焦 pytest 4 項通過；完整 pytest 6 項通過；RAFT 權重雜湊 01064c6d；合成整幅平移 129×129 實測 RAFT 2.998861；模型權重快取缺失反例通過；CPU benchmark 299 對、357.660306 秒、0.835989 flow_pairs_per_second；NVIDIA 未實測
- 人工決定：無
- 驗收依據：P02-AC01～P02-AC04 已保存自動及實測證據；人工簽收仍未確認
- 交接：等待組長人工驗收 P02；未取得確認前不得標 P02 已完成或自行開啟 P03

## W0010 P02 修正光流效能量測分離

- 時間與工作者：2026-12-22T10:45+08:00，Copilot（code review fix 工作階段）
- 任務與狀態：P02 保持進行中；修正 P02-T03 效能量測，未變更 P02 範圍
- 開工確認：沿用 W0008 使用者授權及 P02-T03 範圍
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P02
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：依 code review 修正 benchmark，分別累計 Farneback 與 RAFT 的耗時並輸出獨立欄位；新增公開介面回歸測試，驗證兩方法耗時欄位存在且合併耗時等於兩者之和
- 工作區：main;head=b9413b6;working_tree=modified;python=3.11.9
- 關卡結果：{"baseline":"W0010","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2d6c","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T02:47:37.346095+08:00"}
- 驗證：P02 光流測試 5 項通過；完整 pytest 7 項通過；Ruff、Ruff format、Biome、node test 全通過；`benchmark()` 回傳 `farneback_elapsed_seconds`、`raft_elapsed_seconds`、`flow_elapsed_seconds`
- 人工決定：無
- 驗收依據：P02-AC01 原有效證據保留；P02-T03 分開量測缺漏已有回歸測試，人工簽收仍未確認
- 交接：等待組長人工驗收 P02；未取得確認前不得標 P02 已完成或自行開啟 P03

## W0011 P02 人工驗收通過

- 時間與工作者：2026-12-22T10:51+08:00，Copilot（人工驗收工作階段）
- 任務與狀態：P02-T01～P02-T03 已全部完成；P02-AC01～P02-AC04 已人工驗收通過；P02 由進行中改為已完成
- 開工確認：沿用 W0008 的 P02 開工授權；本次人工決定不包含 P03 開工授權
- 規格確認：沿用 V1，未變更需求與驗收條件
- 影響階段：P02、P03
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：依使用者明確回覆「P02我已驗收」，將 P02 人工驗收由未確認改為通過 W0011，階段由進行中改為已完成
- 工作區：main;head=b9413b6;working_tree=modified
- 關卡結果：{"baseline":"main;head=b9413b6;working_tree=modified","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T02:52:03.544719+00:00"}
- 驗證：P02 聚焦 pytest 5 項通過；完整 pytest 7 項通過；Ruff、Ruff format、Biome、node test 全通過；文件同步後驗證一致性
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「P02我已驗收」
- 交接：P02 已人工簽收完成；P03 仍為待開始，未取得開工授權不得實作

## W0012 P03 開始實作影片探測與解碼時間軸

- 時間與工作者：2026-12-22T10:55+08:00，Claude Code（P03 實作工作階段）
- 開工確認：P03 使用者於 2026-12-22 明確回覆「我授權P03，你可以幫我實作」，範圍為 P03-T01～P03-T03 及 P03-AC01～P03-AC03
- 任務與狀態：P03 由待開始改為進行中；目前進行 P03-T01
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P03
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：登記開工授權，尚無程式變更
- 工作區：main;head=06763cd;working_tree=docs-only
- 關卡結果：尚未執行 P03 品質關卡
- 驗證：開工前 sync --check 與 --ready 已執行；尚無 P03 測試或實作證據
- 人工決定：無
- 驗收依據：P03-AC01～P03-AC03 尚未執行
- 交接：下一步先寫 `tests/detectors/test_video.py` 失敗測試，再實作 `detectors/errors.py` 與 `detectors/video.py`

## W0013 P03 完成實作與自動驗收、等待人工驗收

- 時間與工作者：2026-12-22T11:01+08:00，Claude Code（P03 實作工作階段）
- 任務與狀態：P03-T01～P03-T03 已落實；P03-AC01～P03-AC03 已有自動測試證據；P03 由進行中改為待驗收
- 開工確認：P03 沿用 W0012 使用者授權範圍
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P03、P04、P05、P06
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：新增 `detectors/errors.py`（7 個錯誤碼與繁中訊息、`VideoError`）、`detectors/video.py`（`probe_video`、`iter_frames`、`VideoInfo`、`Frame`）、`tests/video_factory.py`（執行時產生短片）與 `tests/detectors/test_video.py`；探測會完整解碼一次，以實際影格建立時間軸；檔案在封包邊界截斷時 FFmpeg 不報錯，因此另比對容器宣告的封包數；限制 FFmpeg 只用 file 協定，避免上傳檔引用遠端網址
- 工作區：main;head=06763cd;working_tree=modified;p03=94eeb0a76500;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=06763cd;working_tree=modified;p03=94eeb0a76500;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T03:00:44.257532+00:00"}
- 驗證：紅燈 `python -m pytest tests/detectors/test_video.py` 43 項失敗（介面骨架未實作）；首次綠燈前 1 項失敗為測試取樣點落在標記外，修正測試後 43 項通過；完整 pytest 50 項通過；Ruff、Ruff format、Biome、node test 全通過；開發機 10 秒 1920×1080 片探測約 0.20 秒、逐幀輸出約 1.35 秒；macOS、Linux 未實測
- 已知限制：封包內僅少量位元組損壞且 FFmpeg 未回報時無法偵測；經毫秒時間基準容器轉封裝、時間戳抖動超過 1 個 time base 單位的影片會判為 VFR 並提示轉檔；副檔名與內容皆為 MOV（qt）的檔案不接受
- 人工決定：無
- 驗收依據：P03-AC01～P03-AC03 自動測試證據已保存；人工簽收仍未確認
- 交接：變更全部未提交；等待組長人工驗收 P03，未取得確認前不得標已完成或開啟 P04

## W0014 P03 人工驗收通過

- 時間與工作者：2026-12-22T11:02+08:00，Claude Code（人工驗收登記）
- 任務與狀態：P03-T01～P03-T03 已全部完成；P03-AC01～P03-AC03 已人工驗收通過；P03 由待驗收改為已完成
- 開工確認：P03 沿用 W0012 的開工授權；本次人工決定不包含 P04 開工授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P03、P04
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：依使用者明確回覆「P03 我已驗收」登記簽收；無程式變更
- 工作區：main;head=06763cd;working_tree=modified;p03=94eeb0a76500
- 驗證：P03 程式與測試檔雜湊與 W0013 相同；品質關卡沿用 W0013，本次僅文件變更，未重跑專案檢查；文件同步與一致性檢查
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「P03 我已驗收」
- 交接：P03 已人工簽收完成；全部變更仍未提交；P04 仍為待開始，未取得開工授權不得實作

## W0015 P04 開始實作受控刪幀與凍結測試資料產生器

- 時間與工作者：2026-12-22T11:07+08:00，Claude Code（P04 實作工作階段）
- 開工確認：P04 使用者於 2026-12-22 明確回覆「我授權P04，開始實作」，範圍為 P04-T01～P04-T04 及 P04-AC01～P04-AC03
- 任務與狀態：P04 由待開始改為進行中；目前進行 P04-T01
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P04
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：登記開工授權，尚無程式變更
- 工作區：main;head=d121265;working_tree=docs-only
- 關卡結果：尚未執行 P04 品質關卡
- 驗證：開工前 sync --check 與 --ready 通過；既有 pytest 50 項通過；尚無 P04 測試或實作證據
- 人工決定：無
- 驗收依據：P04-AC01～P04-AC03 尚未執行
- 交接：下一步先寫 `tests/experiments/` 失敗測試，再實作 `experiments/generate_test.py` 與 `experiments/frame_clips.py`

## W0016 P04 完成實作與自動驗收、等待人工驗收

- 時間與工作者：2026-12-22T11:21+08:00，Claude Code（P04 實作工作階段）
- 任務與狀態：P04-T01～P04-T04 已落實；P04-AC01～P04-AC03 已有自動測試證據；P04 由進行中改為待驗收
- 開工確認：P04 沿用 W0015 使用者授權範圍
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P04、P05、P07、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：新增 `experiments/generate_test.py`（選位、分組、編輯、重解碼驗證、manifest 與答案）、`experiments/frame_clips.py`（三種幀率幀號片）、`experiments/encoding.py`（兩者共用的 H.264 編碼器）、`tests/experiments/test_generate.py` 與 `tests/experiments/test_frame_clips.py`；`tests/video_factory.py` 增加可替換的畫面產生函式；README 增加產生測試資料說明；編碼預設由 `medium` 改為 `veryfast`，因 1080p 高雜訊片實測編碼 60 幀由 3.74 秒降為 1.75 秒、檔案大約 8%
- 工作區：main;head=d121265;working_tree=modified;p04=52f058dc938e;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=d121265;working_tree=modified;p04=52f058dc938e;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T03:21:19.681449+00:00"}
- 驗證：紅燈 `python -m pytest tests/experiments` 26 項失敗、9 項錯誤，皆為介面骨架未實作；綠燈 45 項通過；完整 pytest 95 項通過；Ruff、Ruff format、Biome、node test 全通過；合成 1080p 兩個來源（300 幀 29.97 FPS、100 幀靜止 25 FPS）以命令列產生 14 部全數通過重解碼驗證，與測試並行時耗時約 2 分 14 秒；凍結區間內相鄰影格平均灰階差最大 0.31、區間外最小 0.80；320×180 雜訊標準差 3／8／15 與 640×360 雜訊 15 各 7 版皆通過；目視 29.97 FPS 幀號片第 0、137、299 幀正確；macOS、Linux 與實拍影片未實測
- 已知限制：有損編碼使凍結區間並非逐位元相同；完全靜止的片段無法從畫面分辨答案是否差一幀，此時只核對影格數與整體畫面；內容不同但拍自同一段原始影片的檔案無法自動辨識，需由操作者每段只放一個檔案；片頭、片尾邊界案例不在此產生器範圍，由 P05 合成序列測試
- 人工決定：無
- 驗收依據：P04-AC01～P04-AC03 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：一、執行 `python -m experiments.frame_clips --output datasets/frame_clips`，開啟三部影片，預期大字幀號從 0000 連續遞增；二、把一部自有 MP4 放進 `datasets/original`，執行 `python -m experiments.generate_test --input datasets/original --output datasets/generated --seed 42`，預期顯示「已產生 7 部」（來源至少 92 幀），並可在 `annotations.json` 的位置看到跳動或停格
- 交接：變更全部未提交；等待組長人工驗收 P04，未取得確認前不得標已完成或開啟 P05；P08 仍需自有或授權原始影片

## W0017 P04 依程式碼審查退回修正

- 時間與工作者：2026-12-22T11:31+08:00，Claude Code（P04 修正工作階段）
- 任務與狀態：P04 由待驗收改為需修改；重開 P04-T01～P04-T03 與 P04-AC01～P04-AC03
- 開工確認：P04 使用者於 2026-12-22 審查報告後明確回覆「幫我全部修復」，範圍為該報告的規範 13 項與規格 4 項發現
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P04
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：審查以 d121265 比較工作區，由使用者呼叫的技能啟動兩個唯讀審查代理，未修改檔案；主要發現為 320×180、CRF 23、含雜訊且移動緩慢的來源會把正確輸出誤判為 `CONTENT_MISMATCH`，以及分組值 `tuning` 與名詞表 `tune` 不一致
- 工作區：main;head=d121265;working_tree=modified;p04=52f058dc938e
- 驗證失效：W0016 關卡結果因即將修改產生器、驗證與答案欄位而失效
- 驗證：審查發現已重現，尚未修正
- 人工決定：退回
- 驗收依據：P04 尚未簽收
- 交接：下一步先寫失敗測試再修正，完成後重跑關卡並重新送驗

## W0018 P04 完成審查修正、等待人工驗收

- 時間與工作者：2026-12-22T11:38+08:00，Claude Code（P04 修正工作階段）
- 任務與狀態：P04-T01～P04-T03 與 P04-AC01～P04-AC03 重驗通過；P04 由需修改改為待驗收
- 開工確認：P04 沿用 W0017 使用者授權範圍
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P01、P02、P03、P04、P05、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：驗證先濾除雜訊，再與鄰近及移位後的來源影格比較，避免誤判正確輸出；分組值改為 `tune`、參數改為 `--tune-sources` 並拒絕負數；欄位改名 `is_low_discernibility`，看不出變化的刪幀與凍結列低可辨識度；非 MP4 檔案列入 manifest；manifest 增加 `splits`；解碼失敗保留原始錯誤碼；產生器拆成五個模組，合併重複的紀錄欄位、幀率換算與來源影格參數；`detectors/video.py` 新增 `iter_full_size_images`；新增 `scripts/console.py` 供四個命令列工具共用；測試各自使用資料副本並補上型別標註
- 工作區：main;head=d121265;working_tree=modified;code=033cd612fdbc;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=d121265;working_tree=modified;code=033cd612fdbc;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T03:37:32.747351+00:00"}
- 驗證：紅燈 7 項，對應驗證誤判、分組名稱、欄位名稱、略過檔案、分組數量與負數參數；停頓片段測試以舊選位邏輯執行確認會變紅；`ODD_DIMENSIONS`、`STREAM_MISMATCH`、`FREEZE_NOT_STATIC` 為補寫的覆蓋測試，沒有紅燈；`tests/experiments` 57 項、完整 pytest 107 項通過；Ruff、Ruff format、Biome、node test 全通過；96 種合成條件（320×180 與 640×360、雜訊標準差 0～12、每 1 或 5 幀移動、CRF 18／23／30、兩種亮度）共 288 部正確影片無誤判，384 次答案移位 1 幀全部被拒；命令列實際執行產生 7 部並列出略過的 `.mov`；macOS、Linux 與實拍影片未實測
- 已知限制：有損編碼使凍結區間並非逐位元相同；完全靜止的片段無法從畫面分辨答案是否差一幀；拍自同一段原始影片但內容不同的檔案無法自動辨識；全部幀數都看不出變化時仍會產生並標低可辨識度
- 人工決定：無
- 驗收依據：P04-AC01～P04-AC03 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：同 W0016 的兩個步驟，另可在 `manifest.json` 的 `splits` 與 `sources` 核對分組數量與略過原因
- 交接：變更全部未提交；等待組長人工驗收 P04，未取得確認前不得標已完成或開啟 P05

## W0019 P04 依 P03 程式碼審查退回修正

- 時間與工作者：2026-12-22T12:00+08:00，Claude Code（P03 審查修正工作階段）
- 任務與狀態：P04 由待驗收改為需修改；新增 P04-T05 與 P04-AC04、P04-AC05，P04-T01～P04-T04 維持完成
- 開工確認：P04 使用者於 2026-12-22 貼上 P03 審查報告並明確回覆「幫我全部修復」，範圍為該報告的 Standards 10 項與 Spec 6 項發現
- 規格確認：V1 沿用，R01 需求正文未變更；驗收條件只增列 P04-AC04、P04-AC05
- 影響階段：P03、P04
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：P03 已簽收，依規則變更節保留原簽收，在當前階段加獨立任務重驗；尚未修改 `detectors/video.py`
- 工作區：main;head=d121265;working_tree=modified;code=033cd612fdbc
- 驗證失效：W0018 關卡結果因即將修改影片讀取程式而失效
- 驗證：以合成片重現 7 項：23.976、24、29.97、30、59.94、60、120 FPS 經 MKV 轉封裝被判 VFR（25 FPS 正常）；編輯清單剪到 2 秒的片被判損毀；分段檔在片段邊界截斷仍判正常；320×180 接 160×96 仍判正常；45 度旋轉與封面圖音訊檔都回 `UNSUPPORTED_FORMAT`；PyAV 的 EIO、ENOMEM 會被轉成 `DECODE_FAILED`
- 人工決定：退回
- 驗收依據：P04 尚未簽收
- 交接：下一步先寫失敗測試再修正，完成後重跑關卡並重新送驗

## W0020 P04 完成 P03 審查修正、等待人工驗收

- 時間與工作者：2026-12-22T12:05+08:00，Claude Code（P03 審查修正工作階段）
- 任務與狀態：P04-T05 已落實；P04-AC04、P04-AC05 已有自動測試證據；P04 由需修改改為待驗收
- 開工確認：P04 沿用 W0019 使用者授權範圍
- 規格確認：V1 沿用，R01 需求正文未變更
- 影響階段：P03、P04、P05、P06、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：`detectors/video.py` 接受毫秒取整的固定幀率、以宣告長度分辨剪尾與截斷、拒絕中途改變尺寸、略過封面圖、系統錯誤不再改寫成損毀、旋轉處理集中並只傳遞 `stream`；新增 `detectors/mp4.py`、`detectors/limits.py` 與三個錯誤碼；訊息中的上下限改取自常數；測試改名並拆開縮放與色彩、灰階改以獨立亮度值驗證、提早關閉改為直接檢查容器已關閉、合併重複參數。審查範圍外另修兩項：標題為 Big5 等非 UTF-8 的影片會當掉、無法辨識編碼的檔案會丟出 `AttributeError`
- 工作區：main;head=d121265;working_tree=modified;code=4d8829c8a2cb;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=d121265;working_tree=modified;code=4d8829c8a2cb;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T04:04:37.942056+00:00"}
- 驗證：紅燈 23 項（介面與錯誤碼已存在、行為未實作），後續 Big5 標題與未知編碼 3 項紅燈；`truncate_before_first_packet` 為補寫的覆蓋案例，沒有紅燈；1 項新測試原本把取整後的 24.94 FPS 固定幀率誤列為 VFR，已改為真正變速的案例；完整 pytest 147 項通過；Ruff、Ruff format、Biome、node test 全通過；截斷與隨機改寫位元組共 1000 個樣本中，截斷後仍被接受的 9 個都保有全部 90 幀；轉封裝的 29.97 FPS 合成來源以命令列產生 7 部並全數通過驗證；macOS、Linux 與實拍影片未實測
- 已知限制：分段式 MP4 沒有 `mfra` 時一律拒絕，即使內容完整；約 235 FPS 以上的毫秒取整影片仍會判為 VFR；1000 個損壞樣本中有 2 個讓 FFmpeg 回報記憶體不足，無法與真正的記憶體不足區分；另有 1 個因片段標頭被改寫而少讀 60 幀仍被接受；封包內少量位元組損壞仍無法偵測
- 人工決定：無
- 驗收依據：P04-AC01～P04-AC05 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：同 W0016 的兩個步驟；另把一部 MKV 以 `ffmpeg -i 來源.mkv -c copy 輸出.mp4` 轉封裝後放進 `datasets/original` 產生資料，預期不再出現「不支援可變幀率影片」（來源本身須為固定幀率 H.264）
- 交接：變更全部未提交；等待組長人工驗收 P04，未取得確認前不得標已完成或開啟 P05

## W0021 P04 依第二次程式碼審查退回修正

- 時間與工作者：2026-12-22T13:18+08:00，Claude Code（P04 第二次審查修正工作階段）
- 任務與狀態：P04 由待驗收改為需修改；重開 P04-T01～P04-T03 與 P04-AC01～P04-AC03，P04-T04、P04-T05 維持完成
- 開工確認：P04 使用者於 2026-12-22 審查報告後明確回覆「全部修正」，範圍為該報告的規範 12 項與規格 4 項發現
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P04
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：審查以 HEAD 8350f28 比較工作區，由使用者呼叫的技能啟動兩個唯讀審查代理，未修改專案檔案；主要發現為看得出變化的修改被標成低可辨識度、退回選位時選到看不出變化的位置、低對比來源的錯誤答案通過驗證，以及磁碟等系統錯誤會中斷產生器並留下無法重跑的半套輸出
- 工作區：main;head=8350f28;working_tree=modified；W0020 記載的 P03 修正已另行提交為 8350f28，P04 變更仍未提交
- 驗證失效：W0020 關卡結果因即將修改選位、驗證、輸出格式與影片資訊而失效
- 驗證：規格 3 項行為問題已用合成片重現；磁碟已滿情境由審查代理模擬；尚未修正
- 人工決定：退回
- 驗收依據：P04 尚未簽收
- 交接：下一步先寫失敗測試再修正，完成後重跑關卡並重新送驗

## W0022 P04 完成第二次審查修正、等待人工驗收

- 時間與工作者：2026-12-22T13:27+08:00，Claude Code（P04 第二次審查修正工作階段）
- 任務與狀態：P04-T01～P04-T03 與 P04-AC01～P04-AC03 重驗通過；P04 由需修改改為待驗收
- 開工確認：P04 沿用 W0021 使用者授權範圍
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P03、P04、P05、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：選位改為三層（兩側活動足夠且看得出變化、看得出變化、其餘），低可辨識度只標第三層，原因寫入 `placement_issue`；驗證時同時檢查答案前後各移 1 幀是否會被拒絕，結果寫入 `is_position_confirmed` 並在摘要提示；讀寫錯誤改為繁體中文訊息，中止時移除未完成的輸出；原因訊息全部補上處理方式；答案檔鍵名統一為 `versions`；刪幀與凍結改為各自的類別，取消分散的類型判斷；產生結果改以 `Dataset` 回傳，不再先標成已產生；產生器拆出 `dataset.py`、`placement.py`、`splits.py`；幀率換算移到 `VideoInfo.nominal_rate`；測試繪圖函式合併重複；README 更新開發狀態與欄位說明，SPEC 名詞表增列五項
- 工作區：main;head=8350f28;working_tree=modified;code=1613398455e2;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=8350f28;working_tree=modified;code=1613398455e2;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T05:26:55.280862+00:00"}
- 驗證：紅燈 `python -m pytest tests/experiments` 34 項失敗，皆為行為或欄位未實作，其中一部分只因答案檔鍵名改變；選位單元測試隨重構補寫，沒有獨立紅燈；綠燈 `tests/experiments` 78 項、完整 pytest 166 項通過；Ruff、Ruff format、Biome、node test 全通過；36 種合成條件（320×180 與 640×360、雜訊標準差 0／4／10、每幀移動 0.2／1／3 像素、對比 12／110）共 252 部正確影片無誤判，216 部修改版中 136 部位置已確認、80 部標為未確認；命令列實際執行產生 7 部，重跑時正確拒絕非空資料夾；macOS、Linux 與實拍影片未實測
- 已知限制：曾試將驗證門檻降到 4 灰階以核對低對比來源，會把含雜訊的正確影片誤判為不一致，因此未採用；低對比或幾乎靜止的來源只能標示未確認，錯誤答案不會自動判為失敗；全片看不出變化的長片需逐一檢查所有位置，選位時間會增加；其餘同 W0018
- 人工決定：無
- 驗收依據：P04-AC01～P04-AC05 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：同 W0016、W0020 的步驟；另在 `manifest.json` 檢視 `is_low_discernibility` 為 `true` 與 `is_position_confirmed` 為 `false` 的版本，確認比例合理，並人工查看未確認的版本
- 交接：變更全部未提交；等待組長人工驗收 P04，未取得確認前不得標已完成或開啟 P05

## W0023 P04 人工驗收通過

- 時間與工作者：2026-12-22T13:28+08:00，Claude Code（人工驗收登記）
- 任務與狀態：P04-T01～P04-T05 已全部完成；P04-AC01～P04-AC05 已人工驗收通過；P04 由待驗收改為已完成
- 開工確認：P04 沿用 W0015 的開工授權與 W0019、W0021 的修正授權；本次人工決定不包含 P05 開工授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P03、P04、P05
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：依使用者明確回覆「驗收通過」登記簽收；無程式變更
- 工作區：main;head=8350f28;working_tree=modified;code=1613398455e2
- 驗證：程式、測試與設定檔雜湊與 W0022 相同；品質關卡沿用 W0022，本次僅文件變更，未重跑專案檢查；文件同步與一致性檢查
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「驗收通過」；回覆未附各步驟的操作結果或實拍影片資訊
- 交接：P04 已人工簽收完成；P04 變更仍未提交；P05 仍為待開始，未取得開工授權不得實作

## W0024 P05 開始實作共用特徵、事件判定與分析核心

- 時間與工作者：2026-12-22T13:39+08:00，Claude Code（P05 實作工作階段）
- 開工確認：P05 使用者於 2026-12-22 明確回覆「授權 P05 開工」，範圍為 P05-T01～P05-T04 及 P05-AC01～P05-AC05
- 任務與狀態：P05 由待開始改為進行中；目前進行 P05-T01
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P04、P05
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：登記開工授權，尚無程式變更；使用者選擇「只放行 json.dumps」，解決 P05-T04 命令列輸出與 P04 答案隔離測試的衝突；片頭凍結依計畫書 §7.1 補測
- 工作區：main;head=6f0898b;working_tree=docs-only
- 關卡結果：尚未執行 P05 品質關卡
- 驗證：開工前 sync --check 與 --ready 通過；既有 pytest 166 項通過（79 秒）；尚無 P05 測試或實作證據
- 人工決定：無
- 驗收依據：P05-AC01～P05-AC05 尚未執行
- 交接：下一步先寫 `tests/detectors/test_features.py` 失敗測試，再實作 `detectors/features.py`

## W0025 P05 完成實作與自動驗收、等待人工驗收

- 時間與工作者：2026-12-22T13:56+08:00，Claude Code（P05 實作工作階段）
- 任務與狀態：P05-T01～P05-T04 已落實；P05-AC01～P05-AC05 已有自動測試證據；P05 由進行中改為待驗收
- 開工確認：P05 沿用 W0024 使用者授權範圍
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P02、P04、P05、P06、P07、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：新增 `config.py`（判定參數）、`detectors/features.py`、`detectors/events.py`、`detectors/analyzer.py`（含命令列入口）及 `tests/detectors/` 三個測試檔；`detectors/flow.py` 的 RAFT 增收 RGB，因計畫書 §4.1、§4.3 規定而 P02 只收灰階；`tests/experiments/test_generate.py` 隔離檢查依 W0024 決定調整；`tests/video_factory.py` 增加紋理行人；`pyproject.toml` 登記 `real_raft` 標記；README 增加命令列分析說明
- 工作區：main;head=6f0898b;working_tree=modified;code=8e64dd069b7f;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=6f0898b;working_tree=modified;code=8e64dd069b7f;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T05:51:46.458744+00:00"}
- 驗證：紅燈特徵與判定 34 項、分析核心 22 項、RGB 輸入 3 項、隔離檢查 3 項失敗，皆為行為未實作；判定測試中 1 項因測試資料錯誤而修正資料，規則未改；綠燈完整 pytest 242 項通過（關卡內 165 秒），Ruff、Ruff format、Biome、node test 通過；命令列以真實 RAFT 於 CPU 執行 4 部 50 幀 160×96 合成片：正常片無誤報、刪 15 幀兩方法皆檢出第 25 幀、凍結檢出 [27,40)（答案 [25,40)）、燒錄幀號方塊閃動的片未檢出刪幀且 RAFT 有 2 處誤報，每部約 21 秒；另以 Farneback（RAFT 以固定值代替）執行 170 幀小人物片 7 種修改，三種刪幀皆落在第 70 幀，三種凍結皆檢出；CUDA、macOS、Linux 與實拍影片未實測
- 已知限制：參數為初始值，待 P08 校準；每 5 幀才移動 1 像素的物體大量誤報刪幀與凍結；邊緣模糊的慢速移動，Farneback 漏報刪 5 幀（刪 15、30 幀與凍結因量測逾時未跑）；恢復點後不足 15 幀即到片尾時，局部門檻偏低會多報刪幀；凍結 30、60 幀的小人物片在第 57 幀各有 1 處誤報；凍結起點可能因壓縮晚 2～5 幀；`probe_video` 執行期間無法取消，留待 P06 處理
- 人工決定：無
- 驗收依據：P05-AC01～P05-AC05 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：一、執行 `python -m experiments.frame_clips --output datasets/frame_clips` 或自備一部短片；二、執行 `python -m detectors.analyzer 影片.mp4 > result.json`，預期畫面顯示已完成對數，結束後 JSON 含 `methods.farneback`、`methods.raft_small` 與 `shared.freeze_events`；三、對不存在的檔案執行，預期顯示「無法讀取影片」且沒有 JSON
- 交接：變更全部未提交；等待組長人工驗收 P05，未取得確認前不得標已完成或開啟 P06

## W0026 P05 依程式碼審查退回修正

- 時間與工作者：2026-12-22T14:01+08:00，Claude Code（P05 審查修正工作階段）
- 任務與狀態：P05 由待驗收改為需修改；重開 P05-T01～P05-T04 與 P05-AC01～P05-AC05；依 CR-001 新增 P05-T05、P05-AC06、P05-AC07
- 開工確認：P05 使用者於 2026-12-22 審查報告後明確回覆「全部修正」，範圍為規範 9 項、規格 5 項發現，以及報告中說明會一併修正的權重下載問題
- 規格確認：V1 使用者於 2026-12-22 核准 CR-001，R01 增加短邊限制；其餘需求與驗收條件沿用
- 影響階段：P05、P06、P07
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-001
- 變更與原因：審查以 HEAD 6f0898b 比較工作區，由使用者呼叫的技能啟動兩個唯讀審查代理；主要發現為編碼影片的凍結終點提早使恢復點誤報為刪幀、CUDA 失敗後混用兩種裝置的數值、系統錯誤原因顯示不正確、`ssim` 空值與 CT-001 不一致；審查代理測試時曾未經同意下載約 4 MB 的官方 RAFT 權重至暫存區，未進入專案或既有快取
- 工作區：main;head=6f0898b;working_tree=modified;code=8e64dd069b7f
- 驗證失效：W0025 關卡結果因即將修改判定、分析核心、影片驗證與權重載入而失效
- 驗證：凍結 `[40,55)`、`[47,62)` 的快速移動合成片得終點 53、60，且第 55、62 幀誤報刪幀；只有雜湊檔名的權重快取會觸發下載；尚未修正
- 人工決定：退回
- 驗收依據：P05 尚未簽收
- 交接：下一步先寫失敗測試再修正，完成後重跑關卡並重新送驗

## W0027 P05 完成審查修正、等待人工驗收

- 時間與工作者：2026-12-22T14:07+08:00，Claude Code（P05 審查修正工作階段）
- 任務與狀態：P05-T01～P05-T05 與 P05-AC01～P05-AC07 驗證通過；P05 由需修改改為待驗收
- 開工確認：P05 沿用 W0026 使用者授權範圍
- 規格確認：V1 沿用 W0026 核准的 CR-001，其餘需求與驗收條件不變
- 影響階段：P01、P02、P04、P05、P06、P07、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-001
- 變更與原因：凍結兩端最多 3 組壓縮殘差若緊接明顯變化即併入區間，不改既有門檻，因放寬門檻會把遠處小人物的正常移動當成靜止；RAFT 改用 CPU 後從第一組影格重算，不再混用兩種裝置的數值；`probe_video` 依 CR-001 拒絕極窄影片，`ssim` 不再有空值，並移除以警告文字判斷的寫法；權重損壞回報為模型問題，只從快取載入；讀檔錯誤顯示檔名與建議，其他失敗保留原始原因；`scripts/console.py` 移至 `detectors/console.py` 以消除雙向依賴；判定程式以 `_ChangeMap` 集中活動計算，分析流程拆成 `_Analysis`；名詞表增列四項；AC04 測試強制 CPU 且缺權重即失敗
- 工作區：main;head=6f0898b;working_tree=modified;code=b2f1de8c1fed;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=6f0898b;working_tree=modified;code=b2f1de8c1fed;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"836ad64090a7247c8e7b2e6801d648339f31d076ea592c2ddc4816294b2b908f","contracts":[],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"node test","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0}],"time":"2026-12-22T06:06:48.785899+00:00"}
- 驗證：紅燈 15 項，指令為 `python -m pytest tests/detectors/test_events.py tests/detectors/test_features.py`（5 項）、`python -m pytest tests/detectors/test_analyzer.py -m "not real_raft"`（5 項）、`python -m pytest tests/detectors/test_flow.py -k "cached or unreadable"`（3 項）、`python -m pytest tests/detectors/test_video.py -k "pixels or sixteen"`（2 項）；W0025 漏記的紅燈指令為 `tests/detectors/test_features.py` 與 `test_events.py`（34 項）、`test_analyzer.py`（22 項）、`test_flow.py -k "raft_keeps or raft_rejects"`（3 項）、`tests/experiments/test_generate.py -k "answer"`（3 項）；綠燈完整 pytest 262 項通過（關卡內 71 秒），其餘四項檢查通過；三種場景各 6 種凍結與 3 種刪幀的 130 幀編碼片（RAFT 以固定值代替）：凍結終點 18 個全對、起點 15 個全對且其餘差 1～2 幀，恢復點誤報由 2 個降為 0，刪幀 9 個皆檢出第 60 幀；CUDA、macOS、Linux 與實拍影片未實測
- 已知限制：凍結離片頭或片尾不到 15 幀時，局部門檻受凍結段影響而多報刪幀，W0025 只揭露片尾；壓縮殘差超過 3 組時終點仍會提早；快取權重僅檢查格式完整，不重算雜湊；其餘同 W0025
- 人工決定：無
- 驗收依據：P05-AC01～P05-AC07 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：同 W0025，第三步的預期訊息改為「無法讀寫檔案 missing.mp4」並提示確認影片路徑
- 交接：變更全部未提交；等待組長人工驗收 P05，未取得確認前不得標已完成或開啟 P06

## W0028 P05 人工驗收通過

- 時間與工作者：2026-12-22T14:09+08:00，Claude Code（人工驗收登記）
- 任務與狀態：P05-T01～P05-T05 已全部完成；P05-AC01～P05-AC07 已人工驗收通過；P05 由待驗收改為已完成
- 開工確認：P05 沿用 W0024 的開工授權與 W0026 的修正授權；本次人工決定不包含 P06 開工授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P04、P05、P06、P07
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-001
- 變更與原因：依使用者明確回覆「驗收通過」登記簽收，CR-001 隨之結案；無程式變更
- 工作區：main;head=6f0898b;working_tree=modified;code=b2f1de8c1fed
- 驗證：程式、測試與設定檔雜湊與 W0027 相同；品質關卡沿用 W0027，本次僅文件變更，未重跑專案檢查；文件同步與一致性檢查
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「驗收通過」；回覆未附各步驟的操作結果或實拍影片資訊
- 交接：P05 已人工簽收完成；P05 變更仍未提交；P06 仍為待開始，未取得開工授權不得實作

## W0029 P06 核准 CR-002 統一 API 回應格式

- 時間與工作者：2026-12-22T14:24+08:00，GitHub Copilot（API 回應格式規劃工作階段）
- 任務與狀態：P06 維持待開始、未授權；P06-T02、P06-T03、P06-AC02～P06-AC04、P07-T01、P07-T02、P07-AC05、P09-AC04 依 CR-002 修訂內容，未勾選或取消任何核取項
- 開工確認：無；本次只核准 CR-002 與文件修訂，不包含 P06 開工授權
- 規格確認：V1 使用者於 2026-12-22 核准 CR-002，API 回應格式採方案 A；其餘需求與驗收條件沿用
- 影響階段：P05、P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：新增 CR-002（統一 API 回應格式，已核准）、ADR-003（HTTP 狀態碼＋單一錯誤物件，不加外層包裝，已採用）；CT-001 由 V1 改為 V2
- 變更與原因：使用者詢問 API 回應格式是否統一，檢視後發現各路由各自定義且有缺漏（`limits` 未入契約、`404` 無對應 `code`、DELETE 未知任務與 `202`／`204` 本文未定義、跨源狀態碼未定、P06-AC02 寫「415 或 422」）；比較目前規格、方案 A、方案 B 後，使用者回覆「那用A吧，幫我修改所有文件」。新增 `docs/ai/changes/CR-002.md`、`docs/ai/decisions/ADR-003.md`；`docs/ai/contracts/CT-001.json` 升為 V2，新增 `conventions`、`schemas`、24 個 `error_codes`、3 個 `client_error_codes`，案例由 8 個增為 25 個；`docs/ai/SPEC.md` 修訂 R04、R05、R06、第 4 章失敗模式與重大決策、第 5 章 API 表並新增「API 回應通則」與「錯誤碼」、N05、第 9 章契約；P05、P06、P07、P09 階段檔同步。`stage` 沿用 P05 程式的 `validating`、`preparing_model`、`analysis`、`summarizing`，另加 `cleaning`，未採用討論時示意的其他名稱。RULES.md 的 API-02、API-08 選型不變，未改規則
- 工作區：main;head=f9b1867;working_tree=docs-only
- 驗證：以 `.venv` 的 Python 3.11.9 載入 CT-001.json 成功；`error_codes` 無重複、與前端自產代碼無重疊，涵蓋 `detectors/errors.py` 全部 11 個代碼；案例中 15 個錯誤 `code` 的狀態碼與錯誤碼表一致、串流錯誤皆標為可出現在串流中；`.venv\Scripts\python.exe docs/ai/sync.py --write` 後 `--check` 通過，`docs/ai/quality.py --docs` 通過；未執行程式測試，因本次沒有程式、測試或設定變更
- 人工決定：無
- 驗收依據：本次為需求變更核准，不是階段驗收；P06、P07、P09 尚未簽收，P05 簽收不變
- 交接：文件變更全部未提交；P06 仍為待開始，未取得開工授權不得實作；開工後依 CT-001 V2 先寫提供端與消費端的失敗測試

## W0030 P06 開始實作本機任務 API、取消清理與 CT-001 契約

- 時間與工作者：2026-12-22T14:40+08:00，Claude Code（P06 實作工作階段）
- 開工確認：P06 使用者於 2026-12-22 明確回覆「我授權P6開工」，範圍為 P06-T01～P06-T04 及 P06-AC01～P06-AC05
- 任務與狀態：P06 由待開始改為進行中；目前進行 P06-T01
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P06
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：登記開工授權，尚無程式變更
- 工作區：main;head=1a7e400;working_tree=docs-only
- 關卡結果：尚未執行 P06 品質關卡
- 驗證：開工前 sync --check 與 --ready 通過；RAFT 權重已在快取中；尚無 P06 測試或實作證據
- 人工決定：無
- 驗收依據：P06-AC01～P06-AC05 尚未執行
- 交接：下一步先寫 `tests/api/` 的任務生命週期失敗測試，再實作 `jobs.py`

## W0031 P06 完成實作與自動驗收、等待人工驗收

- 時間與工作者：2026-12-22T15:06+08:00，Claude Code（P06 實作工作階段）
- 任務與狀態：P06-T01～P06-T04 已落實；P06-AC01～P06-AC05 已有自動測試證據；P06 由進行中改為待驗收
- 開工確認：P06 沿用 W0030 使用者授權範圍
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-002、ADR-001、ADR-003 依既有決定實作，無新增案件
- 變更與原因：新增 `app.py`、`jobs.py`、`workspace.py`、`api_errors.py`、`templates/index.html`（最小頁面，供 `GET /`）、`static/js/ndjson.js`、`static/js/api.js`（契約消費端須驗證真實請求）、`tests/api/`、`tests/contracts/`、`tests/js/` 三檔、`tests/conftest.py`、`tests/api_harness.py`、`tests/analysis_doubles.py`；`config.py` 增加 `JobConfig` 與伺服器位址，`DetectionConfig` 數值不變；`detectors/video.py` 增加只檢查容器的 `check_container`；`quality.json` 登錄 CT-001 雙方；README、AGENTS.md 更新實際指令。訊息通道用 Pipe 取代 Queue，避免子程序異常結束時父程序卡住；啟動清理以檔案鎖判斷其他執行個體是否仍在使用；`Host` 只接受本機名稱以防 DNS 重新綁定；連接埠固定 8765
- 工作區：main;head=1a7e400;working_tree=modified;code=7a6178d1e6b2;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=1a7e400;working_tree=modified;code=7a6178d1e6b2;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"a5b6bcd49d18de55154b0b686d50c4c929d49a0673cae3633f6a9facced1d9f6","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-22T07:06:49.656595+00:00"}
- 驗證：紅燈 `python -m pytest tests/api` 60 項、`node --test tests/js/` 73 項，皆為行為未實作；實際連線實測另發現兩個缺陷並先重現（紅燈 2 項）再修正：連線重置時 Werkzeug 未關閉串流而要等 15 秒備援、超過上限時客戶端收到重置而非 413；提供端契約測試於實作後撰寫，以欄位改名與錯誤格式兩個負例證明能抓到破壞；綠燈 完整 pytest 352 項（260 秒）、node test 75 項、提供端契約 26 項通過，Ruff、Ruff format、Biome 通過；實際執行 `python app.py` 以 HTTP 驗證：只監聽 127.0.0.1:8765、重複啟動顯示原因、17 幀影片以真實 RAFT 完成分析、CPU RAFT 推論中取消 0.78 與 1.25 秒完成清理、斷線 2.05 秒清理、上傳 210 MiB 收到 413、強制結束伺服器後重啟清除殘留；Ctrl+C 只以測試確認結束時會清空暫存，未在終端機實際按鍵；另以內建瀏覽器（Chromium）從首頁載入 `api.js`，同源保留、忙碌錯誤、完整分析與中止上傳後 DELETE（1.3 秒清理）皆正確，瀏覽器儲存為空；桌面 Chrome、Edge、CUDA、macOS 與 Linux 未實測
- 已知限制：`probe_video` 逐幀驗證期間不檢查取消，最長等 5 秒寬限後強制結束，仍在 10 秒內；上傳停住又不關閉連線的非瀏覽器客戶端，最長 15 秒才釋放；清理失敗的目錄留到下次啟動才清除；伺服器存取日誌含完整 `job_id`，不含檔名、路徑與結果；每次分析需數秒啟動子程序，期間只有第一筆進度與心跳
- 人工決定：無
- 驗收依據：P06-AC01～P06-AC05 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：一、執行 `python app.py`，開啟 `http://127.0.0.1:8765` 應看到服務已啟動；二、另開 PowerShell 執行 `$job = (Invoke-RestMethod -Method Post http://127.0.0.1:8765/api/jobs).job_id; $job`，再執行 `curl.exe -N -H "Content-Type: application/octet-stream" --data-binary "@影片.mp4" "http://127.0.0.1:8765/api/jobs/$job/analyze"`，預期逐行出現進度，最後一行為 `result`；三、重做第二步並在分析中以第三個視窗執行 `curl.exe -i -X DELETE http://127.0.0.1:8765/api/jobs/<job_id>`，預期先回 202，再執行一次回 204，串流最後一行為 `cancelled`；四、執行 `Get-ChildItem $env:TEMP\frameguard-*\job-*`，預期沒有項目；五、按 Ctrl+C 停止伺服器，預期 `$env:TEMP` 沒有本次的 `frameguard-*` 目錄
- 交接：變更全部未提交；等待組長人工驗收 P06，未取得確認前不得標已完成或開啟 P07

## W0032 P06 依程式碼審查退回修正

- 時間與工作者：2026-12-22T15:26+08:00，Claude Code（P06 審查修正工作階段）
- 任務與狀態：P06 由待驗收改為需修改；重開 P06-T01～P06-T04 與 P06-AC01～P06-AC05
- 開工確認：P06 使用者於 2026-12-22 審查報告後明確回覆「全部修正」，範圍為規範 3 項違規與 4 項判斷性問題、程式碼壞味道、規格 6 項不符或未完成，以及報告所列未同步的文件
- 規格確認：V1 沿用，未變更需求；報告所列條文與實作的文字落差於修正時以 CR-003 處理
- 影響階段：P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：審查以 HEAD 1a7e400 比較工作區，由使用者呼叫的技能啟動兩個唯讀審查代理，兩者皆已結束；主要發現為上傳停住或緩慢時取消逾時、上傳途中關閉伺服器會留下影片、未知任務仍讀取上傳內容、日誌非結構化且缺關聯 ID 與耗時、兩個逾時常數不在 `config.py`、子程序結束沒有直接驗證
- 工作區：main;head=1a7e400;working_tree=modified;code=7a6178d1e6b2
- 驗證失效：W0031 關卡結果因即將修改任務管理、上傳、日誌與前端解析而失效
- 驗證：以實際連線重現：上傳停住後取消 13.7 秒才清理；每 0.5 秒送 100 位元組時 25 秒後仍為 202；上傳途中關閉後暫存區留下 1,966,080 位元組的影片；未知任務 5.0 秒後才回 404；客戶端直接關閉連線時 0.1 秒清理。W0031 已知限制所寫「最長 15 秒才釋放」不正確，持續緩慢上傳時不會釋放。尚未修正
- 人工決定：退回
- 驗收依據：P06 尚未簽收
- 交接：下一步先寫失敗測試再修正，完成後重跑關卡並重新送驗

## W0033 P06 完成審查修正、等待人工驗收

- 時間與工作者：2026-12-22T15:53+08:00，Claude Code（P06 審查修正工作階段）
- 任務與狀態：P06-T01～P06-T04 與 P06-AC01～P06-AC05 驗證通過；P06 由需修改改為待驗收
- 開工確認：P06 沿用 W0032 使用者授權範圍
- 規格確認：V1 依 W0032 使用者「全部修正」以 CR-003 對齊條文，斷線判定較原條文嚴格，其餘需求與驗收條件不變
- 影響階段：P06、P07、P09
- 異動規則：LOCAL-02
- 規則待辦：LOCAL-02：斷線判定文字已依 CR-003 調整並適用後續變更；是否用此規則檢查整個專案待使用者選擇（不掃描／只讀檢查／檢查後提修正計畫），未選擇前不掃描
- 管理項目：CR-003
- 變更與原因：新增 `request_handler.py`，上傳讀取每 0.1 秒檢查一次是否被要求停止，因 Windows 上關閉連線不一定會喚醒等待中的讀取；取消與關閉伺服器都會立即中止上傳並等清理完成；未知任務不再讀取上傳；`probe_video` 增加逐幀回呼以檢查取消；`structured_log.py` 輸出單行 JSON，停用含完整 `job_id` 的 Werkzeug 存取日誌；`JobConfig` 納入強制結束與清空上傳的時限，並檢查寬限、強制結束與刪檔重試總和小於 10 秒；`jobs.py` 拆為 `jobs.py`、`job_worker.py`、`job_events.py`，錯誤碼狀態與訊息併成一張表；子程序異常結束時記錄結束碼；前端錯誤保留原始原因、型別字串改用具名常數；`release_lock` 移除，啟動清理測試改用真正異常結束的程序；契約測試改名寫出預期結果
- 工作區：main;head=1a7e400;working_tree=modified;code=950c00688074;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=1a7e400;working_tree=modified;code=950c00688074;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"a5b6bcd49d18de55154b0b686d50c4c929d49a0673cae3633f6a9facced1d9f6","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-22T07:50:39.728113+00:00"}
- 驗證：紅燈 14 項，指令為 `python -m pytest tests/api/test_jobs_api.py -k "stalled or closing or unknown_job"`（4 項）、`tests/api/test_logs.py tests/api/test_server.py`（9 項）、`tests/detectors/test_analyzer.py -k validated`（1 項）；前端保留原因與「客戶端收到 cancelled」、「無人取消的停住上傳逾時釋放」三項測試與實作同時或之後撰寫，未先跑紅燈；子程序已結束的斷言屬補強證據，加入時即通過；綠燈 完整 pytest 366 項（581 秒）、node test 76 項、提供端契約 26 項通過，Ruff、Ruff format、Biome 通過；pytest 較 W0031 的 260 秒久，實測當時單獨載入分析模組即需約 12 秒，時間集中在未變更的 PyTorch 與 TorchVision，未與修正前版本在相同負載下比較；實際執行 `python app.py`：上傳停住後取消 0.14 與 0.16 秒清理（修正前 13.7 秒）、未知任務立即回 404（修正前 5 秒）、30 幀影片以真實 RAFT 完成分析且無殘留、CPU RAFT 推論中取消 1.62 與 1.22 秒、上傳途中按 Ctrl+C 約 2 秒結束、結束碼 0 且暫存區清空、日誌不含完整任務 ID；200 MB 上傳約 0.5 秒；桌面 Chrome、Edge、CUDA、macOS 與 Linux 未實測，內建瀏覽器於本次修正後未重測
- 已知限制：持續緩慢上傳且無人取消時仍占用唯一名額，直到傳完或取消；清理失敗的目錄留到下次啟動才清除；每次分析需數秒啟動子程序；W0031 所列上傳與日誌限制已解除
- 人工決定：無
- 驗收依據：P06-AC01～P06-AC05 自動測試證據已保存；人工簽收仍未確認
- 人工步驟：一至三同 W0031；四、重新保留任務並上傳較大的影片，上傳或分析途中於伺服器視窗按 Ctrl+C，預期伺服器結束，且 `Get-ChildItem "$env:TEMP\frameguard-*"` 沒有項目；五、伺服器視窗的紀錄每行為 JSON，不出現影片檔名與完整任務 ID
- 交接：變更全部未提交；等待組長人工驗收 P06 並選擇 LOCAL-02 掃描方式，未取得確認前不得標已完成或開啟 P07

## W0034 P06 LOCAL-02 規則異動選擇不掃描

- 時間與工作者：2026-12-22T16:37+08:00，Claude Code（P06 審查修正工作階段）
- 任務與狀態：P06 維持待驗收；任務與驗收項目不變
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P06
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：使用者選擇不掃描，LOCAL-02 依 CR-003 調整後的文字只更新文件並適用後續變更；未做全案檢查，不聲稱其他既有程式已依新文字核對；只改文件，沒有程式變更
- 工作區：main;head=1a7e400;working_tree=modified;code=950c00688074
- 驗證：sync --check 與文件一致性檢查；程式雜湊與 W0033 關卡相同，沿用其結果，未重跑品質關卡
- 人工決定：使用者於 2026-12-22 回覆「不掃描」
- 驗收依據：P06 人工簽收仍未確認；此決定不等於階段驗收
- 交接：變更全部未提交；等待組長依 W0033 的人工步驟驗收 P06

## W0035 P06 人工驗收通過

- 時間與工作者：2026-12-22T16:38+08:00，Claude Code（人工驗收登記）
- 任務與狀態：P06-T01～P06-T04 已全部完成；P06-AC01～P06-AC05 已人工驗收通過；P06 由待驗收改為已完成
- 開工確認：P06 沿用 W0030 的開工授權與 W0032 的修正授權；本次人工決定不包含 P07 開工、提交或推送授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-002、CR-003
- 變更與原因：依使用者明確回覆「驗收通過」登記簽收，CR-003 隨之結案；CR-002 仍有 P07、P09 部分未實作，維持已核准；無程式變更
- 工作區：main;head=1a7e400;working_tree=modified;code=950c00688074
- 驗證：程式、測試、設定與契約檔雜湊與 W0033 相同；品質關卡沿用 W0033，本次僅文件變更，未重跑專案檢查；文件同步與一致性檢查
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「驗收通過」；回覆未附各步驟的操作結果、瀏覽器或作業系統資訊，W0033 所列未實測平台仍為未實測
- 交接：P06 已人工簽收完成；P06 變更仍未提交；P07 仍為待開始，未取得開工授權不得實作

## W0036 P07 開始實作前端預覽、結果並列與播放器

- 時間與工作者：2026-12-22T16:50+08:00，Claude Code（P07 實作工作階段）
- 開工確認：P07 使用者於 2026-12-22 明確回覆「P7 授權開工」，範圍為 P07-T01～P07-T05 及 P07-AC01～P07-AC08
- 任務與狀態：P07 由待開始改為進行中；目前進行 P07-T01
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P07
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：登記開工授權，尚無程式變更；P06 的變更已在 7b60ffb 提交，W0035 所記「未提交」不再成立
- 工作區：main;head=7b60ffb;working_tree=docs-only
- 關卡結果：尚未執行 P07 品質關卡
- 驗證：開工前 sync --check 與 --ready 通過；RAFT 權重已在快取中；尚無 P07 測試或實作證據
- 人工決定：無
- 驗收依據：P07-AC01～P07-AC08 尚未執行
- 交接：下一步先寫時間軸、分析流程與播放器的失敗測試，再實作頁面

## W0037 P07 完成實作與審查修正、等待人工驗收

- 時間與工作者：2026-12-22T17:35+08:00，Claude Code（P07 實作工作階段）
- 任務與狀態：P07-T01～P07-T05 已落實；P07-AC01～P07-AC08 已有自動驗證證據；P07 由進行中改為待驗收
- 開工確認：P07 沿用 W0036 使用者授權範圍；審查發現由使用者於 2026-12-22 回覆「全部幫我修復」
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-002
- 變更與原因：改寫 `templates/index.html`，新增 `static/css/style.css`、`static/js/` 下 `app`、`contract`、`session`、`timeline`、`player`、`controls`、`events`、`labels`、`progress`、`results`、`charts`、`snapshots`、`dom` 模組、隨附 Chart.js 4.6.3 與授權、`tests/js/` 頁面與邏輯測試、`tests/manual/frontend_checklist.md`；`app.py` 把上傳上限帶入頁面；`static/js/api.js` 支援離開頁面時送出取消；`static/js/ndjson.js` 檢查事件種類、理由與證據。使用者叫用程式碼審查，由兩個唯讀子代理分別對照規範與規格，未改檔、已結束；發現由主代理核對並修正：載入新影片期間不能開始分析，結果頁選到過大或多個檔案時保留結果，重播暫停後續播仍停在終點，剛重播就逐幀從重播起點起算，伺服器自行中止顯示分析未完成並確認清理，清理無法確認時告知，短暫連線失敗會重試，截圖改為原始解析度，錯誤保留原始原因，列舉值、文字與顏色各集中一處
- 工作區：main;head=7b60ffb;working_tree=modified;code=5d71f4f47b58;python=3.11.9;av=15.1.0;ffmpeg=9.1
- 關卡結果：{"baseline":"main;head=7b60ffb;working_tree=modified;code=5d71f4f47b58;python=3.11.9;av=15.1.0;ffmpeg=9.1","config":"a5b6bcd49d18de55154b0b686d50c4c929d49a0673cae3633f6a9facced1d9f6","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-22T09:34:57.417545+00:00"}
- 驗證：紅燈 `node --test` 逐檔執行：首批純邏輯測試約 61 項以空殼模組執行，另有第一個影格、起始偏移、上傳上限各 1 項；審查修正的邏輯層 17 項（`labels` 1、`ndjson` 6、`player` 2、`session` 8）與頁面層 10 項（`app` 8、`snapshots` 1、`charts` 1）皆為行為缺少或錯誤；`controls`、`results` 與其餘頁面層測試為補強既有行為，加入時即通過，未經紅燈；`app` 測試另有 1 項因替身未回應中止訊號而失敗，修正替身後才通過，不計入紅燈；綠燈 完整 pytest 368 項（265 秒）、node test 199 項、提供端契約 26 項通過，Ruff、Ruff format、Biome 通過；桌面 Chrome 159.0.8154.112 與 Edge 159.0.4402.72 以無視窗模式各 87 項通過，含真實 RAFT 分析與各時點取消，另於 Chrome 確認分析中伺服器消失時約 2 秒顯示分析未完成與無法確認清理；修正前一輪驗證的取消流程曾在兩個瀏覽器逾時，本輪未重現，因同時更換驗證腳本與伺服器，未能確定原因
- 已知限制：起始時間不為零的影片，最後幾幀可能無法定位，畫面標示無法確認；上傳沒有百分比；重新整理後伺服器清理期間可能短暫顯示忙碌；瀏覽器驗證為自動操作，實際滑鼠與系統選檔視窗、CUDA、macOS、Linux 未實測
- 人工決定：無
- 驗收依據：P07-AC01～P07-AC08 自動驗證證據已保存；人工簽收仍未確認
- 人工步驟：執行 `python app.py`，開啟 `http://127.0.0.1:8765`，依 `tests/manual/frontend_checklist.md` 第 1～6 節在桌面版 Chrome 與 Edge 操作；結束時在伺服器視窗按 Ctrl+C
- 交接：變更全部未提交；等待使用者人工驗收 P07，未取得確認前不得標已完成或開啟 P08

## W0038 P07 人工驗收通過

- 時間與工作者：2026-12-22T17:35+08:00，Claude Code（人工驗收登記）
- 任務與狀態：P07-T01～P07-T05 已全部完成；P07-AC01～P07-AC08 已人工驗收通過；P07 由待驗收改為已完成
- 開工確認：P07 沿用 W0036 的開工授權與 W0037 的修正授權；本次人工決定不包含 P08 開工授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P06、P07、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-002
- 變更與原因：依使用者明確回覆「已驗收」登記簽收；CR-002 仍有 P09 部分未實作，維持已核准；無程式變更
- 工作區：main;head=7b60ffb;working_tree=modified;code=5d71f4f47b58
- 驗證：程式、測試、設定與契約檔雜湊與 W0037 相同；品質關卡沿用 W0037，本次僅文件變更，未重跑專案檢查；文件同步與一致性檢查
- 人工決定：通過
- 驗收依據：使用者於 2026-12-22 明確回覆「已驗收，幫我commit和push」；回覆未附各步驟的操作結果、瀏覽器或作業系統資訊，W0037 所列未實測項目仍為未實測
- 交接：P07 已人工簽收完成；使用者同時授權提交並推送 P07 變更；P08 仍為待開始，未取得開工授權不得實作

## W0039 P08 開始實作小規模評估器

- 時間與工作者：2026-12-22T23:07:54+0800，Copilot（P08 實作工作階段）
- 開工確認：P08 使用者明確回覆「P08已授權，開工吧」，核准 P08-T01～P08-T03 及 P08-AC01～P08-AC03 工作範圍
- 任務與狀態：P08 由待開始改為進行中；目前進行 P08-T01 撰寫配對與指標計算的失敗測試
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：依使用者明確授權登記開工；工作區基準為 main、HEAD 8e1410e、git status 無差異；尚未修改程式
- 工作區：main;head=8e1410e;working_tree=clean
- 驗證：開工前已核對 STATUS、P08、RULES、SPEC 與最近 W；尚未執行 P08 品質關卡或測試
- 人工決定：無
- 驗收依據：P08-AC01～P08-AC03 尚未執行
- 交接：下一步先新增 `tests/experiments/test_evaluate.py`，驗證配對、P／R／F1、N/A、失敗清單與耗時排除，再實作評估器

## W0040 P08 評估器核心完成並記錄環境阻塞

- 時間與工作者：2026-12-22T23:07:54+0800，Copilot（P08 實作工作階段）
- 開工確認：沿用 W0039 的 P08-T01～P08-T03 與 P08-AC01～P08-AC03 開工授權；本筆未取得新階段或規則授權
- 任務與狀態：P08-T01 完成核心實作；目前停在 P08-T02 因資料與本機工具阻塞轉為已阻塞
- 規格確認：V1 沿用，需求與驗收條件未變更
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：新增 `experiments/evaluate.py`，涵蓋配對、P／R／F1、N/A、失敗清單、批次 JSON／CSV 報表與共用分析核心呼叫；新增 `tests/experiments/test_evaluate.py`；修正批次 FP／FN 計數；未變更 `config.py` 的門檻
- 工作區：main；HEAD 8e1410e；working_tree=modified；新增未提交檔案 `experiments/evaluate.py`、`tests/experiments/test_evaluate.py`；既有文件變更保留
- 驗證：P08窄測試 6/6 通過；Ruff lint／format 通過；experiments 目錄除一項 FFmpeg 環境失敗外共 86 項通過；目前 PATH 無 `ffmpeg/ffprobe`，工作區無 `datasets/`；`.venv` 已安裝固定測試套件及 PyTorch／TorchVision 2.7.1／0.22.1
- 人工決定：無；未人工簽收
- 驗收依據：P08-AC01、P08-AC02、P08-AC03 均未取得實際資料集與實測證據
- 交接：解除阻塞需取得授權原始影片並安裝 FFmpeg／ffprobe；補跑調參組與測試組，再固定門檻、產生報表、送驗

## W0041 P08 調參與迷你測試完成

- 時間與工作者：2026-12-22，Copilot（P08 實作工作階段）
- 開工確認：沿用 W0039 的 P08-T01～P08-T03 與 P08-AC01～P08-AC03 開工授權；未取得規格變更或額外開工授權
- 任務與狀態：P08-T02／P08-T03 核心完成；P08-AC01／P08-AC02 通過；P08-AC03 完整規格實測仍未完成
- 規格確認：V1 沿用，需求與驗收條件未變更
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：評估器新增六條管線候選、調參選定介面與固定測試管線；門檻固化為 diff 0.25、SSIM loss 0.004、Farneback 0.015、RAFT 0.04；迷你合成調參選定 main_a
- 工作區：main；existing modifications retained；新增未提交資料集與報表於工作區暫存目標
- 驗證：P08窄測試與偵測回歧 53/53 通過；Ruff lint／format 通過；迷你調參／測試 JSON／CSV 已產生；兩次迷你測試報表遞迴移除所有耗時／FPS 欄位後逐欄相同；完整約 5／5來源實測未完成
- 人工決定：無；未人工簽收
- 驗收依據：P08-AC01、P08-AC02 有合成自動證據；P08-AC03 未取得完整來源與人工檢視證據
- 交接：補跑完整調參／測試組、檢視誤報漏判案例、取得授權原始影片與人工驗收後才可送階段完成

## W0042 P08 品質關卡全通過並修正消費端入口

- 時間與工作者：2026-12-23，Copilot（P08 品質與交接工作階段）
- 開工確認：沿用 W0039 的 P08-T01～P08-T03 與 P08-AC01～P08-AC03；未取得 P08 完成或人工驗收授權
- 任務與狀態：P08-T03 等待完整規格實測與人工檢視；品質關卡已通過
- 規格確認：V1 沒有需求變更
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：修正 docs/ai/quality.json 的 CT-001 消費端入口，使用明確 13 個 JS 測試檔，避免 Node 24 對目錄參數的模組載入錯誤
- 工作區：main；既有未提交修改保留；P08 評估與報表檔案未提交
- 驗證：Ruff lint、Ruff format、Biome、377 pytest、199 Node 消費端、26 CT-001 提供端全部退出碼 0；完整合成 5／5 調參批次約 5 分鐘停止且未產生報表；完整 P08-AC03 未完成
- 人工決定：無；未人工簽收
- 驗收依據：P08-AC01、P08-AC02 已有自動證據；P08-AC03 的完整來源、報表檢視與人工驗收仍未完成
- 交接：取得授權原始來源或可接受的完整合成 5／5資料集、完成調參與測試報表、檢視案例後送人工驗收

## W0043 P08 報表缺漏欄位補齊並記錄完整批次停止

- 時間與工作者：2026-12-23，Copilot（P08 報表與交接工作階段）
- 開工確認：沿用 W0039 的 P08-T01～P08-T03 與 P08-AC01～P08-AC03；未取得 P08 完成或人工驗收授權
- 任務與狀態：P08-T03 等待完整規格實測與人工檢視；報表缺漏欄位已補齊
- 規格確認：V1 沒有需求變更
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：evaluate.py 新增刪幀 MAE、凍結起迄誤差、凍結 IoU、證據不足區間數、正常影片誤報比例與按修改長度彙總
- 工作區：main；既有未提交修改保留；評估與報表檔案未提交
- 驗證：P08窄測試 10/10 通過；Ruff lint／format 通過；完整合成 5／5調參批次約 10 分鐘仍未產生報表，已送終止訊號
- 人工決定：無；未人工簽收
- 驗收依據：P08-AC01、P08-AC02 已有自動證據；P08-AC03 完整來源、報表檢視與人工驗收仍未完成
- 交接：取得授權原始來源或可接受的完整合成 5／5資料集後重跑調參與測試、檢視案例並送驗

## W0044 P08 重寫評估器計分並撤回無效門檻

- 時間與工作者：2026-12-23T08:56+08:00，Claude Code（P08 接續工作階段）
- 開工確認：沿用 W0039 的 P08-T01～P08-T03 與 P08-AC01～P08-AC03；使用者於 2026-12-23 回覆「接續 P08 分支」
- 任務與狀態：P08 維持已阻塞；P08-T01 完成；P08-T02、P08-T03 由完成改為重開；P08-AC01、P08-AC02 以新證據重驗通過；P08-AC03 未測
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P05、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：接續時先查完整調參過久的原因，同時發現計分錯誤。原因：640×360、300 幀影片在本機 CPU 需 182 秒，其中 RAFT 170 秒，35 部約需 1.8 小時，先前 5～10 分鐘即停止且沒有進度輸出。計分錯誤：六條管線都取 Farneback 的刪幀結果，RAFT 命中記為 0；`diff` 與 `ssim` 設定相同；凍結 IoU 0.30 仍算配對；配對結果隨預測順序改變；沒有誤報與漏判清單。重寫 `experiments/evaluate.py`，新增 `scoring.py`、`pipelines.py`、`measurement.py`，`detectors/events.py` 新增 `find_spike_frames`；`config.py` 四個 `min_delta` 還原為 0.3、0.005、0.02、0.05；`docs/ai/quality.json` 的 Node 測試由固定 13 檔改為 `tests/js/*.test.js`，避免漏跑日後新增的測試；README 補調參指令
- 工作區：feat/p08-evaluation;head=3683816;working_tree=modified
- 關卡結果：未執行 `quality.py`；同一份程式的各項必要檢查分開平行執行，全部結束碼 0
- 驗證：紅燈 新測試對空殼模組 49 項因行為缺少或結果錯誤而失敗、4 項通過；綠燈 pytest 421 項（tests/api 與 tests/contracts 105、tests/detectors 176、其餘 140）、node test 199 項通過，Ruff、Ruff format、Biome 通過；合成資料 4 個來源（調參 2、測試 2）28 部以真實 RAFT 完整跑完，無失敗；以存檔重跑調參 25 秒，五個報表檔逐位元相同
- 已知限制：合成資料的指標只證明流程可跑，不代表偵測準確率，選出的門檻未採用；兩組同時執行，該次耗時不可作為效能數據；多程序平行只快約 2～3 成且會使耗時失真，未採用
- 人工決定：無；未人工簽收
- 驗收依據：P08-AC01、P08-AC02 有自動測試證據；P08-AC03 缺實際影片
- 交接：變更全部未提交；取得自有或已授權影片後產生資料集、跑調參組、寫入門檻、跑測試組、檢視 `cases.csv`，再執行 `quality.py` 送驗

## W0045 P08 新增組長操作清單並更正平行效益

- 時間與工作者：2026-12-23T09:35+08:00，Claude Code（P08 接續工作階段）
- 開工確認：沿用 W0039 的 P08 開工授權；使用者要求把需要親自做的事寫入文件
- 任務與狀態：P08 維持已阻塞，任務與驗收核取項不變；P09 維持待開始、未授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無新增案件
- 變更與原因：新增 `tests/manual/evaluation_checklist.md`；README 加入連結並更正「評估尚未實作」的過期說明；更正 W0044「多程序平行只快約 2～3 成」：該數字以 640×360 量測，但程式會先縮到長邊 320 才分析
- 工作區：feat/p08-evaluation;head=3683816;working_tree=modified
- 驗證：本機 CPU 以 320×180 重測 RAFT：單一程序兩次為每秒 4.42 與 2.58 對，兩個程序合計 7.67 對，三個程序合計 6.72 對，單次短測、波動大；只改文件，程式未變，未重跑品質檢查；文件同步檢查通過
- 人工決定：無；使用者詢問 P09 能否先做，尚未要求調整階段順序
- 驗收依據：P08-AC03 仍缺實際影片
- 交接：變更全部未提交；PC 實測前須先取得授權提交並推送 `feat/p08-evaluation`；清單中的 CUDA 安裝步驟尚未在 RTX 5060 Ti 實測

## W0046 P08 依 CR-004 提前處理依賴漏洞與授權

- 時間與工作者：2026-12-23T09:57+08:00，Claude Code（P08 依賴稽核工作階段）
- 開工確認：P08 沿用 W0039；使用者於 2026-12-23 看過掃描結果、順序與剩餘工作後回覆「提前做 T03」，核准 CR-004 並在新分支執行
- 任務與狀態：P08 維持已阻塞（缺實際影片）；新增並進行 P08-T04；P09 維持待開始、未授權
- 規格確認：V1 沿用；依 CR-004 新增 P08-T04、P08-AC04、P08-AC05，並修訂 P09-T03
- 影響階段：P01、P06、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-004
- 變更與原因：建立 CR-004；Flask 升級至 3.1.3；新增 `requirements-torch.txt`、`tests/test_requirements.py`；補寫 `THIRD_PARTY_NOTICES`。程式變更先於本筆紀錄數分鐘開始
- 工作區：chore/p08-dependency-audit;head=fac1fa2;working_tree=modified
- 驗證：完整品質關卡執行中，結果記於下一筆；`feat/p08-evaluation` 已合併至 `main`（fac1fa2），合併前沒有完整品質關卡的紀錄，由本次關卡補驗
- 人工決定：核准提前執行，不等於階段驗收
- 驗收依據：P08-AC04 尚未完成
- 交接：變更全部未提交；完成關卡後記錄結論

## W0047 P08 完成依賴漏洞與授權處理

- 時間與工作者：2026-12-23T10:08+08:00，Claude Code（P08 依賴稽核工作階段）
- 開工確認：P08 沿用 W0046 核准的 CR-004 範圍
- 任務與狀態：P08-T04 完成，P08-AC04、P08-AC05 有證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用，需求正文不變
- 影響階段：P01、P06、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-004
- 變更與原因：Flask 升至 3.1.3；新增 `requirements-torch.txt` 供稽核，因 PyTorch 不在 `requirements.txt`，原指令會漏掉其 9 項漏洞；`THIRD_PARTY_NOTICES` 補上 RAFT 權重、25 個執行依賴與訓練資料的研究用途限制；README、AGENTS.md 更新稽核指令與過期說明；操作清單改用 `main` 安裝；處理結論寫入 SPEC N08
- 工作區：chore/p08-dependency-audit;head=fac1fa2;working_tree=modified
- 關卡結果：{"baseline":"chore/p08-dependency-audit;head=fac1fa2;working_tree=modified;python=3.11.9;flask=3.1.3;torch=2.7.1+cpu;av=15.1.0;ffmpeg=9.1","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T02:07:31.530884+00:00"}
- 驗證：完整品質關卡六項結束碼 0：pytest 422 項（484 秒）、提供端契約 26 項，消費端、Ruff、Ruff format、Biome 通過；升級後三次 `pip-audit` 只剩已說明的 PyTorch 9 項、Pillow 1 項、pytest 1 項；關卡執行期間曾修改 README，事後重跑讀取 README 的測試通過
- 已知限制：間接依賴未固定版本，重新安裝可能取得不同版本，交付前由 P09-T03 複查；`pip-audit` 對 PyTorch 以公開版號 2.7.1 查詢，不含 CUDA 函式庫；授權清單依套件自附資料與官方頁面整理，不是法律意見
- 人工決定：無；未人工簽收
- 驗收依據：P08-AC04、P08-AC05 自動驗證證據已保存；人工驗收隨 P08 一併進行
- 交接：變更全部未提交；下一步為實際影片的調參；寫入門檻後須重跑品質關卡再送驗

## W0048 P08 依 CR-005 補上凍結的單特徵對照

- 時間與工作者：2026-12-23T11:07+08:00，Claude Code（P08 健檢整合工作階段）
- 開工確認：P08 沿用 W0039；說明研究問題二的缺口、影響與替代方案後，使用者於 2026-12-23 回覆「補做」，核准 CR-005
- 任務與狀態：P08-T05 完成，P08-AC06 有自動測試證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用；依 CR-005 修訂 R09 的比較清單，新增 P08-T05、P08-AC06
- 影響階段：P05、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-005
- 變更與原因：`detectors/events.py` 新增 `LowChangeLimits` 與 `find_freezes`，低變化條件可替換，活動檢查不變；`experiments/pipelines.py` 新增 `freeze_diff`、`freeze_ssim` 與各自的調參；`experiments/evaluate.py` 在報表與 `tuning.json` 列出兩者；補測試並更新操作清單。另整合兩份 AI 健檢與一份覆核意見於 `docs/project-review-2026-12-23.md`，其餘建議未核准
- 工作區：feat/p08-freeze-baselines;head=277247a;working_tree=modified
- 驗證：測試先行，先建立不判定的空殼，`pytest tests/experiments/test_pipelines.py tests/experiments/test_evaluate.py` 為 11 項不符預期、31 項通過；實作後完整 Python 測試分四批平行執行，共 432 項通過（含提供端契約 26 項）；Node 199 項、Ruff、Ruff format、Biome 通過；實際編碼的合成影片中，三組都檢出凍結片段，正常片沒有誤報。沒有使用 `quality.py` 執行，因此沒有關卡結果
- 已知限制：沒有實拍影片，三組的優劣尚無數據；調參組試驗由 121 筆增為 131 筆
- 人工決定：核准 CR-005；未人工簽收
- 驗收依據：P08-AC06 自動測試證據已保存；人工驗收隨 P08 一併進行
- 交接：變更全部未提交，含新檔 `docs/ai/changes/CR-005.md` 與 `docs/project-review-2026-12-23.md`；合併前須以 `quality.py` 重跑完整關卡

## W0049 P08 調參前修正與過期文件更正

- 時間與工作者：2026-12-23T11:57+08:00，Claude Code（P08 健檢整合工作階段）
- 開工確認：P08 沿用 W0039；使用者於 2026-12-23 回覆「修必要 1～5 和文件錯字」及「必要8 幫我修改」
- 任務與狀態：P08-T06 完成，P08-AC07、P08-AC08 有自動測試證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用；需求正文不變，屬既有 R02、R09、N06 的缺陷修正
- 影響階段：P01、P02、P05、P07、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-005
- 變更與原因：`detectors/flow.py` 與 `analyzer.py` 讓顯示卡載入或推論出錯時都改用 CPU 並警告；`detectors/video.py` 公開 `analysis_size`；新增 `experiments/environment.py`，`measurement.py`、`evaluate.py`、`pipelines.py` 記錄顯示卡、套件與 Git 版本，依硬體分組耗時，標示調參樣本不足並顯示進度；更正 `AGENTS.md` 指令表、`SPEC.md` 現況與追溯列、README、兩份人工操作清單及 `docs/project-review-2026-12-23.md`
- 工作區：feat/p08-freeze-baselines;head=277247a;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 關卡結果：{"baseline":"feat/p08-freeze-baselines;head=277247a;working_tree=modified;python=3.11.9;torch=2.7.1+cpu","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T03:57:14.002535+00:00"}
- 驗證：測試先行，修正前新測試共 23 項不符預期；修正後 `quality.py` 六項檢查通過：Python 454 項、Node 199 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome；另以 640×360 合成影片加一個損壞檔執行調參組，報表顯示 320x180、標示缺少刪幀樣本與 1 部失敗
- 已知限制：顯示卡行為以替身測試，沒有真實 NVIDIA 證據，由組長在 RTX 5060 Ti 16 GB 試跑；沒有實拍影片
- 人工決定：核准修正必要 1～5、8；必要 6 由使用者之後執行；未人工簽收
- 驗收依據：P08-AC07、P08-AC08 自動測試證據已保存；人工驗收隨 P08 一併進行
- 交接：W0048 與 W0049 的變更全部未提交；評估電腦要等合併後才能從 `main` 取得修正

## W0050 P08 修正檢查報告的非必要項目

- 時間與工作者：2026-12-23T13:33+08:00，Claude Code（P08 非必要項目工作階段）
- 開工確認：P08 沿用 W0039；使用者於 2026-12-23 看過逐項分析後回覆「短時間內是不會跑P08、P09，所以我打算能修正的都先修正」
- 任務與狀態：P08-T07 完成，P08-AC09、P08-AC10、P08-AC11 有自動測試證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用；需求正文與判定規則不變
- 影響階段：P02、P05、P06、P07、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`experiments/evaluate.py` 核對標註幀數，並以 `--tuning` 核對門檻與資料集；`detectors/events.py` 整批計算局部門檻並新增有效接點證據，`experiments/pipelines.py` 調參凍結時不再重算刪幀基準；`scripts/benchmark_flow.py` 改用正式影格；`static/js/` 的 `player.js`、`session.js`、`api.js`、`ndjson.js`、`labels.js` 修正影格核對、取消結果、請求逾時、門檻格式與證據名稱；更新 README、`tests/manual/evaluation_checklist.md` 與 `docs/project-review-2026-12-23.md`。非必要 5 評估後不改，會讓 CPU 光流耗時失真；4、7、8、16、17 不改，理由見檢查報告
- 工作區：fix/p08-optional-review-items;head=68ce107;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 關卡結果：{"baseline":"fix/p08-optional-review-items;head=68ce107;working_tree=modified;python=3.11.9;torch=2.7.1+cpu","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T05:33:09.341900+00:00"}
- 驗證：測試先行，修正前評估器與事件判定 12 項、前端 10 項、量測工具 1 項不符預期；播放器測試後來改寫，對照修正前的 `player.js` 有 2 項不符；修正後 `quality.py` 六項檢查通過，另分五批執行 Python 測試共 466 項、Node 212 項通過；局部門檻以 400 組隨機資料與舊版比較，逐位元相同，449 組接點的計算由約 10 毫秒降為約 0.3 毫秒；內建 Chromium 中，播放後暫停的核對結果與修正前相當
- 已知限制：正式版 Chrome、Edge 未測；播放後數十毫秒內就暫停時，修正前後都偶爾顯示無法確認；幀數相同的影片互換仍無法察覺；沒有實拍影片與真實 NVIDIA 證據
- 人工決定：核准修正可修正的非必要項目；未人工簽收
- 驗收依據：P08-AC09、P08-AC10、P08-AC11 自動測試證據已保存；人工驗收隨 P08 一併進行
- 交接：W0049 的變更已合併至 `main`（68ce107）；本次變更全部未提交，位於 `fix/p08-optional-review-items`，提交、推送與合併須分別取得授權

## W0051 P08 記錄展示、影片來源與交付方式的決定

- 時間與工作者：2026-12-23T13:51+08:00，Claude Code（P08 非必要項目工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 逐項回覆待決問題
- 任務與狀態：P08 維持已阻塞，影片尚未到位；任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`SPEC.md` 新增 D16～D18 並更新待決問題；`tests/manual/evaluation_checklist.md` 填入決定，補上影片授權的選擇條件；`docs/project-review-2026-12-23.md` 更新組長事項
- 工作區：fix/p08-optional-review-items;head=68ce107;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 驗證：只改文件，品質關卡沿用 W0050；以 pip 試算確認 `requirements.txt` 各套件有 Apple 晶片可用的 Python 3.11 版本，PyTorch 官方索引也有 2.7.1 與 TorchVision 0.22.1 的對應版本；尚未在 MacBook 實際安裝
- 已知限制：MacBook 的分析速度沒有實測；影片授權須由組長逐部確認
- 人工決定：評估用 RTX 5060 Ti；展示用 MacBook Pro M3 Pro；P08、P09 預定 12/23～12/24 開始；影片從網路下載；實測 Windows 與 macOS；專案放 GitHub，測試影片放公開的 Google 雲端
- 驗收依據：無新增
- 交接：開始日期是時程，不是 P09 開工授權，P09 仍須等 P08 驗收通過；W0050 與本次變更全部未提交

## W0052 P08 更新評估影片來源與公開範圍

- 時間與工作者：2026-12-23T14:23+08:00，Claude Code（P08 非必要項目工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 看過條款說明後回覆「就這樣安排」
- 任務與狀態：P08 維持已阻塞，影片尚未到位；任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：修訂 `SPEC.md` 的 D17、D18 與 `tests/manual/evaluation_checklist.md`；評估用 Pexels 影片且不公開，公開雲端只放自錄影片的各版本，因 Pexels 條款禁止單獨散布影片
- 工作區：fix/p08-optional-review-items;head=68ce107;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 驗證：只改文件，品質關卡沿用 W0050；以一部 90 幀的合成短片實際執行產生器，產生正常、刪幀、凍結共 6 部，驗證失敗 0 部，凍結 60 幀因影片太短而未產生
- 已知限制：條款為 2026-12-23 讀取的版本，非法律意見；自錄與 Pexels 影片都尚未取得
- 人工決定：採用上述影片安排；計畫書 §7.2 的兩項比較尚未決定補做或縮減
- 驗收依據：無新增
- 交接：W0050、W0051 與本次變更全部未提交

## W0053 P08 修正程式審查的發現

- 時間與工作者：2026-12-23T14:45+08:00，Claude Code（P08 非必要項目工作階段）
- 開工確認：P08 沿用 W0039；使用者於 2026-12-23 看過規範與規格兩份審查的 13 項發現後回覆「全部修復」
- 任務與狀態：P08-T08 完成，P08-AC12 新增並通過，P08-AC09～P08-AC11 更新證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用；需求正文與判定規則不變
- 影響階段：P02、P04、P05、P07、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`static/js/player.js` 離開已核對的影格後重新核對，回報中斷時位置改依播放時間；`experiments/` 的產生器記錄影片 `sha256`，評估前核對內容並取代只比幀數，雜湊共用新檔 `files.py`；`pipelines.py` 調參重用局部門檻與凍結邊界，不再重跑完整偵測；`detectors/events.py` 的活動條件集中在一處；`tests/detectors/test_flow.py` 拆成兩個案例；文件補上 R02、N06 追溯、前端時限說明與過期的影片期限
- 工作區：fix/p08-optional-review-items;head=68ce107;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 關卡結果：{"baseline":"fix/p08-optional-review-items;head=68ce107;working_tree=modified;python=3.11.9;torch=2.7.1+cpu","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T06:45:02.693443+00:00"}
- 驗證：紅燈指令 `node --test tests/js/player.test.js`（3 項不符預期）、`python -m pytest tests/experiments/test_pipelines.py tests/experiments/test_evaluate.py tests/experiments/test_generate.py::test_annotations_identify_the_content_of_each_video`（3 項不符預期）；綠燈為相同指令全數通過，`quality.py` 六項檢查通過。500 組隨機資料的偵測結果與 131 筆調參試驗和修改前完全相同，12 部合成資料的調參由 0.84 秒降為 0.16 秒；內建 Chromium 顯示面板時，新舊播放器各 24 次操作都有影格回報並標示相符
- 補記 W0050 的紅燈指令：`python -m pytest tests/detectors/test_events.py tests/experiments/test_evaluate.py`（12 項）、`node --test tests/js/*.test.js`（10 項）、`python -m pytest tests/detectors/test_flow.py`（1 項）；結果見 W0050
- 已知限制：正式版 Chrome、Edge 未測；瀏覽器面板隱藏時影格回報會中斷，此時顯示無法確認；W0050 之前產生的資料集沒有 `sha256`，須重新產生；沒有實拍影片與真實 NVIDIA 證據
- 人工決定：核准修正全部審查發現；計畫書 §7.2 的兩項比較尚未決定；未人工簽收
- 驗收依據：P08-AC09～P08-AC12 自動測試證據已保存；人工驗收隨 P08 一併進行
- 交接：W0050～W0053 的變更全部未提交，位於 `fix/p08-optional-review-items`，含新檔 `experiments/files.py`；提交、推送與合併須分別取得授權

## W0054 P08 依 CR-006 補上計畫書 §7.2 的兩項補充比較

- 時間與工作者：2026-12-23T15:13+08:00，Claude Code（P08 補充比較工作階段）
- 開工確認：P08 沿用 W0039；使用者於 2026-12-23 要求「開分支補做：未抑制凍結邊界的刪幀結果、凍結至少 0.5 秒」，核准 CR-006
- 任務與狀態：P08-T09 完成，P08-AC13、P08-AC14 有自動測試證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用；依 CR-006 修訂 R09 的比較清單，新增 P08-T09、P08-AC13、P08-AC14
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-006
- 變更與原因：`experiments/pipelines.py` 新增 `Condition` 與兩種補充結果，沿用選定的門檻；`experiments/evaluate.py` 在三份報表分開列出並改格式版本為 3；補測試、更新操作清單與檢查報告；`detectors/` 沒有修改，產品判定與已存的特徵不變
- 工作區：feat/p08-plan-comparisons;head=ad1c6a6;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 關卡結果：{"baseline":"feat/p08-plan-comparisons;head=ad1c6a6;working_tree=modified;python=3.11.9;torch=2.7.1+cpu","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T07:13:46.524179+00:00"}
- 驗證：測試先行，先建立沒有結果的空殼，`python -m pytest tests/experiments/test_pipelines.py tests/experiments/test_evaluate.py -m "not real_raft"` 為 14 項不符預期、64 項通過；實作後相同指令 78 項通過，其中一個既有案例因 `cases.csv` 新增條件而改為只看主結果。300 組隨機資料的主結果、25 部的調參試驗與選定門檻和修改前逐位元相同。以一部 100 幀的合成短片產生 7 部並執行評估器：未抑制時多出的誤報落在凍結恢復點附近，三種長度的凍結都保留在 0.5 秒的結果。`quality.py` 第一次在 Biome 失敗：8 個沒有改過的 JS 檔在本機副本是 CRLF（版本庫為 LF，由 Git for Windows 的 `core.autocrlf=true` 轉換），還原為與版本庫逐位元相同的 LF 後重跑，六項檢查通過
- 已知限制：沒有實拍影片，兩項比較的實際差異尚無數據；30 FPS 的 15 幀凍結剛好 0.5 秒，少偵測一幀就會被排除；沒有真實 NVIDIA 證據；專案沒有 `.gitattributes`，Windows 上切換或合併分支後，JS 檔可能再變成 CRLF 而讓 Biome 失敗
- 人工決定：核准補做兩項比較；未人工簽收
- 驗收依據：P08-AC13、P08-AC14 自動測試證據已保存；人工驗收隨 P08 一併進行
- 交接：W0050～W0053 的變更已合併至 `main`（ad1c6a6）；本次變更全部未提交，位於 `feat/p08-plan-comparisons`，含新檔 `docs/ai/changes/CR-006.md`；提交、推送與合併須分別取得授權

## W0055 P08 修正補充比較的審查發現

- 時間與工作者：2026-12-23T15:36+08:00，Claude Code（P08 補充比較工作階段）
- 開工確認：P08 沿用 W0039；使用者於 2026-12-23 看過規範與規格兩份審查後回覆「全部修正」
- 任務與狀態：P08-T10 完成，P08-AC13、P08-AC14 更新證據；P08 維持已阻塞（P08-T02、P08-T03、P08-AC03 缺實際影片）
- 規格確認：V1 沿用；需求正文與產品判定不變
- 影響階段：P05、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-005、CR-006
- 變更與原因：`detectors/events.py` 抽出 `build_deletion_baselines`，正式偵測與未抑制結果共用，避免日後做法不同；`experiments/pipelines.py` 的偵測結果改以條件為鍵的單一對照表；`experiments/evaluate.py` 每種條件只組一次報表，輸出改依條件列舉而非顯示名稱；測試補上時間戳容許誤差與每項選定門檻，移除防禦式取值；文件修正 `SPEC.md` 的矛盾、名詞表、CR-005 與 CR-006 的成本欄、檢查報告的過期步驟與操作清單的 Recall 說明，並更正 P08-AC14 證據（W0054 的真實編碼影片只有 30 FPS）
- 工作區：feat/p08-plan-comparisons;head=ad1c6a6;working_tree=modified;python=3.11.9;torch=2.7.1+cpu
- 驗證失效：W0054 關卡結果因修改 `detectors/events.py` 與 `experiments/` 而失效
- 驗證：以刻意改錯確認新測試有效：把容許誤差改為 1e-9、把主規則的 SSIM 或 Farneback 門檻固定為初始值，修改前的測試都抓不到，現在各有 1 項不符預期。500 組隨機資料的完整偵測輸出、300 組的主結果、25 部的調參試驗與選定門檻都和 `ad1c6a6` 相同；3 個來源（兩個 30 FPS、一個 60 FPS）21 部真實編碼合成影片的三份報表與重構前逐位元相同，60 FPS 的 15 幀凍結只在 0.5 秒的結果漏判。全部檢查分批平行執行：Python 494 項（含提供端契約 26 項）、Node 217 項、Ruff、Ruff format、Biome 通過。沒有使用 `quality.py` 執行，因此沒有關卡結果
- 已知限制：沒有實拍影片與真實 NVIDIA 證據；`quality.py` 每項檢查上限 900 秒，W0054 的 pytest 用了 861 秒，可能逾時；專案沒有 `.gitattributes`，Windows 上 JS 檔可能再變成 CRLF 而讓 Biome 失敗
- 人工決定：核准修正全部審查發現；未人工簽收
- 驗收依據：P08-AC13、P08-AC14 自動測試證據已保存；人工驗收隨 P08 一併進行
- 交接：W0054 與本次變更全部未提交，位於 `feat/p08-plan-comparisons`，含新檔 `docs/ai/changes/CR-006.md`；合併前須以 `quality.py` 重跑完整關卡；提交、推送與合併須分別取得授權

## W0056 P08 重跑品質關卡並提交

- 時間與工作者：2026-12-23T15:47+08:00，Claude Code（P08 補充比較工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 回覆「重跑品質關卡，通過後提交」
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：只更新關卡結果與文件；程式與 W0055 相同
- 工作區：feat/p08-plan-comparisons;head=ad1c6a6;working_tree=modified;python=3.11.9;torch=2.7.1+cpu;OMP_NUM_THREADS=2
- 關卡結果：{"baseline":"feat/p08-plan-comparisons;head=ad1c6a6;working_tree=modified;python=3.11.9;torch=2.7.1+cpu;OMP_NUM_THREADS=2","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T07:47:05.347998+00:00"}
- 驗證：`quality.py` 六項檢查通過：Python 494 項（340.63 秒）、Node 217 項、提供端契約 26 項、Ruff、Ruff format、Biome；執行前設定環境變數 `OMP_NUM_THREADS=2`
- 已知限制：沒有實拍影片與真實 NVIDIA 證據；專案沒有 `.gitattributes`，Windows 上 JS 檔可能再變成 CRLF 而讓 Biome 失敗
- 人工決定：授權提交；未授權推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：W0054～W0056 的變更提交於 `feat/p08-plan-comparisons`；推送與合併須分別取得授權

## W0057 P08 合併補充比較至 main

- 時間與工作者：2026-12-23T15:48+08:00，Claude Code（P08 補充比較工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 要求提交、推送、合併到 `main` 後刪除分支
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：只更新交接文件；程式與 W0056 相同（db7e36f）
- 工作區：feat/p08-plan-comparisons;head=db7e36f
- 驗證：只改文件，程式的品質關卡沿用 W0056；文件一致性檢查通過
- 已知限制：沒有實拍影片與真實 NVIDIA 證據
- 人工決定：授權提交、推送、合併至 `main` 與刪除 `feat/p08-plan-comparisons`；未人工簽收
- 驗收依據：無新增
- 交接：W0054～W0057 隨快轉合併進入 `main`；下一步是準備影片並依 `tests/manual/evaluation_checklist.md` 跑調參組

## W0058 P08 操作清單補上場景、解析度與分組檢查

- 時間與工作者：2026-12-23T16:21+08:00，Claude Code（P08 健檢工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 看過三項內容後回覆「好」
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`tests/manual/evaluation_checklist.md` 第 2 節補上自然靜止、緩慢移動兩種場景各 3 部以上與建議使用 1080p，第 4 節補上調參前確認兩組都有這兩種場景；`docs/project-review-2026-12-23.md` 已有場景規劃，但清單沒有寫到
- 工作區：main;head=703826a;working_tree=modified
- 驗證：只改文件，程式的品質關卡沿用 W0056；開發機以 100 幀合成影片實測產生 7 個版本，1080p 需 18 秒、4K 需 68 秒；文件一致性檢查通過
- 已知限制：沒有實拍影片與真實 NVIDIA 證據
- 人工決定：核准修改操作清單並同步工作紀錄與進度文件；未授權提交、推送；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交，評估用電腦要在提交並推送後更新 `main` 才看得到；下一步是準備影片並依 `tests/manual/evaluation_checklist.md` 跑調參組

## W0059 P08 提交並推送操作清單的補充

- 時間與工作者：2026-12-23T16:25+08:00，Claude Code（P08 健檢工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 要求 commit 與 push
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：只更新交接文件；操作清單內容與 W0058 相同
- 工作區：docs/p08-evaluation-checklist;head=703826a;working_tree=modified
- 驗證：只改文件，程式的品質關卡沿用 W0056；文件一致性檢查通過
- 已知限制：沒有實拍影片與真實 NVIDIA 證據
- 人工決定：授權提交與推送；未授權合併至 `main`；未人工簽收
- 驗收依據：無新增
- 交接：W0058、W0059 位於 `docs/p08-evaluation-checklist`；合併至 `main` 須另行授權，合併後評估用電腦更新 `main` 即可取得新版清單

## W0060 P08 合併操作清單的補充至 main

- 時間與工作者：2026-12-23T16:33+08:00，Claude Code（P08 健檢工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 要求合併並推送，之後要求刪除分支、補寫工作紀錄並提交
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：補記 `docs/p08-evaluation-checklist` 快轉合併至 `main`（a2443df）並推送；確認沒有未合併的提交後，刪除本機與遠端的該分支
- 工作區：main;head=a2443df;working_tree=modified
- 驗證：合併前把 `quality.json` 的檢查分組平行執行，全部通過：Python 494 項（含提供端契約）、Node 217 項、Ruff、Ruff format、Biome；沒有使用 `quality.py` 執行，因此沒有新的關卡結果，程式與 W0056 相同，沿用其關卡結果；文件一致性檢查通過
- 已知限制：沒有實拍影片與真實 NVIDIA 證據
- 人工決定：授權合併、推送、刪除分支與提交本紀錄；未授權推送本紀錄；未人工簽收
- 驗收依據：無新增
- 交接：下一步是在評估用電腦更新 `main`，準備影片並依 `tests/manual/evaluation_checklist.md` 跑調參組

## W0061 P08 修正全專案審查的發現

- 時間與工作者：2026-12-23T17:26+08:00，Claude Code（全專案審查工作階段）
- 開工確認：使用者於 2026-12-23 看過全專案審查結果後回覆「全部都直接幫我修復吧，修復完跟我報告修了那些東西」，核准 CR-007 與其餘修正
- 任務與狀態：P08-T11、P08-T12、P08-T13 完成；P08 維持已阻塞
- 規格確認：V1 沿用；R02、R03、R09 依 CR-007 修改
- 影響階段：P01、P02、P04、P05、P06、P07、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-007
- 變更與原因：凍結期間的刪幀候選只註記；調參改用固定起點、放寬範圍、警告邊緣門檻並核對規則版本，評估器拆出 `annotations.py`、`reports.py`、`tuning.py`，門檻集中到 `config.py`；修正光流錯誤類型、大小上限訊息、拒絕請求的日誌、權重核對、工具錯誤訊息與 `sync.py` 的輸出編碼；前端清除過期提示並把 `ndjson.js` 拆為四個檔案；重寫沒有測到真實行為的顯示卡回退測試，補上前端互動測試；移除 `tests/js/smoke.test.js`、`static/js/.gitkeep` 與未使用的樣式
- 工作區：main;head=31bd3ef;working_tree=modified;python=3.11.9;torch=2.7.1+cpu;OMP_NUM_THREADS=2
- 關卡結果：{"baseline":"main;head=31bd3ef;working_tree=modified;python=3.11.9;torch=2.7.1+cpu;OMP_NUM_THREADS=2","config":"023ae9ed69574de2e6e527d06fbfd5fe786072b2cdba6d22c61538b62cffde23","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-23T09:24:11.958057+00:00"}
- 驗證：`quality.py` 六項檢查通過：Python 521 項（281.46 秒）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡後只改文件。另以內建 Chromium 分析一部 110 幀合成影片：分析中的提示在結果出現時清除，跳轉到 3 個事件與點擊曲線都定位正確，主控台沒有錯誤；`scripts.prepare_model`、`scripts.check_env` 實際執行成功。測試先行的紅燈：凍結期間的候選 3 項、量測重試與套件清單 2 項、光流錯誤類型 2 項、大小上限訊息 1 項、拒絕請求的日誌 1 項、前端提示 1 項；調參與規則版本的測試先寫，當時因尚無對應名稱而無法載入，不算有效紅燈。前端逐項改壞 11 處，測試都會失敗
- 已知限制：沒有實拍影片、真實 NVIDIA 顯示卡、正式版 Chrome 與 Edge、macOS、Linux 的證據；這次沒有重跑 `pip-audit`，依賴版本不變；`d702334` 的提交訊息不符格式，因已推送而不改寫歷史
- 人工決定：核准修正；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC15、P08-AC16、P08-AC17、P08-AC18、P08-AC19
- 交接：變更未提交；提交並推送後，評估用電腦要更新 `main`，再依 `tests/manual/evaluation_checklist.md` 跑調參組

## W0062 P08 提交並推送全專案審查的修正

- 時間與工作者：2026-12-23T17:29+08:00，Claude Code（全專案審查工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 要求 commit 與 push
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：只更新交接文件；程式與 W0061 相同
- 工作區：fix/p08-project-review;head=31bd3ef;working_tree=modified
- 驗證：只改文件，程式的品質關卡沿用 W0061；文件一致性檢查通過
- 已知限制：沒有實拍影片、真實 NVIDIA 顯示卡、正式版 Chrome 與 Edge 的證據
- 人工決定：授權提交與推送；未授權合併至 `main`；未人工簽收
- 驗收依據：無新增
- 交接：W0061、W0062 位於 `fix/p08-project-review`；合併至 `main` 須另行授權，合併後評估用電腦更新 `main`，再依 `tests/manual/evaluation_checklist.md` 跑調參組

## W0063 P08 合併全專案審查的修正至 main

- 時間與工作者：2026-12-23T17:29+08:00，Claude Code（全專案審查工作階段）
- 開工確認：不涉及實作；使用者於 2026-12-23 要求合併並推送
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：補記 `fix/p08-project-review` 快轉合併至 `main`（14e8d04）並推送；該分支保留
- 工作區：main;head=14e8d04;working_tree=modified
- 驗證：快轉合併，程式與 W0061 相同，沿用其品質關卡；合併後本機與遠端 `main` 一致；文件一致性檢查通過
- 已知限制：沒有實拍影片、真實 NVIDIA 顯示卡、正式版 Chrome 與 Edge 的證據
- 人工決定：授權合併與推送，之後授權提交並推送本紀錄；未授權刪除分支；未人工簽收
- 驗收依據：無新增
- 交接：下一步是在評估用電腦更新 `main`，準備影片並依 `tests/manual/evaluation_checklist.md` 跑調參組

## W0064 P08 評估規模改為約 30 個來源，其中 10 個調參

- 時間與工作者：2026-12-23T23:32+08:00，Claude Code（影片準備工作階段）
- 開工確認：允許 W0039；使用者於 2026-12-23 回覆「改成 10 部」，核准 CR-008
- 任務與狀態：P08 維持已阻塞；任務勾選不變，P08-AC03 的來源數改變，仍未完成
- 規格確認：V1 沿用；依 CR-008 調整第 2 章的評估規模，判定規則與指標不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：只增加影片時，新增的影片會全部進入測試組，選門檻的樣本不變；因此操作清單的產生指令加上 `--tune-sources 10`，並更新規格、P08、檢查報告與部數檢查。程式預設值維持 5，不改程式，避免品質關卡失效
- 影片準備：組員提供的 23 部影片依內容、長度與鏡頭條件篩選，6 部留在 `datasets/original`，17 部移至 `datasets/removed`，沒有刪除。留用的「國外街頭」「船板」需重新封裝並剪短，「台灣街頭」需剪短，「走廊」建議剪至 30 秒內
- 候選影片：以下為 Pexels 網址名稱，完整網址為 `https://www.pexels.com/video/名稱/`，括號內為需保留的長度。自然靜止 `person-stretching-6246150`、`a-black-cat-sitting-on-the-floor-in-front-of-a-table-9469820`、`curious-cat-sitting-and-looking-around-5611485`（前 28 秒）、`a-ball-moving-after-releasing-the-other-ball-6613345`（前 25 秒）、`a-man-drinking-a-coffee-while-reading-a-book-10568204`、`man-thinking-and-writing-8448889`；緩慢移動 `person-exercising-at-home-9001923`、`person-doing-stretching-at-home-9001925`（前 30 秒）、`footage-of-a-woman-doing-exercise-3760969`、`adult-man-doing-yoga-6932337`、`woman-performing-eka-pada-pranamasana-6019950`、`a-female-model-posing-for-the-camera-8670840`；快速移動 `woman-with-afro-hair-dancing-7669611`、`woman-standing-and-posing-at-the-camera-7760060`、`man-dancing-in-front-of-a-mirror-8853893`；行人 `cars-passing-by-and-people-walking-at-a-street-in-new-york-3773324`、`people-walking-on-the-street-854621`；車輛 `nighttime-urban-street-scene-with-vehicles-passing-34964494`、`busy-urban-street-with-passing-cars-32535746`；物品移動 `packages-moving-on-a-conveyor-belt-5903898`、`packaged-goods-in-industrial-line-6444196`（前 30 秒）；燈光變化 `a-neon-sign-turning-on-and-off-5820390`、`thunderstorm-at-night-with-lightning-strikes-11025478`（前 30 秒）；輕微晃動 `people-in-train-station-12899783`。備用：車輛 `vehicles-passing-by-5514359`、物品移動 `people-playing-chess-8427421`、緩慢移動 `worried-man-sitting-on-a-couch-5330444`
- 工作區：main;head=20ec2ec;working_tree=modified
- 驗證：只改文件，程式的品質關卡沿用 W0061；文件一致性檢查通過。這台電腦沒有 Python 3.11、FFmpeg 與 `.venv`，沒有執行專案測試，也沒有實際執行 `--tune-sources 10`
- 已知限制：候選影片只看過網頁預覽的縮圖、長度與鏡頭穩定度，沒有檢查實際檔案的編碼與幀率；自然靜止與緩慢移動有幾部把握度中等；9001923 與 9001925 在同一房間拍攝，可能分到不同組
- 人工決定：核准 CR-008；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。使用者下載影片後逐部檢查編碼、幀率與內容，剪短並重新封裝，再依 `tests/manual/evaluation_checklist.md` 產生資料集

## W0065 P08 評估影片下載到位，完成檢查與統一命名

- 時間與工作者：2026-12-23T23:58+08:00，Claude Code（影片準備工作階段；4 個唯讀子代理協助看縮圖，由使用者要求，已全部結束）
- 開工確認：允許 W0039；使用者要求檢查影片、統一檔名並列表，需要修改的影片先不動
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；評估規模依 CR-008，需求正文不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：使用者下載 27 部，連同原有 6 部共 33 部，全部位於 `datasets/original`。檔名統一為 `【項目】-名稱.mp4`，項目依實際內容決定；只改檔名，影片內容未修改。來源編號由內容雜湊產生，改名不影響分組
- 項目數量：自然靜止 7、緩慢移動 4、快速移動 3、行人移動 3、車輛移動 4、物品移動 4、燈光變化 3（其中 2 部不建議用）、輕微晃動 5
- 需重新封裝（分段 MP4 缺少索引，程式會拒收）：車輛移動-夜間路口、車輛移動-白天街道、行人移動-國外街頭（另剪為 0～30 秒）、輕微晃動-船板（另剪為 0～19 秒）
- 需剪短：車輛移動-台灣街頭（191 秒，超過 120 秒上限，保留約 10～35 秒）；以下超過 30 秒的建議長度：自然靜止-灰貓轉頭 3～28 秒、自然靜止-手放開鋼球 0～25 秒、自然靜止-舉手伸展 10～31 秒、車輛移動-林蔭大道車流 0～30 秒、物品移動-咖啡包裝產線 35～65 秒、燈光變化-走廊 0～30 秒
- 建議更換：燈光變化-夜間閃電（有換鏡頭且長時間全黑）；燈光變化-霓虹燈開關（除熄滅與亮起外幾乎不動，取樣區段找不到前後各 3 個變化影格對的位置，預期會列為變化不足）
- 檔名對照（數字為 Pexels 檔案編號）：10568204 → 【緩慢移動】-看書喝咖啡、11025478 → 【燈光變化】-夜間閃電、12899783 → 【輕微晃動】-車站人群、13875087 → 【車輛移動】-白天街道、14811593 → 【車輛移動】-夜間路口、3760969 → 【緩慢移動】-瑜伽動作、3773324 → 【行人移動】-紐約街頭、5330444 → 【輕微晃動】-沙發上的男子、5514359 → 【車輛移動】-林蔭大道車流、5611485 → 【自然靜止】-灰貓轉頭、5820390 → 【燈光變化】-霓虹燈開關、5903898 → 【物品移動】-包裹輸送帶、6019950 → 【自然靜止】-單腳平衡、6246150 → 【自然靜止】-側身伸展停住、6444196 → 【物品移動】-咖啡包裝產線、6613345 → 【自然靜止】-手放開鋼球、6932337 → 【輕微晃動】-男子坐姿瑜伽、7669611 → 【快速移動】-剪影跳舞、7760060 → 【快速移動】-甩外套、8427421 → 【物品移動】-下棋、8448889 → 【自然靜止】-思考後寫字、854621 → 【行人移動】-廣場腳步、8670840 → 【緩慢移動】-模特兒擺姿勢、8853893 → 【快速移動】-鏡子前跳舞、9001923 → 【緩慢移動】-側彎伸展、9001925 → 【自然靜止】-舉手伸展、9469820 → 【自然靜止】-黑貓坐著、【快速移動】-風吹書頁.mp4 → 【物品移動】-風吹書頁、【明暗切換】-走廊.mp4 → 【燈光變化】-走廊、【行人移動】-飯店走廊.mp4 → 【輕微晃動】-飯店走廊、【輕微搖晃】-船板.mp4 → 【輕微晃動】-船板
- 工作區：main;head=20ec2ec;working_tree=modified
- 驗證：33 部皆為 H.264、固定幀率、寬高為偶數、15 秒以上，內容雜湊沒有重複；改名前後數量與檔案大小一致。內容以每 0.33 秒一格的縮圖檢查，並抽查有疑慮的影片。程式品質關卡沿用 W0061
- 已知限制：縮圖檢查可能漏掉很短的剪接或很淡的浮水印；變化影格是用縮圖依專案規則估算，不是執行專案程式。把握度較低的有自然靜止-思考後寫字（停住在開頭）、輕微晃動-男子坐姿瑜伽（鏡頭緩慢平移，人物幾乎不動）、快速移動-甩外套（鏡頭跟著移動）、快速移動-剪影跳舞（速度中等）。夜間路口與白天街道的鏡頭有緩慢位移。沒有執行專案測試與 `generate_test`
- 人工決定：授權檢查與改檔名；影片修改待使用者決定；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。下一步由使用者決定剪輯與重新封裝的方式，並補 2 部燈光變化；緩慢移動距離目標 6 部還差 2 部

## W0066 P08 影片修改完成，移走不合用的影片並列出補充候選

- 時間與工作者：2026-12-24T00:46+08:00，Claude Code（影片準備工作階段；5 個子代理協助找網址，由使用者要求，已全部結束）
- 開工確認：允許 W0039；使用者要求移走不能用與勉強可用的影片、修改 11 部影片，並找補充影片的網址由使用者自行下載
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；評估規模依 CR-008，需求正文不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：從 `datasets/original` 移走 6 部到 `datasets/removed`：燈光變化-夜間閃電、燈光變化-霓虹燈開關、自然靜止-思考後寫字、輕微晃動-男子坐姿瑜伽、快速移動-甩外套、快速移動-剪影跳舞。11 部影片依 W0065 的區間修改後換入 `datasets/original`，修改前的原檔保留在 `datasets/unedited`。夜間路口與白天街道只重新封裝，其餘 9 部剪短並重新編碼（libx264、crf 16、yuv420p）。為此以 winget 安裝 FFmpeg 9.1
- 項目數量：現有 27 部：自然靜止 6、緩慢移動 4、快速移動 1、行人移動 3、車輛移動 4、物品移動 4、燈光變化 1、輕微晃動 4
- 補充候選（主代理已看過整段預覽，共 12 部，尚未下載）：
  - 自然靜止：https://pixabay.com/videos/snowy-owl-owl-bird-raptor-wildlife-81032/ （整段）、https://pixabay.com/videos/man-home-office-desk-computer-137910/ （26～50 秒，把握度中）
  - 緩慢移動：https://coverr.co/videos/cat-at-the-breakfast-table-hng084z6j3 （2～23 秒，把握度中）
  - 快速移動：https://pixabay.com/videos/man-kettlebell-kettlebell-juggling-12698/ （0～20 秒）、https://pixabay.com/videos/man-boxing-boxer-punching-bag-65654/ （5～23.9 秒）、https://pixabay.com/videos/dance-footwork-dancer-step-6888/ （0～16 秒）、https://pixabay.com/videos/burpee-exercise-fitness-workout-12963/ （25～45 秒）
  - 燈光變化：https://pixabay.com/videos/nightclub-party-dancing-dancer-86256/ （0～30 秒）、https://mixkit.co/free-stock-video/man-dancing-under-changing-lights-1240/ （整段，直式）、https://mixkit.co/free-stock-video/two-man-with-masks-dancing-with-party-light-42205/ （整段，把握度中）
  - 輕微晃動：https://coverr.co/videos/old-man-drawing-a-portrait-57jpysk4aj （整段）、https://coverr.co/videos/charcoal-drawing-of-a-tree-j7znxlsnvt （整段）
- 工作區：main;head=20ec2ec;working_tree=modified
- 驗證：11 部修改後的影片與原檔對應區間逐幀比對，幀數一致，灰階最大平均誤差 0.41；皆為 H.264、yuv420p、固定幀間隔，27 部皆無缺少索引的檔案。程式品質關卡沿用 W0061
- 已知限制：候選影片只看過網站預覽，下載後仍要檢查幀率、封裝與內容；Pixabay 頁面沒有標示幀率。面具男子的鏡頭在 15 秒內約漂移畫面寬度的 2%。子代理曾以程式連續開啟或抓取 Mixkit、Coverr 頁面與 Pixabay 預覽，Mixkit 一度回應 429 與真人驗證；發現後已要求停止，沒有繞過驗證。沒有執行專案測試與 `generate_test`
- 人工決定：授權移走影片、修改影片與使用子代理；使用者於找到 12 部時要求暫停找片；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。原定找 16 部，還差緩慢移動 3 部、燈光變化 1 部，等使用者決定是否繼續。下一步由使用者下載候選影片，再檢查、剪短與命名

## W0067 P08 補充影片檢查、修改與命名完成，共 38 部

- 時間與工作者：2026-12-24T01:04+08:00，Claude Code（影片準備工作階段；4 個唯讀子代理協助看縮圖，由使用者要求，已全部結束）
- 開工確認：允許 W0039；使用者要求檢查新下載的影片，不合格的移走、合格的改名、需要修改的直接改好
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；評估規模依 CR-008，需求正文不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：使用者下載 W0066 的 12 部候選，11 部合格並改名放在 `datasets/original`，1 部移到 `datasets/removed`。海邊拋接壺鈴在約 8.2 秒有剪接，之後是慢動作重播，更正 W0066 列為合格的判斷。7 部經過修改，下載時的原檔保留在 `datasets/unedited`
- 修改內容：書桌前的男子（HEVC MOV 轉成 H.264 MP4，26～50 秒，轉正，縮為 1080p，固定 30 FPS）、夜店跳舞（0～30 秒，縮為 1080p）、健身房波比跳（25～45 秒）、打沙包（5～24 秒，去掉每 5 格 1 格的重複影格，還原為 24 FPS）、舞步特寫（0～16 秒）、早餐桌上的貓（2～23 秒）、炭筆畫樹（去掉每 2 格 1 格的重複影格，59.94 改為 29.97 FPS）。其餘 4 部只改名
- 分類更正：早餐桌上的貓與舞步特寫是手持拍攝，由緩慢移動、快速移動改列輕微晃動
- 項目數量：共 38 部：自然靜止 8、緩慢移動 4、快速移動 3、行人移動 3、車輛移動 4、物品移動 4、燈光變化 4、輕微晃動 8；只有緩慢移動未達目標 6 部
- 檔名對照（下載檔名 → 新檔名）：81032 → 【自然靜止】-雪鴞轉頭、137910 → 【自然靜止】-書桌前的男子、12963 → 【快速移動】-健身房波比跳、65654 → 【快速移動】-打沙包、86256 → 【燈光變化】-夜店跳舞、mixkit 1240 → 【燈光變化】-變色燈下跳舞、mixkit 42205 → 【燈光變化】-面具男子跳舞、6888 → 【輕微晃動】-舞步特寫、coverr 7958 → 【輕微晃動】-早餐桌上的貓、coverr 2651 → 【輕微晃動】-炭筆畫樹、coverr 3682 → 【輕微晃動】-老人畫肖像、12698 → 【快速移動】-海邊拋接壺鈴（已移走）；網址見 W0066
- 工作區：main;head=20ec2ec;working_tree=modified
- 驗證：38 部皆為 H.264、15～30.03 秒、寬高為偶數，內容雜湊沒有重複。修改後的影片為固定幀間隔，並與原檔逐幀比對。以相鄰影格差異檢查全部 38 部的規律重複影格（原有 27 部取前 8 秒），處理後沒有發現。程式品質關卡沿用 W0061
- 已知限制：面具男子跳舞的鏡頭在 15 秒內緩慢上移約畫面高度的 11%；書桌前的男子與雪鴞轉頭完全停住的時段只有約 2～3 秒；夜店跳舞整部失焦；變色燈下跳舞是漸變而非瞬間切換。沒有執行專案測試與 `generate_test`
- 人工決定：授權檢查、移走、改名、修改與使用子代理；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。D17 原定來源為 Pexels，這 11 部來自 Pixabay、Coverr、Mixkit，待組長確認。緩慢移動可再補 2 部；下一步在評估用電腦產生資料集

## W0068 P08 補上四個影片來源網站與逐部出處

- 時間與工作者：2026-12-24T01:09+08:00，Claude Code（影片準備工作階段）
- 開工確認：不涉及實作；使用者要求把 Pexels、Pixabay、Coverr、Mixkit 寫進文件，供報告與簡報使用
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；依使用者要求修訂 D17 的來源網站，需求正文不變
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：原文件只寫 Pexels。新增 `docs/video-sources.md` 列出四個網站、授權名稱與 38 部影片的出處；`README.md` 新增「評估影片來源」並連到清單；`SPEC.md` 的 D17 與待決事項、`tests/manual/evaluation_checklist.md`、`docs/project-review-2026-12-23.md` 的來源改為四個網站
- 工作區：main;head=20ec2ec;working_tree=modified
- 驗證：清單的 38 個名稱與 `datasets/original` 完全一致；文件同步檢查通過。程式未變更，品質關卡沿用 W0061
- 已知限制：6 部由組員先前提供的影片沒有出處紀錄；Pexels 21 部的作者未記錄；夜間路口與白天街道的網址依內容對應，待人工確認。Pexels 的授權名稱沒有重新開頁面核對
- 人工決定：使用者決定把四個網站都列為影片來源；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。使用者補上 6 部影片的出處與 Pexels 作者後，即可用於報告與簡報

## W0069 P08 提交評估影片準備的文件變更

- 時間與工作者：2026-12-24T01:10+08:00，Claude Code（影片準備工作階段）
- 開工確認：不涉及實作；使用者要求 commit、push，有分支時合併回 `main` 再刪除分支
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：把 W0064～W0068 的文件變更以 `docs/p08-evaluation-videos` 提交，推送後快轉合併至 `main`，再刪除該分支；只有文件，不含程式與影片
- 工作區：docs/p08-evaluation-videos;head=20ec2ec;working_tree=modified
- 驗證：文件一致性檢查通過；程式未變更，品質關卡沿用 W0061。這台電腦沒有 Python 3.11 與 `.venv`，沒有重跑完整 `quality.py`
- 已知限制：6 部影片的出處與 21 部 Pexels 影片的作者仍待補，見 `docs/video-sources.md`；尚未以專案程式處理這批影片
- 人工決定：授權提交、推送、合併至 `main` 與刪除分支；未人工簽收
- 驗收依據：無新增
- 交接：本紀錄隨提交納入，推送、合併與刪除分支在提交後執行，結果以 Git 為準。下一步在評估用電腦更新 `main` 並產生資料集；影片不在 Git 內，須另外複製 `datasets/original`

## W0070 P08 補齊影片出處並列出緩慢移動候選

- 時間與工作者：2026-12-24T08:55+08:00，Claude Code（影片準備工作階段）；兩個唯讀子代理分別在 Pixabay 與 Coverr、Mixkit 找候選，已停止
- 開工確認：不涉及實作；使用者要求再找 4 部緩慢移動，並補上來源清單缺少的網址、網站與作者
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：`docs/video-sources.md` 補上國外街頭、台灣街頭、風吹書頁、走廊、船板、飯店走廊的 Pexels 網址與作者，以及原有 21 部 Pexels 影片的作者；網站部數改為 Pexels 27、Pixabay 6、Coverr 3、Mixkit 2，合計 38 部。`README.md` 刪除「尚待補齊的出處」，`SPEC.md` 待決事項與 P08 下一步同步更新
- 出處核對：6 部以頁面縮圖、長度與解析度和未剪的原檔比對，皆相符。夜間路口的網頁原始檔編號與下載檔名同為 14811593；白天街道的編號相鄰（13875086 與 13875087），長度、解析度與幀率相同，視為同一部的不同畫質，兩部的「※」註記移除
- 候選影片（尚未下載）：林中箱龜 https://pixabay.com/videos/tortoise-reptile-wildlife-forest-186188/ 保留 6～33 秒；木平台瑜伽 https://mixkit.co/free-stock-video/woman-doing-yoga-on-a-deck-1053/ 整段 21.1 秒；草地伸展背影 https://pixabay.com/videos/woman-stretching-yoga-exercise-35009/ 整段 17.4 秒；聚光燈下伸展 https://mixkit.co/free-stock-video/man-stretching-in-the-spotlight-1025/ 保留 4～24 秒。備用：室內瑜伽墊伸展 https://pixabay.com/videos/woman-workout-stretching-yoga-293082/ 整段 20.0 秒，最慢段接近靜止
- 工作區：main;head=255402d;working_tree=modified
- 驗證：清單的 38 個名稱與 `datasets/original` 完全一致，清單內沒有「待補」；文件同步檢查通過。程式未變更，品質關卡沿用 W0061
- 已知限制：候選只看過網頁預覽，下載後仍要檢查剪接、重複影格、幀率與鏡頭漂移；Coverr 與 Mixkit 的影片頁沒有寫作者
- 人工決定：使用者要求再補緩慢移動候選；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。下一步由使用者下載候選影片放入 `datasets/original`，再檢查、剪短、命名並補進來源清單

## W0071 P08 檢查並納入 5 部補充影片

- 時間與工作者：2026-12-24T09:04+08:00，Claude Code（影片準備工作階段）
- 開工確認：不涉及實作；使用者下載 W0070 的 5 部候選，要求檢查、移走不合格者並改名
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：5 部全部合格，沒有移走。林中箱龜剪為原片 6～33 秒並縮為 1920×1080；室內瑜伽在 17.5 秒後重播開頭，只保留 0～17.5 秒；兩部以 libx264、crf 16、yuv420p 重新編碼並去除音軌，原檔移至 `datasets/unedited`。其餘 3 部只改檔名。`docs/video-sources.md` 增加 5 部，合計 43 部
- 分類：室內瑜伽有連續 7 秒低變化，與現有自然靜止影片相近，列為自然靜止；其餘 4 部列為緩慢移動
- 項目數量：共 43 部：自然靜止 9、緩慢移動 8、快速移動 3、行人移動 3、車輛移動 4、物品移動 4、燈光變化 4、輕微晃動 8；緩慢移動已達目標 6 部
- 檔名對照（下載檔名 → 新檔名）：186188 → 【緩慢移動】-林中箱龜、35009 → 【緩慢移動】-草地伸展、mixkit 1053 → 【緩慢移動】-木平台瑜伽、mixkit 1025 → 【緩慢移動】-聚光燈下伸展、293082 → 【自然靜止】-室內瑜伽
- 工作區：main;head=255402d;working_tree=modified
- 驗證：43 部皆為 H.264、固定幀率、15～30 秒，內容雜湊無重複，名稱與來源清單一致；5 部新影片沒有完全相同或規律重複的影格，剪短的 2 部與原片對應區間相符；文件同步檢查通過。程式未變更，品質關卡沿用 W0061
- 已知限制：木平台瑜伽與聚光燈下伸展的背景有緩慢漂移，約為畫面寬度的 1～1.5%；聚光燈下伸展畫面偏暗。物品移動-咖啡包裝產線為 227 MiB，超過網頁上傳的 200 MiB 上限，評估指令不受影響，尚未處理。沒有以專案程式處理這批影片
- 人工決定：使用者要求檢查、改名與移走不合格影片；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：W0070 與本次變更未提交。下一步在評估用電腦複製 `datasets/original` 並產生資料集

## W0072 P08 壓縮咖啡包裝產線至上傳上限以下

- 時間與工作者：2026-12-24T09:07+08:00，Claude Code（影片準備工作階段）
- 開工確認：不涉及實作；使用者要求壓縮 W0071 列出的超過上限影片
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：物品移動-咖啡包裝產線由 `datasets/unedited` 的原檔重新輸出，區間同為 35～65 秒，解析度由 3840×2160 縮為 1920×1080（libx264、crf 16、yuv420p），檔案由 227 MiB 降為 73 MiB，低於網頁上傳的 200 MiB 上限
- 工作區：main;head=255402d;working_tree=modified
- 驗證：新舊版本皆 719 幀，縮圖逐幀平均誤差最大 0.72（灰階 0～255），沒有完全相同的影格；43 部皆未超過 200 MiB，內容雜湊無重複；文件同步檢查通過。程式未變更，品質關卡沿用 W0061
- 已知限制：沒有以專案程式處理這批影片
- 人工決定：使用者同意壓縮；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：W0070～W0072 的變更未提交。下一步在評估用電腦複製 `datasets/original` 並產生資料集

## W0073 P08 提交補充影片與出處的文件變更

- 時間與工作者：2026-12-24T09:08+08:00，Claude Code（影片準備工作階段）
- 開工確認：不涉及實作；使用者要求提交並推送
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：把 W0070～W0072 的文件變更以 `docs/p08-slow-motion-videos` 提交並推送；只有文件，不含程式與影片
- 工作區：docs/p08-slow-motion-videos;head=255402d;working_tree=modified
- 驗證：文件一致性檢查通過；程式未變更，品質關卡沿用 W0061。這台電腦沒有 Python 3.11 與 `.venv`，沒有重跑完整 `quality.py`
- 已知限制：尚未以專案程式處理這批影片
- 人工決定：授權提交與推送；未授權合併；未人工簽收
- 驗收依據：無新增
- 交接：本紀錄隨提交納入，推送結果以 Git 為準。合併至 `main` 待使用者授權；影片不在 Git 內，須另外複製 `datasets/original`

## W0074 P08 評估用電腦環境就緒並完成試跑

- 時間與工作者：2026-12-24T09:33+08:00，Claude Code（P08 評估準備）
- 開工確認：P08 已授權（W0039）；使用者確認這台即為評估用電腦，並要求開始準備環境與試跑短片
- 任務與狀態：P08 維持已阻塞；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：在 RTX 5060 Ti 16 GB 電腦安裝 Python 3.11.9，建立 `.venv` 並安裝固定版本套件、torch 2.7.1+cu128、torchvision 0.22.1+cu128，下載並核對 RAFT 權重。只改文件，程式未變更
- 工作區：main;head=6b2fe60;working_tree=modified
- 驗證：`check_env` 顯示 CUDA 可用；三部影片（240、507、965 幀）皆以 cuda 分析，未改用 CPU，每秒約 9.5～11 幀；真實模型測試 1 項通過；同一影片第二次量測沿用快取，未重新分析。43 部來源全部可採用，種子 42 分為調參 10 部、測試 33 部，兩組都有自然靜止與緩慢移動；一部 507 幀的來源試產 7 個版本，驗證失敗 0 部，費時 132 秒
- 品質檢查：Ruff、文件一致性、node test 226 項、契約測試 26 項通過。Biome 因工作區為 CRLF 換行而失敗，改以 Git 內的 LF 內容檢查則通過。完整 pytest 519 項通過、2 項失敗：`test_interrupted_run_continues_from_measured_videos` 與 `test_measured_video_is_reused_without_analyzing_again` 的假結果標為 CPU，在有顯示卡的電腦會被當成需重測；停用 CUDA 後 2 項通過。這台電腦的完整品質關卡因此尚未通過，階段欄位沿用 W0061
- 已知限制：推算產生資料集約 3～4 小時、分析約 5 小時（調參約 1.4 小時、測試約 3.6 小時）。調參組沒有快速移動影片，3 部都在測試組
- 人工決定：授權準備環境與試跑；尚未授權開始產生資料集；未授權提交與推送；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。下一步由使用者決定開始時間，再產生資料集並跑調參組。上述 2 項測試與換行問題須在 P08 送驗前處理，待使用者同意後修正

## W0075 P08 修正有顯示卡時失敗的測試與 JS 換行格式

- 時間與工作者：2026-12-24T09:39+08:00，Claude Code（P08 修正）
- 開工確認：P08 已授權（W0039）；使用者於 2026-12-24 回覆「先幫我修復問題吧」，同意修正 W0074 列出的 2 項測試與換行問題
- 任務與狀態：P08-T14、P08-AC20 完成；P08 維持已阻塞
- 規格確認：V1 沿用；需求正文、判定規則與既有驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：`tests/experiments/test_measurement.py`、`test_evaluate.py` 的假結果標為 CPU，卻讀取實際電腦的顯示卡，改為固定使用沒有顯示卡的硬體資訊；新增 `.gitattributes`，讓 `static/js`、`tests/js` 固定使用 LF 換行。產品程式與評估器未變更
- 工作區：fix/p08-windows-gpu-checks;head=6b2fe60;working_tree=modified
- 驗證：修正前完整 pytest 為 519 項通過、2 項失敗，修正後 521 項全部通過。把快取改成永不沿用、不看程式版本、不看影片內容，對應的測試都會失敗，確認後已還原
- 品質檢查：在 RTX 5060 Ti 電腦把 `quality.json` 的項目分開平行執行，全部退出碼 0：Ruff lint 與 format、Biome 33 檔、pytest 521 項（含 CT-001 提供端 26 項）、CT-001 消費端 226 項；文件一致性通過。沒有以單一 `quality.py` 指令重跑，寫入門檻後程式會再變更，送驗前須重跑
- 人工決定：同意修正上述問題；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC20 自動測試通過
- 交接：變更未提交，位於分支 `fix/p08-windows-gpu-checks`，含 W0074 的文件變更。下一步由使用者決定是否提交，以及何時開始產生資料集

## W0076 P08 修正 W0075 的審查發現並正式執行品質關卡

- 時間與工作者：2026-12-24T09:59+08:00，Claude Code（P08 修正）
- 開工確認：P08 已授權（W0039）；使用者看過 W0075 的規範與需求審查結果後，於 2026-12-24 回覆「全部修復」
- 任務與狀態：P08-T14、P08-AC20 補強並以新證據更新；P08 維持已阻塞
- 規格確認：V1 沿用；需求正文、判定規則不變，P08-AC20 補上模組與套件版本的情境
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：W0075 把分開執行的檢查標為品質關卡通過，不符手冊 §4，改以 `quality.py` 正式執行並附結果。沒有顯示卡的假硬體資訊移到 `tests/experiments/conftest.py` 共用；補上測試，確認每個量測模組與套件版本改變時快取版本都會改變；`.gitattributes` 加入 `docs/ai/quality.json`，使關卡設定的雜湊不因 Windows 換行而不同；README 說明既有 Windows 複本的處理方式。產品程式與評估器未變更
- 工作區：fix/p08-windows-gpu-checks;head=6b2fe60;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"fix/p08-windows-gpu-checks;head=6b2fe60;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T01:59:01.055838+00:00"}
- 驗證：`quality.py --project` 六項檢查通過：Python 533 項（278.87 秒）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件。把快取版本改成略過模組內容、略過套件版本、永不沿用、不看版本、不看影片內容，五種情況都有對應測試失敗，確認後已還原。以 `core.autocrlf=true` 重新 clone 後，前端與 `quality.json` 為 LF，Biome 通過
- 已知限制：W0061 以前的關卡結果記錄的是 CRLF 雜湊，與現在的 LF 雜湊不同；已完成階段的歷史結果不會重驗，不受影響
- 人工決定：同意全部修正；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC20 自動測試通過
- 交接：變更未提交，位於分支 `fix/p08-windows-gpu-checks`，含 W0074、W0075 的變更。門檻寫入 `config.py` 後程式會再變更，送驗前須重跑關卡

## W0077 P08 提交並合併測試與換行修正

- 時間與工作者：2026-12-24T10:00+08:00，Claude Code（P08 修正）
- 開工確認：不涉及實作；使用者於 2026-12-24 回覆「提交並合併」，同意提交、推送、合併回 `main` 並刪除分支
- 任務與狀態：P08 維持已阻塞，任務與驗收沒有變更
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：把 W0074～W0076 的變更以 `fix/p08-windows-gpu-checks` 提交、推送並合併回 `main`；另補記 W0073 的分支 `docs/p08-slow-motion-videos` 已於 2026-12-24 依使用者授權合併並刪除（6b2fe60）
- 工作區：fix/p08-windows-gpu-checks;head=6b2fe60;working_tree=modified
- 驗證：文件一致性檢查通過；W0076 之後只改文件，品質關卡沿用 W0076
- 人工決定：授權提交、推送、合併與刪除分支；未人工簽收
- 驗收依據：無新增
- 交接：合併後由使用者決定何時在這台電腦產生資料集並跑調參組

## W0078 P08 開始產生資料集

- 時間與工作者：2026-12-24T10:04+08:00，Claude Code（P08 評估執行）
- 開工確認：P08 已授權（W0039）；使用者於 2026-12-24 回覆「你直接幫我執行p08幫我全部執行完吧，可以開工了」，同意產生資料集、調參、寫入門檻、跑測試組與整理報表
- 任務與狀態：P08 由已阻塞改為進行中，目前任務 P08-T02；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：影片 43 部與執行環境都已就緒，解除阻塞；以種子 42、`--tune-sources 10` 產生資料集到 `datasets/generated`。程式未變更
- 工作區：feat/p08-evaluation-run;head=005b47f;working_tree=modified
- 驗證：`check_env` 顯示 CUDA 可用；資料集仍在產生，尚無結果。程式未變更，品質關卡沿用 W0076
- 已知限制：依 W0074，調參組沒有快速移動影片，3 部都在測試組
- 人工決定：授權執行 P08 剩餘工作；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。產生完成後核對分組與驗證結果，再跑調參組；中斷時須刪除不完整的 `datasets/generated` 後重跑

## W0079 P08 資料集產生完成並開始調參

- 時間與工作者：2026-12-24T12:45+08:00，Claude Code（P08 評估執行）
- 開工確認：沿用 W0078 的授權
- 任務與狀態：P08 維持進行中，目前任務 P08-T02；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008
- 變更與原因：以 43 部影片產生 301 個版本（8.1 GB，存於 `datasets/generated`，不入庫），並以調參組 70 部影片開始選門檻，輸出至 `experiments/output/tune`。程式未變更
- 工作區：feat/p08-evaluation-run;head=005b47f;working_tree=modified
- 驗證：未產生 0 部、驗證失敗 0 部、沒有未採用的來源；調參組 10 個來源、測試組 33 個來源，兩組都有自然靜止與緩慢移動。1 部需人工確認位置的版本（車輛移動-台灣街頭刪除 5 幀）經逐幀比對正常版：第 502 幀仍較接近原位置，第 503 幀起較接近往後 5 幀的內容，與標註的第 503 幀一致。調參組第一部以顯示卡分析，費時 63 秒
- 已知限制：調參組沒有快速移動影片，3 部都在測試組；上述位置核對由 AI 以畫面差異比對，不是使用者目視
- 人工決定：授權範圍同 W0078；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。調參可中斷，以同一條指令重跑會接續；完成後檢查 `tuning.json` 的警告再寫入門檻

## W0080 P08 登記第二輪調參與測試，並記錄第二輪測試集

- 時間與工作者：2026-12-24T14:04+08:00，Claude Code（測試影片準備）
- 開工確認：使用者於 2026-12-24 要求把新影片來源、第二輪調參與測試寫入文件；沿用 P08 的允許 W0039，第二輪的工具修改尚未開工
- 任務與狀態：P08 維持進行中，目前任務仍為 P08-T02；新增 P08-T15、P08-T16、P08-AC21、P08-AC22，皆未勾選
- 規格確認：V1 沿用；依 CR-009 增加第二輪，判定規則、指標與既有驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008、CR-009
- 變更與原因：新增 `docs/ai/changes/CR-009.md`，第二輪以現有 43 部全部調參、40 部新影片測試；`docs/video-sources.md` 新增 40 部的網站、作者與網址，並註明為第二輪測試集；`docs/ai/SPEC.md`、`docs/ai/phases/P04.md`、`docs/ai/phases/P08.md`、`tests/manual/evaluation_checklist.md` 同步更新。程式未變更
- 影片準備：使用者手動下載 41 部，40 部採用，存於 `datasets/original_test_ready`（不入庫）。茶藝師倒茶原檔有規律跳格，改用樹懶爬樹。以 libx264、crf 16、yuv420p 轉檔並去除音軌，長邊最多 1920；太鼓隊、林間火車頭、公園拋接球去除原檔的重複影格。逐部保留區間記在 `datasets/test-processing.md`（不入庫）
- 工作區：feat/p08-evaluation-run;head=005b47f;working_tree=modified
- 驗證：40 部的編碼、幀率、影格數與畫面變化逐部比對原檔相符，專案的來源檢查全部接受；網址與第一批沒有重複。`docs/ai/sync.py --write`、`--check` 通過。程式不變，未重跑品質關卡，沿用 W0076
- 已知限制：40 部未執行偵測；戶外跳繩 14.9 秒，略短於 15 秒；鋼管電焊有 3 處單格重複，保留原樣；剪接檢查由 AI 看縮圖與影格差異，不是使用者逐部目視
- 人工決定：使用者決定進行第二輪調參與測試；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。另一個對話正在執行第一輪調參，完成後照原計畫寫入門檻並跑第一輪測試組；第二輪須等第一輪完成並由使用者確認開工

## W0081 P08 註明每部評估影片的處理方式

- 時間與工作者：2026-12-24T14:10+08:00，Claude Code（測試影片準備）
- 開工確認：不涉及實作；使用者要求註明每部影片做過的處理
- 任務與狀態：P08 維持進行中，目前任務 P08-T02；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008、CR-009
- 變更與原因：`docs/video-sources.md` 的兩份清單新增「處理」欄，並新增「影片處理方式」說明共同處理。第一批 43 部：18 部剪輯或轉檔、2 部只重新封裝、23 部只改檔名；第二輪測試集 40 部全部轉檔。影片與程式未變更
- 工作區：feat/p08-evaluation-run;head=005b47f;working_tree=modified
- 驗證：第一批的處理依 W0065～W0067、W0071、W0072，並以 `datasets/unedited` 的 20 部原檔核對剪輯起點與影格畫面，皆相符；第二輪測試集依剪輯時的影格區間產生。程式不變，未重跑品質關卡，沿用 W0076
- 已知限制：影片上架前由作者或網站做過的處理無法得知
- 人工決定：使用者要求補上處理說明；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：變更未提交。第一輪調參由另一個對話接續，第二輪仍待第一輪完成後確認開工

## W0082 P08 完成第一輪調參並寫入門檻

- 時間與工作者：2026-12-24T14:17+08:00，Claude Code（P08 評估執行）
- 開工確認：沿用 W0078 的授權
- 任務與狀態：P08-T02 完成；P08 維持進行中，目前任務改為 P08-T03
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008、CR-009
- 變更與原因：調參組 70 部全部分析成功。第一次調參有 3 個門檻選在上限（Farneback 主規則與單特徵 0.4、RAFT 單特徵 1.0），依操作清單把 `experiments/pipelines.py` 的刪幀搜尋上限由初始值的 20 倍擴大，先到 120 倍仍有 1 個警告，再到 500 倍後沒有警告。選定值寫入 `config.py`；`tests/experiments/test_pipelines.py` 的調參測試改為明確使用初始門檻，因為原本假設 `config.py` 等於初始值，寫入門檻後有 3 項失敗，另有數項只是碰巧通過
- 選定門檻：主規則 SSIM 損失 0.06、Farneback 0.4、RAFT Small 0.05；凍結差異 0.0375、SSIM 0.999；單特徵 diff 1.5、ssim 0.04、farneback 2.4、raft_small 1.5、freeze_diff 0.0375、freeze_ssim 0.99975。理由：每個方法在調參組的 F1 最高，同分時取誤報較少、再取離初始值較近者；兩組主規則共用 SSIM 門檻，取兩組合計最佳。`freeze_residue_*` 三個參數不在搜尋範圍，凍結調參沒有漏判，維持初始值
- 調參組結果（F1、TP／FP／FN）：raft_small_ssim 0.407、22／56／8；farneback_ssim 0.253、23／129／7；farneback 0.209、7／30／23；ssim 0.193、24／195／6；raft_small 0.185、12／88／18；diff 0.164、24／238／6；三種凍結皆 0.984、30／1／0
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified
- 驗證：寫入後重跑調參，選定門檻與每筆試驗都相同，且與 `config.py` 一致；Ruff lint 與 format 通過；pytest 分組平行執行，修正上述測試後各組通過（detectors 191、experiments 229、其餘 113）。沒有以 `quality.py` 執行完整關卡
- 驗證失效：W0076 關卡結果因修改 `config.py`、`experiments/pipelines.py` 與測試而失效
- 已知限制：主規則的誤報集中在燈光變化-夜店跳舞的閃燈（Farneback 129 次中 120 次、RAFT Small 56 次中 47 次），門檻受這一部影響很大；影片保留，不依成績剔除。調參組沒有快速移動影片。第一次調參的 `tuning.json` 等檔案另存於 `experiments/output/tune-initial-range`（不入庫）
- 人工決定：授權範圍同 W0078；程式變更未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：程式與文件變更未提交。第一輪測試組以 `--tuning` 核對門檻後已開始，可中斷並以同一條指令接續；執行期間不得修改 `config.py`、`detectors/` 與 `experiments/`

## W0083 P08 使用者同意第二輪的規則

- 時間與工作者：2026-12-24T14:18+08:00，Claude Code（測試影片準備）
- 開工確認：不涉及實作；第二輪的工具修改尚未開工
- 任務與狀態：P08 維持進行中，目前任務 P08-T03；任務與驗收勾選不變
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009
- 變更與原因：CR-009「第二輪的規則」由使用者確認定案，內容不變。W0078～W0081 的文件變更已依使用者授權提交為 2c9f381，並推送至 `origin/feat/p08-evaluation-run`，未合併
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified
- 驗證：只改文件，`docs/ai/sync.py --write`、`--check` 通過；沒有執行程式測試，以免影響進行中的第一輪測試組
- 已知限制：無新增
- 人工決定：使用者於 2026-12-24 回覆「這些我同意」；提交與推送授權只用於 2c9f381，之後的變更未授權；未人工簽收
- 驗收依據：無新增
- 交接：W0082、W0083 的變更未提交。第一輪測試組由另一個對話執行中；第二輪待第一輪完成後由使用者確認開工

## W0084 P08 記錄兩輪調參的參數值供簡報使用

- 時間與工作者：2026-12-24T15:45+08:00，Claude Code（測試影片準備）
- 開工確認：不涉及程式實作；使用者要求記錄第一輪與第二輪的參數值
- 任務與狀態：P08 維持進行中，目前任務 P08-T03；P08-T16 增加填入第二輪參數，勾選不變
- 規格確認：V1 沿用；判定規則與驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009
- 變更與原因：新增 `docs/tuning-parameters.md`，並列調參前初始值、第一輪與第二輪的門檻、單特徵對照門檻、調參組成績與固定參數；第一輪已填，第二輪標「待填」
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified
- 驗證：第一輪門檻以 `tuning.json` 與 `config.py` 逐項核對一致，成績與 `tuning.json` 的試驗紀錄相同；`docs/ai/sync.py --write`、`--check` 通過；沒有執行程式測試，以免影響進行中的第一輪測試組
- 已知限制：調參組成績不是測試成績；第一輪測試成績尚未產生
- 人工決定：使用者要求記錄兩輪參數值並可用於簡報；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增
- 交接：W0082～W0084 的變更未提交。第一輪測試組執行中；第二輪待第一輪完成後由使用者確認開工

## W0085 P08 完成第一輪測試並整理結果

- 時間與工作者：2026-12-24T17:46+08:00，Claude Code（P08 評估執行）
- 開工確認：沿用 W0078 的授權；第二輪尚未授權開工
- 任務與狀態：P08-T03、P08-AC03 完成；P08 維持進行中，目前任務改為 P08-T15，待使用者確認開工
- 規格確認：V1 沿用；需求正文、判定規則與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-008、CR-009
- 變更與原因：測試組 33 個來源、231 個版本以選定門檻執行完成，新增 `docs/evaluation-results.md` 記錄比較表、分長度與分場景結果、耗時、誤報漏判案例與限制，並更新 README、`docs/tuning-parameters.md` 與操作清單的連結。這次沒有修改程式
- 測試組結果（F1、TP／FP／FN）：farneback_ssim 0.494、64／96／35；raft_small_ssim 0.443、62／119／37；ssim 0.369、74／228／25；diff 0.271、84／436／15；farneback 0.247、19／36／80；raft_small 0.152、39／376／60；freeze 與 freeze_diff 0.952、99／10／0；freeze_ssim 0.942、97／10／2。總分析 12161 秒、11.17 FPS，Farneback 每秒 91.5 對、RAFT Small 每秒 15.9 對
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T09:45:55.813378+00:00"}
- 驗證：`quality.py --project` 六項檢查通過：Python 533 項（309.98 秒）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件。`metrics.json` 的 `failures` 為空、`is_tuning_verified` 為 `true`；`timing.json` 只有一組，裝置為 cuda，沒有改用 CPU。AI 開啟影片影格核對刪幀的誤報 16 處與漏判 6 處，並以標註及關鍵影格位置核對凍結的全部 10 次誤報
- 已知限制：凍結的 10 次誤報都在真正的凍結區間內，因關鍵影格把一段凍結切成兩段；聚光燈下伸展與瑜伽動作的原始檔本身有跳動，兩組主規則各有 21 次誤報屬於這一類，影片保留、成績不調整；刪幀漏判多數卡在 SSIM 門檻，不依測試結果回頭修改。部分場景只有 1～3 個來源。案例由 AI 核對，使用者尚未檢視
- 人工決定：待使用者檢視第一輪結果、決定凍結切段的處理與第二輪開工；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC03 以實際影片測試通過
- 交接：W0082～W0085 的程式與文件變更未提交。第二輪工具修改須另取得開工確認，修改後要重跑品質關卡

## W0086 P08 完成指定分組並開始產生第二輪資料集

- 時間與工作者：2026-12-24T18:01+08:00，Claude Code（第二輪準備）
- 開工確認：使用者看過第一輪成績後回覆「先處理調參影片和測試影片，先不要做第二輪測試，可以開多個子代理」，據此進行 P08-T15 與資料集產生；第二輪測試不執行，未動用子代理
- 任務與狀態：P08-T15、P08-AC21 完成；P08 維持進行中，目前任務 P08-T16
- 規格確認：V1 沿用；判定規則與驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009
- 變更與原因：`experiments/generate_test.py`、`dataset.py` 新增 `--tune-input`、`--test-input` 分別指定來源，同一部影片在兩組時停止；`--workers` 可同時處理多個來源，以縮短第一輪約 157 分鐘的產生時間。`tests/experiments/test_generate.py` 新增 14 項測試，先確認無法通過再實作。README 與操作清單同步更新
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T10:00:35.671836+00:00"}
- 驗證：`quality.py --project` 六項檢查通過：Python 547 項（294.05 秒）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件。實際影片：自動分組與第一輪的 43 個來源完全相同；指定分組為調參 43、測試 40、拒絕 0
- 驗證失效：W0085 關卡結果因修改產生器而失效，由本次結果取代
- 已知限制：影片內容相同但重新轉檔過的檔案雜湊值不同，工具無法判斷為同一部；自我檢查由作者進行，沒有獨立審查
- 人工決定：第二輪測試先不執行；第二輪調參未確認開工；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC21 自動測試通過
- 交接：W0082～W0086 的變更未提交。資料集以 6 個來源同時處理，輸出至 `datasets/generated_round2`，中斷時會移除未完成的輸出，須重跑

## W0087 P08 修正一次凍結被切成兩筆

- 時間與工作者：2026-12-24T19:58+08:00，Claude Code（凍結切段修正）
- 開工確認：使用者看過原因、改法與試算後回覆「幫我執行第一步吧」，核准 CR-010 並要求記錄原因、解法與第二輪是否改善
- 任務與狀態：P08-T17、P08-AC23 完成，新增 P08-AC24 待第二輪測試後執行；P08 維持進行中，目前任務 P08-T16
- 規格確認：V1 沿用；R03 依 CR-010 修改，計分方式、門檻與 CT-001 不變
- 影響階段：P04、P05、P07、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009、CR-010
- 變更與原因：關鍵影格重新壓縮後與前一幀略有不同，使一段凍結被切成兩筆。`detectors/events.py` 改為兩段凍結中間只隔 1 組壓縮殘差時合併，並在判斷依據註明；`config.py` 新增 `freeze_max_gap_pairs`；`tests/detectors/test_events.py` 新增 9 項測試。發現經過、原因、解法與兩輪比較表記錄在 `docs/evaluation-results.md`，README、`docs/tuning-parameters.md` 與操作清單同步更新
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T11:58:43.303217+00:00"}
- 驗證：`quality.py --project` 六項檢查通過：Python 556 項（839.31 秒，與第二輪資料集產生同時執行，因此較久）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件。測試先行：新測試有 4 項因凍結被切成兩段而失敗，修改後全部通過；其餘 5 項確認不該合併的情況，修改前後都通過。以第一輪 301 個版本已存的特徵重算，舊規則與正式報表的數字相同；新規則的凍結誤報由 11 次降為 0，沒有新增漏判，刪幀結果不變
- 驗證失效：W0086 關卡結果因修改判定規則而失效，由本次結果取代；第一輪的 `tuning.json` 因規則版本改變，不能再用於核對測試組
- 已知限制：修正依第一輪影片設計，重算結果不是正式成績，對新影片是否有效待 P08-AC24；第二輪測試集沒有用於試算。兩段真正分開的靜止，若中間只有 1 組極小變化，也會合併
- 人工決定：核准 CR-010；使用者要求分組提交並推送，已列出 5 組內容，待確認；未授權合併；未人工簽收
- 驗收依據：P08-AC23 以自動測試與第一輪特徵重算通過
- 交接：W0082～W0087 的變更未提交。第二輪資料集仍在產生，完成後須核對；第二輪調參待使用者確認

## W0088 P08 第二輪資料集產生完成並核對

- 時間與工作者：2026-12-24T20:02+08:00，Claude Code（第二輪準備）
- 開工確認：沿用 W0086，使用者要求先處理調參與測試影片，第二輪測試先不執行
- 任務與狀態：P08-T16 的資料集部分完成，任務不勾選；P08 維持進行中
- 規格確認：V1 沿用；需求與驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009
- 變更與原因：以 6 個來源同時處理，產生 `datasets/generated_round2`，共 581 個影片檔、13.52 GB，約 2 小時完成。P08、P04、CR-009、SPEC 與操作清單更新進度；程式不變
- 工作區：feat/p08-evaluation-run;head=2c9f381;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：未產生 0 部、驗證失敗 0 部；兩組來源與 `datasets/original`、`datasets/original_test_ready` 的檔案清單一致，43 與 40 個來源沒有重疊，每個來源 7 個版本；581 個檔案的 SHA-256 與標註相同；沒有低可辨識版本。調參組 301 個版本的標註（組別除外）與檔案雜湊和第一輪相同，以目前的量測版本計算，301 個都有第一輪的量測結果可沿用；第二輪測試組的量測結果為 0 個。1 個版本需人工確認位置（車輛移動-台灣街頭刪除 5 幀），與第一輪為同一檔案，已於 W0079 逐幀比對確認。只改文件，品質關卡沿用 W0087，未重跑
- 已知限制：40 部測試影片只核對檔案與標註，沒有執行偵測，也沒有逐部觀看產生後的版本
- 人工決定：第二輪調參待確認開工；第二輪測試先不執行；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增，P08-AC22 仍未測
- 交接：W0082～W0088 的變更未提交。第二輪調參前，把第一輪 `experiments/output/tune/measurements` 與 `experiments/output/test/measurements` 複製到第二輪調參的輸出資料夾，可省去重新分析；第一輪的報表與資料集不得改寫

## W0089 P08 完成第二輪調參並寫入門檻

- 時間與工作者：2026-12-24T20:14+08:00，Claude Code（第二輪調參）
- 開工確認：使用者回覆「執行第 1 步，然後停止：以 43 個來源進行第二輪調參，門檻寫入 config.py」
- 任務與狀態：P08-T16 的調參部分完成，任務不勾選；P08 維持進行中
- 規格確認：V1 沿用；需求、判定規則與驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009
- 變更與原因：以 `datasets/generated_round2` 的調參組選出門檻並寫入 `config.py`，輸出在 `experiments/output/tune-round2`（不入庫）。301 個版本都沿用第一輪的量測結果，第一輪的檔案沒有更動。README、`docs/tuning-parameters.md` 與操作清單同步更新
- 選定門檻：主規則 SSIM 損失 0.06、Farneback 0.6、RAFT Small 0.4；凍結差異 0.0375、SSIM 0.999；單特徵 diff 2.4、ssim 0.06、farneback 1.6、raft_small 2.5、freeze_diff 0.0375、freeze_ssim 0.99975。選擇方式與 W0082 相同
- 調參組結果（F1、TP／FP／FN）：raft_small_ssim 0.439、74／134／55；farneback_ssim 0.405、76／170／53；ssim 0.312、89／353／40；farneback 0.267、44／156／85；diff 0.238、92／552／37；raft_small 0.177、40／284／89；freeze 與 freeze_diff 1.000、129／0／0；freeze_ssim 0.992、128／1／1
- 工作區：feat/p08-evaluation-run;head=483c02c;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=483c02c;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T12:14:47.524680+00:00"}
- 驗證：分析失敗 0 部，`edge_thresholds` 與 `warnings` 皆為空；寫入後重跑調參，`tuning.json`、`metrics.json`、`metrics.csv`、`cases.csv` 逐位元相同，且門檻與 `config.py` 一致。`quality.py --project` 六項檢查通過：Python 556 項（297.78 秒）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡之後只改文件
- 驗證失效：W0087 關卡結果因修改 `config.py` 而失效，由本次結果取代
- 已知限制：調參組成績不是測試成績。同一批影片上，第二輪門檻比第一輪誤報少、漏判多，主規則 F1 只提高 0.006～0.010。夜店跳舞的閃燈仍是最大的誤報來源（Farneback 170 次中 106 次、RAFT Small 134 次中 47 次），影片保留
- 人工決定：第二輪測試待使用者確認；未授權提交、推送與合併；未人工簽收
- 驗收依據：無新增，P08-AC22、P08-AC24 仍未測
- 交接：W0089 的變更未提交；W0082～W0088 已提交並推送至 `origin/feat/p08-evaluation-run`（483c02c），未合併。第二輪測試使用 `--tuning experiments/output/tune-round2/tuning.json`，執行前後不得修改 `config.py` 與判定規則

## W0090 P08 完成第二輪測試並與第一輪並列

- 時間與工作者：2026-12-25T00:25+08:00，Claude Code（第二輪測試）
- 開工確認：使用者回覆「執行第 1 步，然後停止：以 40 個來源進行第二輪測試，與第一輪並列」
- 任務與狀態：P08-AC22 完成；P08-T16 尚缺新舊凍結規則的比較，不勾選；P08 維持進行中
- 規格確認：V1 沿用；需求、判定規則、門檻與驗收條件不變
- 影響階段：P04、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009
- 變更與原因：以 `datasets/generated_round2` 的測試組與 `tune-round2/tuning.json` 執行評估，輸出在 `experiments/output/test-round2`（不入庫），第一輪報表沒有更動。成績、並列表與案例寫入 `docs/evaluation-results.md`，README、`docs/tuning-parameters.md` 與操作清單同步更新；程式與設定沒有修改
- 測試組結果（F1、TP／FP／FN）：raft_small_ssim 0.466、68／104／52；farneback_ssim 0.205、61／414／59；raft_small 0.269、28／60／92；farneback 0.217、33／151／87；ssim 0.200、90／692／30；diff 0.164、88／867／32；freeze 與 freeze_diff 1.000、120／0／0；freeze_ssim 0.876、120／34／0
- 誤報與漏判：Farneback＋SSIM 的 414 次誤報有 324 次來自「舞台鼓手」的燈光變暗、40 次來自「機場航廈」；後者每 5 幀固定有一次較大跳動，疑似原始素材少了影格。漏判多數卡在光流條件。影片與門檻都不因結果更動
- 工作區：feat/p08-evaluation-run;head=5d83d35;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=5d83d35;working_tree=clean;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T16:24:57.869566+00:00"}
- 驗證：280 個版本分析成功、失敗 0，`is_tuning_verified` 為 `true`，執行版本為 5d83d35 且沒有未提交變更，耗時只有一組且使用 cuda，總分析 14,283 秒。`quality.py --project` 六項檢查的結束碼都是 0，其中 Node 226 項、提供端契約 26 項；關卡執行期間與之後只改文件
- 驗證失效：無；程式與 W0089 相同
- 已知限制：兩輪的影片、門檻與凍結規則都不同，成績不能直接相減。誤報畫面由 AI 開圖核對，舞台電腦燈只依數值與影片內容判斷；不是人工簽收
- 人工決定：新舊凍結規則的比較待使用者確認；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC22 通過（使用者尚未檢視）；P08-AC24 仍未測
- 交接：W0090 的變更未提交；W0089 已提交並推送至 `origin/feat/p08-evaluation-run`（5d83d35），未合併。下一步使用 `experiments/output/test-round2/measurements` 的特徵，不必重新分析影片

## W0091 P08 比較新舊凍結規則，第二輪有改善

- 時間與工作者：2026-12-25T00:37+08:00，Claude Code（凍結規則比較）
- 開工確認：使用者回覆「執行第 1 步，然後停止：用第二輪測試結果比較新舊凍結規則，記錄是否改善」
- 任務與狀態：P08-T16、P08-AC24 完成，P08 的任務與驗收證據全部齊備；P08 維持進行中，待使用者確認後送驗
- 規格確認：V1 沿用；需求、判定規則、門檻與驗收條件不變
- 影響階段：P04、P05、P07、P08
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-009、CR-010
- 變更與原因：以已存的特徵分別套用修正前（c5d1d53 的前一版）與目前的 `detectors/events.py`，結論寫入 `docs/evaluation-results.md`；程式與設定沒有修改，沒有重新分析影片
- 第二輪測試組（TP／FP／FN、F1、平均 IoU）：舊規則 120／7／0、0.972、0.940；新規則 120／0／0、1.000、0.956。切斷 7 次降為 0，錯誤合併 0 次。只計至少 0.5 秒時，107／3／13 變為 107／0／13
- 工作區：feat/p08-evaluation-run;head=848bee6;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=848bee6;working_tree=clean;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T16:37:43.758857+00:00"}
- 驗證：舊規則重算第一輪測試組為 99／10／0，新規則重算第二輪為 120／0／0，都與正式報表相同；刪幀結果在新舊規則下完全相同。`quality.py --project` 六項檢查通過：Python 556 項（319.68 秒）、Node 226 項、提供端契約 26 項、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件
- 驗證失效：無；程式與 W0090 相同
- 已知限制：兩輪影片都由同一個工具編碼，關鍵影格間隔相同，不能推論到所有編碼方式。對照用的只用 SSIM 管線有 8 次合併發生在正常的靜止畫面，原本就是誤報，不影響網頁使用的合併規則
- 人工決定：P08 送驗待使用者確認；未授權提交、推送與合併；未人工簽收
- 驗收依據：P08-AC24 通過（使用者尚未檢視）
- 交接：W0091 的變更未提交；W0090 已提交並推送至 `origin/feat/p08-evaluation-run`（848bee6），未合併

## W0092 P08 送驗，等待人工驗收

- 時間與工作者：2026-12-25T00:56+08:00，Claude Code（P08 送驗）
- 開工確認：使用者回覆「執行第 1 步，然後停止：P08 送驗，由使用者檢視兩輪成績」
- 任務與狀態：P08-T01～P08-T17 已落實，P08-AC01～P08-AC24 都有證據；P08 由進行中改為待驗收
- 規格確認：V1 沿用；需求、判定規則、門檻與驗收條件不變
- 影響階段：P08
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：更新階段狀態；操作清單第 7 節增加 4 個抽查案例，README 改為兩輪都已完成；程式與設定沒有修改。W0091 的「工作區」與關卡識別不一致，不能作為送驗證據，因此以相同程式重跑關卡，W0091 不改寫；P08 的契約測試由不適用更正為 CT-001 的實際結果
- 工作區：feat/p08-evaluation-run;head=f4c126d;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p08-evaluation-run;head=f4c126d;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T16:56:34.162406+00:00"}
- 驗證：`docs/evaluation-results.md` 兩輪比較表的 18 列與各自 `metrics.json` 逐格相同；43 個調參來源與 40 個測試來源沒有重疊；兩輪失敗皆為 0，`is_tuning_verified` 皆為 `true`。`quality.py --project` 六項檢查通過：Python 556 項（319.68 秒）、Node 226 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome；工作區的變更只有文件
- 已知限制：誤報與漏判案例由 AI 核對，尚無人工抽查；正式版 Chrome、Edge 的 P08 前端修改未由 AI 實測
- 人工決定：未簽收；未授權提交、推送與合併
- 驗收依據：P08-AC01～P08-AC24 的證據見階段檔第 3 章
- 人工步驟：依 `tests/manual/evaluation_checklist.md` 第 7 節檢視兩輪成績並抽查案例，回覆「P08 驗收通過」或列出有問題的項目
- 交接：W0092 的變更未提交；W0091 已提交並推送至 `origin/feat/p08-evaluation-run`（f4c126d），未合併。未取得確認前不得標記已完成或開始 P09

## W0093 P08 人工驗收通過

- 時間與工作者：2026-12-25T00:59+08:00，Claude Code（人工驗收登記）
- 任務與狀態：P08-T01～P08-T17 已全部完成；P08-AC01～P08-AC24 已人工驗收通過；P08 由待驗收改為已完成
- 開工確認：P08 沿用 W0039 的開工授權；本次人工決定不包含 P09 開工、提交、推送或合併授權
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P01、P02、P04、P05、P06、P07、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-004、CR-005、CR-006、CR-007、CR-008、CR-009、CR-010
- 變更與原因：依使用者明確回覆登記簽收，等待 P08 驗收的 7 個案件一併結案；無程式變更
- 工作區：feat/p08-evaluation-run;head=f4c126d;working_tree=modified（只有文件）
- 驗證：程式、測試、設定與契約檔與 W0092 相同；品質檢查沿用 W0092，本次僅文件變更，未重跑專案檢查；文件同步與一致性檢查通過
- 人工決定：通過
- 驗收依據：使用者於 2026-12-25 明確回覆「P08 驗收通過」；回覆未附抽查案例的操作結果、瀏覽器或作業系統資訊，W0092 所列的已知限制仍然成立
- 交接：W0092、W0093 的變更未提交；`feat/p08-evaluation-run` 尚未合併至 `main`。P09 仍為待開始，未取得開工授權不得實作

## W0094 P07 登記 CR-011，結果頁改版待重驗

- 時間與工作者：2026-12-25T01:17+08:00，Claude Code（CR-011 登記）
- 開工確認：使用者看過樣張後選定左右排法，要求直接採用，並要求修正程式碼審查的 15 項發現；本次回覆「併入並補紀錄」。不包含 P09 開工、本次文件的提交、推送與合併至 `main` 的授權
- 任務與狀態：CR-011 的程式與自動檢查完成，由實作中改為待驗收；新增 P09-T06、P09-AC06、P09-AC07，皆未執行。P07 維持已完成並保留 W0038 簽收，P09 維持待開始
- 規格確認：V1 沿用；依 CR-011 修訂 R07 的呈現方式與第 5 章畫面，其餘需求不變
- 影響階段：P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-011
- 變更與原因：使用者反映分析後影片與資料無法同時看到，講解時要來回捲動，因此結果頁改為左右兩欄。前端變更已提交為 7cc6a27、1fa807f；04212af 併入 `main` 的 P08 紀錄，沒有衝突，只有文件變更。P08 測試期間為避免共用紀錄衝突而延後登記，本次補上規格、階段、追溯與案件狀態。依階段順序，P08 簽收後不能重開 P07，因此重驗任務列在 P09
- 工作區：feat/p07-side-by-side;head=04212af;working_tree=clean;python=3.12.3;torch=2.7.1;device=cpu;ffmpeg=7.1
- 關卡結果：{"baseline":"feat/p07-side-by-side;head=04212af;working_tree=clean;python=3.12.3;torch=2.7.1;device=cpu;ffmpeg=7.1","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-24T17:17:05.209114+00:00"}
- 驗證：`quality.py --project` 六項檢查通過：Python 556 項、Node 254 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome；關卡開始時已追蹤的檔案沒有修改，執行期間與之後只改文件。合併前以無頭 Chrome 載入實際頁面與測試影片，分析結果直接餵給頁面，在 1280×640、1280×680、1440×900、2560×1300 不需捲動，標記、警告、焦點框與視窗按鍵符合預期，沒有主控台錯誤
- 驗證失效：P07-AC01～P07-AC08 的瀏覽器證據（W0037、W0038）以舊畫面取得，不能用來證明新畫面；重驗見 P09-T06
- 已知限制：尚未透過實際服務操作新畫面，正式版 Chrome、Edge 未測。這台 Mac 沒有安裝 `ffmpeg`、`ffprobe`，測試使用 `imageio_ffmpeg` 附的 FFmpeg 7.1；Python 為 3.12.3，專案目標為 3.11；Flask 為 3.1.2，`requirements.txt` 固定為 3.1.3
- 人工決定：排法已核准；新畫面未簽收
- 驗收依據：無，P09-AC06、P09-AC07 未測
- 人工步驟：取得啟動服務與 P09 的授權後，依 `tests/manual/frontend_checklist.md` 在 Chrome、Edge 逐項操作並填寫結果
- 交接：W0094 的文件變更未提交；04212af 未推送，`origin/feat/p07-side-by-side` 停在 1fa807f，尚未合併至 `main`。`experiments/output_test`、`output_test_mini`、`output_test_mini_repeat`、`output_test_repeat`、`output_tune`、`output_tune_mini` 是先前的評估輸出，未追蹤，不提交

## W0095 P09 開工

- 時間與工作者：2026-12-25T13:45+08:00，Claude Code（P09 實作）
- 開工確認：P09 使用者於 2026-12-25 明確回覆「授權 P09 開工」，核准 P09-T01～P09-T06 與 P09-AC01～P09-AC07 的工作範圍；不包含提交、推送、合併，也不包含在電腦上安裝軟體
- 任務與狀態：P09 由待開始改為進行中；先做沒有前置任務的 P09-T01、P09-T03
- 規格確認：V1 沿用，未變更需求與驗收條件
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：依使用者授權登記開工；尚未修改程式。W0094 交接寫的「未提交、未推送、尚未合併」已過時，該批變更已提交為 f0a27dc 並在 `main` 與 `origin/main`
- 工作區：feat/p09-delivery;head=f0a27dc;working_tree=modified（只有文件）
- 驗證：`sync.py --ready` 結構檢查通過，無阻塞；W0094 的關卡之後只有文件變更（04212af 到 f0a27dc）。Ruff、Ruff format 與 Node 254 項在本機重跑通過，pytest 只清點為 556 項，未重跑
- 人工決定：核准開工
- 驗收依據：P09-AC01～P09-AC07 尚未執行
- 交接：變更未提交。工作區另有未追蹤的 `feature-pilot/`（Skill 說明檔，2026-12-25 13:15 出現），不是本階段的產出，未修改也不提交

## W0096 P09 完成 README 與依賴複查

- 時間與工作者：2026-12-25T13:52+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權
- 任務與狀態：P09-T01、P09-T03 完成；P09 維持進行中，目前任務改為 P09-T02
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P02、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：README 改寫狀態、環境需求、安裝步驟與已知限制，新增各平台實測狀態、硬體需求與分析時間，移除「待確認」與過期說明。`node --test tests/js/` 在 Node 24 會以找不到模組失敗，README、AGENTS.md、SPEC 第 9 章與 P09 改為 `quality.json` 使用的 `node --test "tests/js/*.test.js"`。SPEC 追溯表的「真實 CUDA 未測」依 P08 的評估結果更正。程式與設定沒有修改
- 工作區：feat/p09-delivery;head=f0a27dc;working_tree=modified;python=3.12.3;torch=2.7.1;device=cpu;ffmpeg=7.1;node=24.15.0
- 驗證：`pip-audit` 三份：Pillow 1 項、PyTorch 9 項、pytest 1 項，與 W0047 相同，沒有新漏洞。以 pip 模擬安裝解析 Python 3.11 的 Windows、macOS 依賴，版本與授權清單一致。RAFT 權重的 SHA-256 與紀錄相同，Chart.js 檔案自 8e1410e 後未變。Intel Mac 找不到 PyTorch 2.7.1；Linux x86_64 可解析，未安裝。M3 Pro 以 CPU 分析 1280×720、30 FPS、10 秒合成影片需 42.4 秒。品質檢查分組同時執行：pytest 556 項（tests/detectors 200、tests/experiments 與根目錄測試 249、tests/api 與 tests/contracts 107）、Node 254 項、Ruff、Ruff format、Biome 全部通過
- 已知限制：沒有以 `quality.py --project` 產生關卡結果，送驗前須在最終版本重跑。量測使用 Python 3.12.3，不是專案指定的 3.11。這台 Mac 虛擬環境的 `ffprobe` 是指向 `ffmpeg` 的連結，`check_env` 只看能否執行，因此誤報為可用；是否讓檢查核對工具名稱待使用者決定。RULES.md 的適用矩陣與 LOCAL-01 仍寫 `node --test tests/js/`，屬規則條文，未修改，實際關卡依 `quality.json`
- 人工決定：無
- 驗收依據：P09-AC02 的 README 標示與稽核部分有證據，待 P09-T02 更新平台狀態後再勾選；其餘未執行
- 交接：變更未提交。P09-T02 需要 Python 3.11 與 FFmpeg；這台 Mac 的 Homebrew 不認得 macOS 26，須先更新。`feature-pilot/` 仍為未追蹤，不提交

## W0097 P09 準備展示影片

- 時間與工作者：2026-12-25T14:15+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者要求先準備兩部展示影片，各含原版與 3 部處理版，並說明動手腳的位置
- 任務與狀態：P09-T04 的影片素材先行準備，任務不勾選；目前任務仍為 P09-T02
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：這台 Mac 沒有實拍影片，素材網站的條款不允許單獨公開影片，因此以程式繪製兩個固定鏡頭場景。影片、答案、雜湊與產生程式都在 `datasets/demo_showcase`，不進版本控制；專案程式與設定沒有修改
- 工作區：feat/p09-delivery;head=f0a27dc;working_tree=modified;python=3.12.3;torch=2.7.1;device=cpu
- 驗證：8 部影片重新解碼後，每一幀都與預定的來源影格相符；重新產生的檔案雜湊相同。動手腳的位置在分析前固定，之後未調整。以 `python -m detectors.analyzer` 分析：刪幀 9 處，Farneback＋SSIM 找到 8 處、RAFT Small＋SSIM 找到 7 處；凍結 6 處全部找到，其中 3 處起點晚 4～7 幀；兩部原版與所有處理版都沒有誤報。漏掉的是 `room_edit2.mp4` 的刪 5 幀（兩種方法）與刪 15 幀（RAFT），原因是位移未超過門檻
- 已知限制：繪製影片比實拍乾淨，成績不能代表系統準確率。尚未在網頁上傳與播放這 8 部影片
- 人工決定：無；採用繪製影片或改用自錄影片待使用者決定
- 驗收依據：無，P09-T04 未完成
- 交接：文件變更未提交。`datasets/demo_showcase` 只存在這台 Mac，換電腦須另外複製

## W0098 P09 macOS 新環境與斷網實測

- 時間與工作者：2026-12-25T14:56+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者要求執行 P09-T02 的 macOS 部分，包含安裝 Python 3.11 與 FFmpeg，做完後停止
- 任務與狀態：P09-T02 的 macOS 部分完成，Windows 未執行，任務不勾選
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：README 更新 macOS 實測狀態，並加入 Homebrew 安裝方式與找不到指令時的處理；`THIRD_PARTY_NOTICES` 註明 filelock 在 macOS 的實際版本。程式、測試與設定沒有修改。這台 Mac 的 Homebrew 由 2024-08 的版本更新為 7.0.22，新增 Python 3.11.18、FFmpeg 9.1 與其相依套件；預設的 `python3` 仍是 3.12.3
- 工作區：feat/p09-delivery;head=f0a27dc;working_tree=modified;python=3.11.18;torch=2.7.1;device=cpu
- 驗證：從 GitHub 重新 clone（f0a27dc），使用空白的家目錄，依 README 第 3～7 步的指令安裝，全部結束碼 0，`check_env` 正常。封鎖外部網路後，以 Chrome 159 無介面模式分析 `street_edit3.mp4`：32 秒完成，三處事件與答案一致，曲線有繪出，外部請求 0 個，主控台沒有錯誤。分析中取消約 1 秒完成，上傳途中取消 0.2 秒，暫存影片都已清除。分析中與上傳中按 Ctrl+C 都在 1 秒內結束，沒有殘留程序或資料夾；前次強制結束留下的資料夾在下次啟動時清除。移走權重後顯示準備指令，沒有自動下載。新環境自動測試：pytest 556 項、Node 254 項、Ruff、format、Biome 全部通過。截圖在 `experiments/output/p09_macos`，不進版本控制
- 已知限制：以系統沙箱封鎖伺服器的外部連線，並讓 Chrome 無法解析外部網址，沒有實際關閉 Wi-Fi。沒有以 `quality.py --project` 產生關卡結果。原專案資料夾的 `.venv` 仍是 Python 3.12.3，`ffprobe` 仍是 `ffmpeg` 的連結。這台 Mac 的 `~/.zprofile` 沒有 Homebrew 路徑，未代為修改
- 人工決定：使用者同意安裝 Python 3.11 與 FFmpeg
- 驗收依據：P09-AC01、P09-AC05 有 macOS 證據，待 Windows 實測；人工驗收未確認
- 交接：變更未提交。下一步由使用者在 Windows 實測；P09-T04、P09-T05 的前置仍未完成

## W0099 P09 README 新增自製測試影片步驟

- 時間與工作者：2026-12-26T14:08+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者要求在 README 說明如何用 `generate_test.py` 製作測試影片，供老師試用
- 任務與狀態：補充 P09-T01 的 README，任務維持完成；目前任務仍為 P09-T02
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`README.md` 新增「自己製作測試影片」，包含拍攝條件、轉檔、產生版本、上傳與核對答案；程式、測試與設定沒有修改
- 工作區：feat/p09-delivery;head=f0a27dc;working_tree=modified;python=3.12.3;torch=2.7.1;device=cpu
- 驗證：在另一份 clone 取出 README 的 macOS 指令原樣執行。輸入是由展示影片轉成的模擬手機影片（直拍旋轉、HEVC 10 位元、變動幀率、含聲音），轉檔與產生 7 個版本共約 18 秒，畫面方向正確。分析正常版、刪 30 幀與凍結 30 幀，位置與答案完全相同，正常版沒有誤報。`--seed 7` 會改變位置；輸出資料夾已有內容時顯示說明並停止
- 已知限制：沒有使用真的手機影片，Windows 指令未執行。繪製畫面的結果不能代表實拍成績。只改 README 與專案文件，沒有重跑自動測試
- 人工決定：無
- 驗收依據：無，人工驗收未確認
- 交接：變更未提交。Windows 實測時一併照這段步驟執行一次

## W0100 P09 提交並推送文件變更

- 時間與工作者：2026-12-26T14:16+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「先幫我commit push」，核准提交目前的文件變更並推送到 `feat/p09-delivery`，不包含合併到 `main`
- 任務與狀態：P09-T01、P09-T03 完成，P09-T02 的 macOS 部分完成；目前任務仍為 P09-T02
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：提交 W0095～W0100 的 18 個文件，沒有程式、測試、設定或影片
- 工作區：feat/p09-delivery;parent=f0a27dc;提交編號以 Git 紀錄為準
- 驗證：Ruff、format、Biome、Node 254 項與文件同步檢查通過；新增內容沒有機密、電子郵件或本機路徑。沒有程式變更，未重跑 pytest，最近一次完整通過為 W0098
- 已知限制：合併到 `main` 前須執行完整品質關卡（LOCAL-01）
- 人工決定：使用者授權提交與推送；未授權合併
- 驗收依據：無，人工驗收未確認
- 交接：Windows 實測前以 `git clone -b feat/p09-delivery` 取得這個分支。`datasets/demo_showcase` 與 `experiments/output/p09_macos` 不在版本控制內，只存在這台 Mac

## W0101 P09 合併文件變更到 main

- 時間與工作者：2026-12-26T14:22+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「幫我合併到main吧」，核准補上合併紀錄、把 `feat/p09-delivery` 合併到 `main`，並推送兩個分支
- 任務與狀態：P09 進行中，任務與驗收不變；目前任務仍為 P09-T02
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：組員要用專案製作簡報與報告，先讓 `main` 取得新版 README 與文件。和 `main` 的差異只有文件，以快轉方式合併
- 工作區：feat/p09-delivery;parent=d986af3;提交編號以 Git 紀錄為準
- 驗證：在 d986af3 執行 `quality.py --docs` 與 `quality.py --project`，文件檢查與 6 項專案檢查全部通過（LOCAL-01）；之後只新增這筆紀錄，並重跑文件檢查
- 已知限制：這次檢查使用 Python 3.12.3，Python 3.11 的完整測試結果見 W0098。結果頁尚未在正式版 Chrome、Edge 重驗，Windows 尚未斷網實測，畫面與 README 仍可能小改
- 人工決定：使用者授權提交、合併與推送；不是 P09 驗收簽收
- 驗收依據：無，人工驗收未確認
- 交接：後續工作仍在 `feat/p09-delivery` 進行，合併前另取授權

## W0102 P09 Windows 新環境與斷網實測

- 時間與工作者：2026-12-28T08:58+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「執行第 2 步，然後停止：P09-T02 Windows 新環境依 README 安裝，斷網完成分析與取消」；不包含提交、推送與合併
- 任務與狀態：P09-T02 完成，P09-AC01、P09-AC02、P09-AC05 有證據；P09 維持進行中，目前任務改為 P09-T04
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：README 更新 Windows 實測狀態、磁碟用量與分析時間，並說明 Ctrl+C 時的 `forrtl` 訊息；`THIRD_PARTY_NOTICES` 註明 filelock 在 Windows 也是 4.6.1。程式、測試與設定沒有修改
- 工作區：feat/p09-delivery;head=2c3b23f;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cpu;device=cpu;os=Windows 11
- 驗證：從 GitHub 重新 clone（2c3b23f），使用空白的家目錄並停用 pip 快取，依 README 第 2～7 步的指令安裝，全部結束碼 0，約 3 分鐘。封鎖外部連線後，以 Chrome 159 無介面模式操作頁面：刪 30 幀的影片（120 幀）29.7 秒完成，Farneback 標出的位置與答案相同，RAFT Small 沒有標出；凍結 30 幀的影片（150 幀）35.2 秒完成，區間與答案相同；曲線有繪出，頁面與伺服器的外部連線皆為 0，主控台沒有錯誤，瀏覽器沒有儲存資料。分析中取消兩次與上傳途中取消都約 1 秒完成，暫存影片都已清除，可立即重新分析。閒置、分析中與上傳中按 Ctrl+C 都在 2 秒內以結束碼 0 結束，沒有殘留程序或資料夾。強制結束主程序後，分析子程序自行結束，留下的影片在下次啟動時清除。移走權重後顯示準備指令，沒有下載。README「自己製作測試影片」的 Windows 指令可產生 7 個版本。新環境自動測試分組執行：pytest 556 項、Node 254 項、Ruff、format、Biome 全部通過
- 已知限制：沒有實際關閉網路。伺服器以 Python 稽核掛鉤阻擋外部連線與網域查詢，並定期檢視程序的 TCP 連線；原生程式庫的極短連線可能看不到。Chrome 以參數停止解析外部網址。沒有系統管理員權限，未使用防火牆。Python 3.11、FFmpeg 為電腦原有，未重裝。未測 CUDA 版（磁碟只剩約 5 GB）與 Edge。分析中按 Ctrl+C 會多印 `forrtl: error (200)` 英文訊息，來自 PyTorch 使用的 Intel 程式庫，不影響結束與清理。沒有以 `quality.py --project` 產生關卡結果。W0044 記錄的 300 幀 182 秒與這次的 49.4 秒不同，原因未查
- 人工決定：無
- 驗收依據：P09-AC01、P09-AC02、P09-AC05 通過自動操作驗證；人工驗收未確認
- 交接：變更未提交。`datasets/demo_showcase` 在這台 Windows 只有產生程式 `make_demo.py`，沒有 8 部展示影片，須從製作用的 Mac 複製或重新產生。截圖與量測結果在 `experiments/output/p09_windows`，不進版本控制；測試用的 clone 已刪除。P09-T04 前先決定展示影片的來源；P09-T05、P09-T06 可以開始

## W0103 P09 更正展示影片的存放位置

- 時間與工作者：2026-12-28T08:58+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權
- 任務與狀態：P09 進行中，任務與驗收同 W0102；目前任務仍為 P09-T04
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：核對後發現這台 Windows 的 `datasets/demo_showcase` 只有產生程式 `make_demo.py`，更正階段檔「停在」與 W0102 交接的說明，避免接手者誤以為影片已在本機。沒有程式變更
- 工作區：feat/p09-delivery;head=2c3b23f;working_tree=modified（只有文件）
- 驗證：文件同步與一致性檢查通過；實測結果沿用 W0102
- 人工決定：無
- 驗收依據：無，人工驗收未確認
- 交接：W0102、W0103 的變更未提交

## W0104 P09 端到端回歸與品質關卡

- 時間與工作者：2026-12-28T09:47+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「執行第 1 步，然後停止：P09-T05 端到端回歸：§8.1 全清單、人工腳本、品質關卡重跑」；不包含提交、推送與合併
- 任務與狀態：P09-T05 完成，P09-AC03、P09-AC04 有證據；P09 維持進行中，P09-T04、P09-T06 未完成，尚未送驗
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-002
- 變更與原因：只登記檢查結果，程式、測試與設定沒有修改。使用者的展示影片尚未準備好，因此先做前置已完成的 P09-T05
- 工作區：feat/p09-delivery;head=2c3b23f;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p09-delivery;head=2c3b23f;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-28T01:46:50.145975+00:00"}
- 驗證：以真實伺服器和 Chrome、Edge 159 無介面模式自動操作。錯誤碼：27 個代碼都顯示對應的繁中訊息，沒有例外字串、堆疊或路徑；壞檔直接上傳，瀏覽器會先擋下或頁面不會送出的情況則改寫請求或回應。人工腳本：第 1～6 節的步驟在兩個瀏覽器都通過，其中逐幀步驟以 25、30、29.97 FPS 幀號片比對畫面實際影像與 FFmpeg 解出的影格，編號與畫面一致。取消與中斷：上傳中、模型準備中、分析中取消（含連按兩次），關閉分頁、強制關閉瀏覽器、重新整理、切斷連線與回應無法解析後，暫存影片都已清除並可再次分析，取消約 1～2 秒。§8.1 其他項目：純 CPU 分析完成；兩種方法結果不一致時標明由哪一種標出；光流失敗時不顯示「未發現明顯異常」；顯示卡失敗時說明已改用 CPU；整段靜止顯示無法可靠判斷；缺少 FFmpeg 時環境檢查有提示；凍結到片尾、邊界接點、零 MAD 與相鄰候選合併由自動測試涵蓋；離線與新環境見 W0098、W0102。`quality.py --project` 六項通過：pytest 556 項、Node 254 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome
- 已知限制：瀏覽器由程式操作，不是人工驗收；從檔案總管拖曳、右鍵另存圖片與觀感須由 P09-T06 人工確認。各組檢查使用不同連接埠並行，只覆寫連接埠；光流與顯示卡失敗以注入錯誤模擬。`CLEANUP_FAILED` 第一次沒有觸發，原因是測試佔用檔案的時間太短，延長後通過；凍結到片尾的步驟原先預期按鈕名稱有誤，依規則更正後通過。觀察：以代理讓上傳停住但不斷線時，伺服器 15 秒後清除影片，頁面仍停在「上傳中」，按取消可立即離開；本機連線通常不會發生，未修改，是否處理待使用者決定
- 人工決定：無
- 驗收依據：P09-AC03、P09-AC04 通過自動操作與品質關卡；人工驗收未確認
- 交接：W0102～W0104 的變更未提交。逐項結果、截圖與操作腳本在 `experiments/output/p09_t05`，不進版本控制。之後若修改程式，品質關卡與受影響的回歸項目須重跑

## W0105 P09 提交並推送實測與回歸紀錄

- 時間與工作者：2026-12-28T09:59+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「先幫我commit push」，核准提交目前的文件變更並推送到 `feat/p09-delivery`，不包含合併到 `main`
- 任務與狀態：P09-T01～P09-T03、P09-T05 完成；目前任務仍為 P09-T06
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：提交 W0102～W0105 的文件變更，沒有程式、測試、設定或影片
- 工作區：feat/p09-delivery;parent=2c3b23f;提交編號以 Git 紀錄為準
- 驗證：文件同步檢查通過；程式與 W0104 相同，品質關卡沿用 W0104
- 已知限制：合併到 `main` 前須依 LOCAL-01 確認品質關卡
- 人工決定：使用者授權提交與推送；未授權合併
- 驗收依據：無，人工驗收未確認
- 交接：`experiments/output/p09_windows` 與 `experiments/output/p09_t05` 不在版本控制內，只存在這台 Windows

## W0106 P09 正式版 Chrome、Edge 重驗結果頁

- 時間與工作者：2026-12-28T10:14+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「執行第 1 步，然後停止：P09-T06 在正式版 Chrome、Edge 重驗改版後的結果頁」；不包含提交、推送與合併
- 任務與狀態：P09-T06 的自動操作部分完成，待人工確認；P09-T06、P09-AC06、P09-AC07 不勾選，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：填寫 `tests/manual/frontend_checklist.md` 的結果、版本與待人工項目；程式、自動測試與設定沒有修改
- 工作區：feat/p09-delivery;head=6ee6a4f;working_tree=modified（文件與人工檢查表）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：以程式操作 Chrome 159.0.8154.113、Edge 159.0.4402.78 的實際視窗（W0104 為無介面模式），第 1～6 節在兩個瀏覽器都通過。P09-AC06：內容區 1280×640 時，以滑鼠與鍵盤選取 4 個事件（凍結 2 個、刪幀 2 個，其中 1 個是兩段影片的接合處）都不需捲動即可看到影片、曲線、事件與判斷依據；定格畫面標示的幀號與 FFmpeg 影格比對相符，和影片同一幀逐像素相同。P09-AC07：缺少的對照影格停用按鈕並說明原因；移除瀏覽器的影格回報功能後，影片與定格都顯示無法確認；起始時間為 0.5 秒的影片，從第 149 幀跳到第 298 幀時瀏覽器停在第 285 幀，頁面顯示警告，沒有標為相符；「方法與影片資訊」開著時按空白鍵與方向鍵，影片不動。一般影片跳轉 34 次全部相符
- 已知限制：瀏覽器由程式操作，不是人工驗收；部分步驟的播放位置與速度由程式直接設定，沒有實際拖曳或點開選單。從檔案總管拖曳（1.1）、系統選檔視窗（1.5、6.1）、右鍵選單另存（2.8）與觀感（6.6）待人工確認。強制關閉瀏覽器的步驟第一次因操作腳本的變數名稱衝突沒有執行，更正後重跑通過
- 人工決定：無
- 驗收依據：無，人工驗收未確認
- 交接：W0106 的變更未提交。逐項結果、截圖與操作腳本在 `experiments/output/p09_t06`，不進版本控制。品質關卡沿用 W0104，程式沒有變更

## W0107 P09 接受結果頁重驗的自動操作結果

- 時間與工作者：2026-12-28T10:19+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；不包含提交、推送與合併
- 任務與狀態：P09-T06 完成，P09-AC06、P09-AC07 勾選；目前任務改為 P09-T04，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：檢查表 1.1、1.5、2.8、6.1、6.6 原本待人工操作，使用者了解各步未確認的部分後，決定接受 W0106 的自動操作結果
- 工作區：feat/p09-delivery;head=6ee6a4f;working_tree=modified（文件與人工檢查表）
- 驗證：文件同步檢查通過；實測結果沿用 W0106，品質關卡沿用 W0104，程式沒有變更
- 已知限制：從檔案總管拖曳、系統選檔視窗、右鍵選單另存與觀感沒有人工操作紀錄
- 人工決定：使用者 2026-12-28 回覆「接受自動結果」，範圍為 P09-T06 的上述 5 步，不是 P09 整階段驗收
- 驗收依據：P09-AC06、P09-AC07 依 W0106 的實測與本次決定；階段人工驗收未確認
- 交接：W0106、W0107 的變更未提交。P09-T04 須先決定展示影片來源；CR-011 維持待驗收，隨 P09 整階段驗收確認

## W0108 P09 提交並推送結果頁重驗紀錄

- 時間與工作者：2026-12-28T10:20+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「幫我COMMIT push吧」，核准提交目前的變更並推送到 `feat/p09-delivery`，不包含合併到 `main`
- 任務與狀態：P09-T01～P09-T03、P09-T05、P09-T06 完成；目前任務仍為 P09-T04
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：提交 W0106～W0108 的文件與人工檢查表，沒有程式、自動測試、設定或影片
- 工作區：feat/p09-delivery;parent=6ee6a4f;提交編號以 Git 紀錄為準
- 驗證：文件同步檢查通過；程式與 W0104 相同，品質關卡沿用 W0104
- 已知限制：合併到 `main` 前須依 LOCAL-01 確認品質關卡
- 人工決定：使用者授權提交與推送；未授權合併
- 驗收依據：無，階段人工驗收未確認
- 交接：`experiments/output/p09_t06` 不在版本控制內，只存在這台 Windows；P09-T04 等待決定展示影片來源

## W0109 P09 錄製 CPU 與 CUDA 速度比較影片

- 時間與工作者：2026-12-28T10:36+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者要求找一部 20 秒的影片，分別用 CPU 與 CUDA 分析並分開錄影，再上下並排比較速度
- 任務與狀態：P09-T04 新增一項展示素材，尚未完成；P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：更新 N06 的 Windows 速度數據；程式、測試與設定沒有修改
- 工作區：feat/p09-delivery;head=a54bab7;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：以「吊橋行人」剪成 1280×720、25 FPS、20 秒、500 幀並含 1 處刪 30 幀的影片，兩種裝置依序執行。從按下開始分析到顯示結果：CPU（Ryzen 7 2700X）107.4 秒，CUDA（RTX 5060 Ti）47.9 秒，約 2.2 倍；RAFT 每秒 5.39 對與 15.21 對，約 2.8 倍；Farneback 兩次都用 CPU，每秒約 82 對。兩次都在 4.400 秒標出刪幀，兩種方法都有標出。不錄影的對照為 CPU 110.6 秒、CUDA 48.6 秒，錄影沒有拖慢分析。成品逐部完整解碼沒有錯誤，並抽查畫面
- 已知限制：每種裝置只錄 1 次，數字只代表這台電腦與這部影片；瀏覽器以無介面模式錄頁面，旁邊的計時由程式依紀錄時間加上；CPU 執行以環境變數隱藏顯示卡
- 人工決定：無
- 驗收依據：無，人工驗收未確認
- 交接：成品與腳本在 `datasets/demo_showcase/cpu_vs_cuda`，不進版本控制。來源為 Pixabay 評估影片，依 D18 不放上公開雲端。W0109 的變更未提交

## W0110 P09 記錄速度比較結果與雲端放置方式

- 時間與工作者：2026-12-28T10:47+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者要求把比較影片放在雲端、速度差異、數字適用範圍與只快 2.2 倍的原因寫入文件
- 任務與狀態：P09-T04 進行中，不勾選；P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：新增 `docs/speed-comparison.md` 並由 README 連結；`docs/video-sources.md`、`tests/manual/evaluation_checklist.md` 原本規定評估影片的版本不放上雲端，依使用者決定加註例外，SPEC 新增 D23
- 工作區：feat/p09-delivery;head=a54bab7;working_tree=modified（只有文件）
- 驗證：文件中的數字與 W0109 的原始紀錄核對一致；文件同步檢查通過
- 已知限制：雲端連結尚未提供，文件標為待補；影片是否已上傳未確認
- 人工決定：使用者決定只保留 4 倍速版並放在雲端資料夾，請組員下載；取代 W0109「不放上公開雲端」的說明
- 驗收依據：無，人工驗收未確認
- 交接：使用者上傳後提供連結再補上。其他版本仍在本機 `datasets/demo_showcase/cpu_vs_cuda`，沒有刪除。W0109、W0110 的變更未提交

## W0111 P09 提交並推送速度比較文件

- 時間與工作者：2026-12-28T10:48+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者回覆「提交並推送」，核准提交目前的變更並推送到 `feat/p09-delivery`，不包含合併到 `main`
- 任務與狀態：P09-T04 進行中，不勾選；P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：提交 W0109～W0111 的文件變更，沒有程式、測試程式、設定或影片
- 工作區：feat/p09-delivery;parent=a54bab7;提交編號以 Git 紀錄為準
- 驗證：文件同步檢查通過；程式與 W0104 相同，品質關卡沿用 W0104
- 已知限制：合併到 `main` 前須依 LOCAL-01 確認品質關卡
- 人工決定：使用者授權提交與推送；未授權合併
- 驗收依據：無，人工驗收未確認
- 交接：`docs/speed-comparison.md` 的雲端連結待使用者提供；P09-T04 的案例影片來源待決定

## W0112 P09 展示案例、錄影與流程

- 時間與工作者：2026-12-28T11:47+08:00，Claude Code（P09 實作）
- 開工確認：P09 沿用 W0095 的開工授權；使用者同意準備 5 部案例（包含刪 5 幀的第 5 部）並錄製可直接播放的影片，現場由使用者選一部操作；之後要求錄影用 GPU
- 任務與狀態：P09-T04 完成，P09 的任務全部完成；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：新增 `docs/demo-guide.md`（檔案、答案表、7 分鐘安排、展示前檢查、問答與來源）並由 README 連結；SPEC 新增 D24
- 工作區：feat/p09-delivery;head=bde75ec;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：5 部案例各以 CPU、GPU 分析一次，偵測結果相同並與答案表相符。錄影用真實頁面與 GPU 分析，5 段都能完整解碼，抽查畫面與字幕正確，瀏覽器主控台沒有錯誤；分析實際需 26～32 秒
- 已知限制：案例與修改位置為了展示而挑選，試過 19 種剪法：刪 5 幀在 4 個位置中有 3 個至少被一種方法找到，選用的是正式測試漏掉的位置；凍結從第 90、105 幀開始時只標出部分區間，選用標示完整的位置。瀏覽器在背景執行，游標與字幕由程式加上。展示用的 Mac 沒有試跑，也沒有做過實際計時彩排
- 人工決定：使用者決定使用網路影片、15 幀、合併凍結與刪幀、保留第 5 部、錄影用 GPU
- 驗收依據：無，人工驗收未確認
- 交接：案例與錄影在 `datasets/demo_showcase` 的 `cases`、`recordings`，不進版本控制，只存在這台 Windows，須複製到展示用的 Mac。W0112 的變更未提交

## W0113 P09 重錄較短的展示操作影片

- 時間與工作者：2026-12-28T12:01+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求在畫面標示快轉倍數、每部最多約 30 秒並省略多餘動作
- 任務與狀態：P09-T04 維持完成，展示錄影換成新版；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：5 段錄影全部重錄，取代 W0112 的版本；分析段由快轉 6 倍改為 8 倍，左下方加上「快轉 8 倍中」與實際秒數，移除重播前後 3 秒等重複動作；更新 `docs/demo-guide.md` 的長度與 7 分鐘安排
- 工作區：feat/p09-delivery;head=bde75ec;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：5 段長度為 21.5、27.2、22.9、20.1、22.4 秒，都能完整解碼；抽查畫面，標示沒有擋到內容；偵測結果與答案表相同，瀏覽器主控台沒有錯誤；分析實際需 27～33 秒
- 已知限制：同 W0112，展示用的 Mac 沒有試跑，也沒有做過實際計時彩排。案例 5 的錄影中，結果頁剛出現時曲線圖寬度短暫超出版面約 0.3 秒後自動恢復，不影響偵測結果；原因未查，程式未修改
- 人工決定：使用者決定標示快轉倍數並縮短影片
- 驗收依據：無，人工驗收未確認
- 交接：新版錄影在 `datasets/demo_showcase/recordings`，不進版本控制，須複製到展示用的 Mac。W0112、W0113 的變更未提交

## W0114 P09 補充展示案例的重點與漏抓原因

- 時間與工作者：2026-12-28T13:06+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求文件補上展示影片要抓什麼、有沒有漏抓與原因
- 任務與狀態：P09-T04 維持完成；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`docs/demo-guide.md` 新增「每部要抓什麼、有沒有漏抓」，列出刪幀位置的實測值與門檻
- 工作區：feat/p09-delivery;head=bde75ec;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：重新分析案例 2、3、5 並讀出刪幀位置的數值，偵測結果與答案表相同；對照 `detectors/events.py`，刪幀條件為結構變化與光流位移同時超過門檻
- 已知限制：說明的是這幾個位置為何沒有過門檻，不能直接套用到其他影片
- 人工決定：無
- 驗收依據：無，人工驗收未確認
- 交接：W0112～W0114 的變更未提交

## W0115 P09 展示資料夾與手冊進版本控制

- 時間與工作者：2026-12-28T13:13+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求把 `datasets/demo_showcase` 連同展示手冊上傳，讓製作簡報的組員直接把影片放進去
- 任務與狀態：P09-T04 維持完成；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：手冊由 `docs/demo-guide.md` 移到 `datasets/demo_showcase/README.md`，只留一份；`.gitignore` 改為只放行該手冊與 `cases`、`recordings`、`cpu_vs_cuda` 的 `.gitkeep`；README 更新連結與說明；`docs/video-sources.md` 的例外加入展示案例與錄影；SPEC 新增 D25
- 工作區：feat/p09-delivery;head=bde75ec;working_tree=modified（文件與 .gitignore）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：以 `git add --dry-run` 確認該資料夾只加入手冊與 3 個 `.gitkeep`，影片、腳本與其他資料集仍被忽略；手冊的相對連結都指向存在的檔案
- 已知限制：分支尚未合併到 main，組員須取得 `feat/p09-delivery` 才看得到這個資料夾
- 人工決定：使用者決定展示影片放在雲端供組員下載，並要求上傳展示資料夾；據此提交並推送 W0112～W0115，合併到 main 未授權
- 驗收依據：無，人工驗收未確認
- 交接：`make_demo.py` 是未採用的繪製版產生程式，仍只在本機。影片由使用者自行上傳到雲端

## W0116 P09 註明展示資料夾的用途

- 時間與工作者：2026-12-28T13:18+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求註明該資料夾是展示與上台報告用，和專案程式無關
- 任務與狀態：P09-T04 維持完成；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`datasets/demo_showcase/README.md` 開頭與 `README.md` 的手冊連結加上用途說明，避免誤以為執行程式需要這些影片
- 工作區：feat/p09-delivery;head=4492322;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：搜尋版本控制內的程式與設定，沒有任何一處引用 `demo_showcase`
- 已知限制：無
- 人工決定：使用者授權提交並推送 W0116，合併到 main 未授權
- 驗收依據：無，人工驗收未確認
- 交接：W0116 隨本次提交推送到 `feat/p09-delivery`

## W0117 P09 補充展示影片資料夾的說明

- 時間與工作者：2026-12-28T13:24+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求在手冊寫明 `cases` 是現場操作要分析的檔案、`recordings` 是加速過的預錄操作
- 任務與狀態：P09-T04 維持完成；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`datasets/demo_showcase/README.md` 的「檔案」一節說明兩個資料夾的內容、用途與編號對應，讓製作簡報的組員知道該用哪一種
- 工作區：feat/p09-delivery;head=85a1e0e;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：說明與實際檔案、答案表及錄影長度相符
- 已知限制：無
- 人工決定：使用者授權提交並推送 W0117，合併到 main 未授權
- 驗收依據：無，人工驗收未確認
- 交接：W0117 隨本次提交推送到 `feat/p09-delivery`

## W0118 P09 決定授權檔姓名與 140 部評估的說法

- 時間與工作者：2026-12-28T13:32+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者看過兩個待決問題的說明後回覆「照建議」
- 任務與狀態：P09 的任務維持全部完成；尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：SPEC 新增 D26（姓名與分工只寫在簡報，`LICENSE` 不變）與 D27（E4 由 P08 兩輪評估涵蓋），移除兩項待決問題
- 工作區：feat/p09-delivery;head=d076e77;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：數量與兩輪的 `manifest.json` 及 `docs/evaluation-results.md` 相符：第一輪測試組 33 個來源、231 個版本，第二輪 40 個來源、280 個版本
- 已知限制：無
- 人工決定：使用者同意 D26、D27
- 驗收依據：無，人工驗收未確認
- 交接：剩下交付前健檢、展示用 Mac 試跑與 P09 簽收。W0118 的變更未提交

## W0119 P09 交付前健檢

- 時間與工作者：2026-12-28T13:38+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求「開始健檢」
- 任務與狀態：HC-001 完成，總狀態為注意；P09 的任務維持全部完成，尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-001
- 變更與原因：新增 `docs/ai/HEALTH.md`，更新 P09 的「停在」與「下一步」；程式、設定與規則條文沒有修改
- 工作區：feat/p09-delivery;head=d076e77;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：分組同時執行 `quality.json` 的檢查：pytest 556 項（tests/detectors 200、其他 249、tests/api 與 tests/contracts 107）、Node 254 項、Ruff、Ruff format、Biome 全部通過；三份 `pip-audit` 共 11 項，與既有結論相同；`pip check`、`python -m scripts.check_env` 正常。版本控制內沒有影片、權重或真實密鑰，文件的相對連結都有效
- 已知限制：沒有以 `quality.py --project` 產生單行關卡結果，W0104 之後程式沒有變更，關卡標記沿用；瀏覽器操作、平台安裝與正式評估沒有重做。系統暫存區有一個 10:17 留下的空資料夾 `frameguard-hd64675j`，伺服器被強制關閉所致，已確認下次啟動會自動清除
- 人工決定：無
- 驗收依據：無，人工驗收未確認
- 交接：等待使用者在展示用的 Mac 試跑，並決定過期文件是否更正。W0118、W0119 的變更未提交

## W0120 P09 更正健檢發現的過期文件

- 時間與工作者：2026-12-28T13:46+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者看過 HC-001 後回覆「更正」
- 任務與狀態：HC-001 的過期文件處理完成；P09 的任務維持全部完成，尚未送驗，P09 維持進行中
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P01、P02、P03、P04、P05、P06、P07、P08、P09
- 異動規則：TEST-01、TEST-02、JS-01、JS-02、JS-03、LOCAL-01
- 規則待辦：無
- 管理項目：HC-001
- 變更與原因：`RULES.md` 的適用矩陣與 LOCAL-01、`SPEC.md` 的現行條文改用 `quality.json` 實際執行的 `node --test "tests/js/*.test.js"`；`tests/manual/evaluation_checklist.md` 移除自錄並公開展示影片的備料；`docs/speed-comparison.md` 改註明連結由組長直接提供。只更正指令寫法，沒有增減規則要求，因此不需另外掃描專案
- 工作區：feat/p09-delivery;head=d076e77;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：新寫法執行 254 項全部通過，舊寫法在 Node 22.17.0 會失敗；程式與設定沒有修改，其餘檢查沿用 W0119
- 已知限制：P01～P08 階段檔與已結案的 CR 保留當時的指令寫法，屬歷史紀錄
- 人工決定：使用者同意更正 HC-001 列出的過期文件，並授權提交、推送 W0118～W0120；合併到 main 未授權
- 驗收依據：無，人工驗收未確認
- 交接：等待使用者在展示用的 Mac 試跑。W0118～W0120 隨本次提交推送到 `feat/p09-delivery`

## W0121 P09 修正 3 個小問題並重跑交付檢查

- 時間與工作者：2026-12-28T14:22+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者要求先推送現有文件，再修正這 3 個問題，並完整重跑測試到交付檢查
- 任務與狀態：新增並完成 P09-T07，P09-AC08、P09-AC09 有證據；P09 的任務全部完成，由進行中改為待驗收
- 規格確認：V1 沿用，需求與既有驗收條件不變；P09-T07 只修正實作
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-001、CR-002、CR-011
- 變更與原因：（1）`static/js/charts.js`：三張曲線原本同時可見時建立，互相擠壓，先以 60 像素高畫在 93 像素的外框內；改為逐張單獨顯示再建立。（2）`static/js/session.js`、`static/js/app.js`：上傳停住時，瀏覽器收不到伺服器 15 秒後的回應，頁面不會結束；改為 45 秒沒有進度就停止傳送、確認清理並說明原因，離開頁面時取消計時。（3）`scripts/check_env.py`：只看能否執行，改為核對版本資訊開頭的程式名稱。測試先加入並確認失敗；`tests/js/dom_double.js` 的等待改用真實計時器，讓測試可以模擬時間
- 工作區：feat/p09-delivery;head=83be7da;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"feat/p09-delivery;head=83be7da;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-28T06:20:10.930443+00:00"}
- 驗證：六項品質關卡通過：pytest 559 項、Node 260 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome。曲線：Chrome、Edge 各 2 部案例，修正前每部有 2 個影格尺寸不符，修正後 0 個，切換曲線正常。上傳停住（Chrome、Edge）：伺服器 15 秒清除影片，頁面 45 秒顯示原因並可重新分析，中途按取消仍顯示已取消；199 MiB 的影片約 0.9 秒傳完，沒有被停止。環境檢查：正常環境結束碼 0，把 `ffmpeg` 放成 `ffprobe` 時結束碼 1 並列出路徑。端到端回歸：27 個錯誤碼與顯示卡失敗改用 CPU 等 31 項、正式版 Chrome 與 Edge 視窗的人工腳本各 91 項、連線切斷與格式錯誤 9 項、純 CPU 與兩種方法不一致 4 項全部通過，伺服器正常結束後沒有殘留資料夾；刻意強制關閉的那一項只留下沒有影片的空資料夾，由下次啟動清除。三份 `pip-audit` 共 11 項，與第 7 章已處理的項目相同；`pip check` 正常
- 已知限制：瀏覽器由程式操作，不是人工驗收。上傳停住以代理模擬。上傳時限為固定 45 秒，200 MiB 約需每秒 4.4 MiB 以上，本機連線遠高於此。平台安裝沿用 W0098、W0102，macOS 沒有用修正後的程式重跑
- 人工決定：使用者看過結果後授權提交並推送 W0121 的變更；合併到 main 未授權
- 驗收依據：P09-AC01～P09-AC09 都有證據；人工驗收未確認
- 交接：W0121 的變更隨本次提交推送到 `feat/p09-delivery`。逐項結果與截圖在 `experiments/output/p09_t07`，不進版本控制。等待使用者在展示用的 Mac 試跑並回覆驗收結果

## W0122 P09 展示用的 Mac 試跑案例 2 相符

- 時間與工作者：2026-12-28T14:39+08:00，Claude Code（P09 實作）
- 開工確認：沿用 W0095 的開工授權；使用者回報試跑結果
- 任務與狀態：P09 的任務維持全部完成，維持待驗收
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-001
- 變更與原因：更新 P09 的「停在」與「下一步」、HC-001 的後續處理、SPEC 的 R10 證據，以及展示手冊的 Mac 測試狀態；程式、設定與測試沒有修改
- 工作區：feat/p09-delivery;head=c5af388;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：使用者對「在展示用的 Mac 上，案例 2 的試跑結果符合預期嗎」回覆「結果相符」；預期為凍結第 74～89 幀、第 209 與 210 幀之間疑似刪幀，且頁面不需捲動。程式沒有變更，品質關卡與契約測試沿用 W0121
- 已知限制：這是使用者的回報，沒有截圖；使用者沒有提供等待時間與 Mac 上的程式版本。其他 4 部案例沒有在 Mac 上的結果
- 人工決定：無；合併到 main 未授權
- 驗收依據：只確認案例 2 的試跑結果，不等於階段驗收；人工驗收未確認
- 交接：等待使用者明確回覆 P09 是否驗收通過。W0122 的變更未提交

## W0123 P09 人工驗收通過

- 時間與工作者：2026-12-28T14:41+08:00，Claude Code（人工驗收登記）
- 開工確認：沿用 W0095 的開工授權；本次人工決定不包含提交、推送或合併授權
- 任務與狀態：P09-T01～P09-T07 已全部完成；P09-AC01～P09-AC09 已人工驗收通過；P09 由待驗收改為已完成，P01～P09 全部完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P06、P07、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：CR-002、CR-011、HC-001
- 變更與原因：依使用者明確回覆登記簽收，等待 P09 驗收的 CR-002、CR-011 一併結案；P06、P07 的簽收與程式不變。程式、設定與測試沒有修改
- 工作區：feat/p09-delivery;head=c5af388;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：程式、測試、設定與契約檔和 W0121 相同，品質關卡與契約測試沿用 W0121，本次只改文件，沒有重跑
- 已知限制：驗收前已向使用者說明：瀏覽器檢查由程式操作，斷網以封鎖外部連線代替，macOS 全新安裝沒有用修正後的程式重跑，Mac 只試跑案例 2，Linux 未實測
- 人工決定：通過
- 驗收依據：使用者於 2026-12-28 明確回覆「P09 驗收通過」
- 交接：W0122、W0123 的變更未提交；`feat/p09-delivery` 尚未合併到 `main`，`main` 沒有展示手冊與 W0121 的修正。延伸層 E1～E3 與 PyTorch 升級須另行核准。尚未執行手冊 §9 的 `archive` 結案

## W0124 P09 合併到 main

- 時間與工作者：2026-12-28T14:48+08:00，Claude Code（P09 交付）
- 開工確認：沿用 W0095 的開工授權；使用者回覆「提交並推送，然後合併到 main」
- 任務與狀態：P09 維持已完成，任務、驗收與簽收不變
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：讓組員從 `main` 取得展示手冊與 W0121 的修正。`feat/p09-delivery` 包含遠端 `main` 的全部提交，以快轉方式合併，並推送兩個分支
- 工作區：feat/p09-delivery;parent=c5af388;提交編號以 Git 紀錄為準
- 驗證：在 c5af388 加 W0122、W0123 的文件變更上執行 `python docs/ai/quality.py`，文件檢查與 6 項專案檢查全部以結束碼 0 通過（LOCAL-01），包含 Node 260 項與 CT-001 提供端 26 項；之後只新增這筆紀錄，並重跑文件檢查
- 已知限制：同 W0123
- 人工決定：使用者授權提交、推送與合併，並要求合併後做全案結案
- 驗收依據：無新增，沿用 W0123
- 交接：合併後依手冊 §9 列出結案清單，經使用者確認並決定後續維護人後才登記結案

## W0125 P09 全案結案

- 時間與工作者：2026-12-28T14:50+08:00，Claude Code（結案登記）
- 開工確認：依手冊 §9 `archive` 先列結案清單，使用者確認後登記；本次不包含提交、推送或合併授權
- 任務與狀態：P01～P09 維持已完成；全案結案
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-001
- 變更與原因：登記結案日期 2026-12-28、簽收範圍 P01～P09、交付版本 `main` 的 5c0f573、後續維護人組長（D28）；程式、設定與測試沒有修改
- 工作區：feat/p09-delivery;head=5c0f573;working_tree=modified（只有文件）
- 驗證：9 個階段都有人工簽收，沒有未勾選項目、阻塞、規則待辦、未結案件或未收回的派工；版本控制內沒有影片與權重；遠端 `main` 與 `feat/p09-delivery` 都在 5c0f573。合併前在 5c0f573 加本筆文件變更上重跑 `python docs/ai/quality.py`，文件檢查與 6 項專案檢查全部以結束碼 0 通過（LOCAL-01）；之後只更新本筆紀錄的授權與檢查結果，並重跑文件檢查
- 證據索引：SPEC 第 8 章追溯表、各階段檔第 3 章驗收表、`docs/evaluation-results.md`、HC-001
- 已知限制：PyTorch 2.7.1 的已知漏洞已判定不受影響或可接受；Linux 未實測；Mac 只試跑案例 2；E1～E3 未做。使用者確認前已向其說明
- 人工決定：使用者對「由組長負責後續維護，確認全案結案嗎」回覆「確認結案」；看過登記結果後，另外授權提交、推送並合併到 `main`
- 驗收依據：整體簽收為上述回覆；各階段簽收沿用原紀錄
- 交接：W0125 的變更隨本次提交推送並合併到 `main`。展示前的影片上傳、簡報與彩排由小組處理，不屬於本專案的驗收範圍

## W0126 P09 補充課程繳交文件

- 時間與工作者：2026-12-28T15:06+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者提供課程繳交規定並回覆「說明文件幫我處理」；只改文件，不包含提交、推送或合併授權
- 任務與狀態：P01～P09 維持已完成，全案維持結案
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：繳交規定要求說明生成式 AI 的使用方式與範圍、開源與預訓練模型來源，以及自行實作、修改或整合的部分。新增 `docs/ai-usage.md`；README 補上自行實作的範圍、來源與 AI 摘要，更新過期的狀態，保留產生測試資料；命令列分析、測試方式與批次評估移到新的 `docs/development.md`；`THIRD_PARTY_NOTICES` 補上 RAFT、Farneback、SSIM 的論文（D29）
- 工作區：feat/p09-delivery;head=5895980;working_tree=modified（只有文件）
- 驗證：各階段使用的 AI 工具依工作紀錄的「時間與工作者」整理；三篇論文的書目以 Crossref 核對；相對連結與 README 安裝指令測試通過。完整品質關卡未執行，合併前須重跑
- 已知限制：計畫書與 2026-12-23 檢查報告使用 Claude、簡報使用 Codex，都是依使用者說明，專案內沒有其他紀錄；簡報不在專案內
- 人工決定：使用者要求處理說明文件、README 保留產生測試資料，並補充 project-pilot-kit 會先訪談再建立規範、計畫與驗收條件；確認程式碼全部由 AI 撰寫，project-pilot-kit 是組長自己製作的 skill
- 驗收依據：無新增，沿用 W0123、W0125
- 交接：W0126 的變更未提交，等待使用者檢視內容

## W0127 P09 新增簡報資料並更正過期說明

- 時間與工作者：2026-12-28T15:46+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者提供完整的課程報告規定，同意新增簡報資料與更正規格；只改文件，不包含提交、推送或合併授權
- 任務與狀態：P01～P09 維持已完成，全案維持結案
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P05、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：新增 `docs/presentation-brief.md`，依課程規定的七大項整理演算法原理、架構圖、正式成績、案例、困難與問答，供組員交給 AI 製作簡報；README 最後加上連結；SPEC 的 R02 原寫 CUDA 與實拍影片未實測、門檻未校準，改為實際狀態
- 工作區：feat/p09-delivery;head=5895980;working_tree=modified（只有文件）
- 驗證：演算法說明對照 `detectors/` 與 `config.py`，RAFT Small 的參數量與更新次數以 TorchVision 0.22.1 讀出；成績對照 `docs/evaluation-results.md`；程式碼片段與原始檔相符；相對連結與文件同步檢查通過。完整品質關卡未執行，合併前須重跑
- 已知限制：分工、姓名、學號與心得由組員填在簡報；未來改進只是構想，沒有測試結果
- 人工決定：使用者決定不在專案內放截圖，由組員自行放入簡報；測試影片沿用既有的產生測試資料，不另外新增指令
- 驗收依據：無新增，沿用 W0123、W0125
- 交接：W0126、W0127 的變更未提交，等待使用者檢視內容

## W0128 P09 補上計畫書與 skill 連結

- 時間與工作者：2026-12-28T15:49+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者要求 README 最後的原始計畫書加上連結，並附上 project-pilot-kit 的網址；不包含提交、推送或合併授權
- 任務與狀態：P01～P09 維持已完成，全案維持結案
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：README「相關文件」的原始計畫書改為可點選的連結，並新增 project-pilot-kit 連結；`docs/presentation-brief.md` 的 AI 使用說明加上同一個連結
- 工作區：feat/p09-delivery;head=5895980;working_tree=modified（只有文件）
- 驗證：相對連結與文件同步檢查通過，`整合後 計畫書.md` 沒有修改。完整品質關卡未執行，合併前須重跑
- 已知限制：無
- 人工決定：使用者指定加入這兩個連結
- 驗收依據：無新增，沿用 W0123、W0125
- 交接：W0126～W0128 的變更未提交

## W0129 P09 登記課程文件的合併授權

- 時間與工作者：2026-12-28T15:55+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者要求提交、推送、合併到 `main`，並清除用不到的分支
- 任務與狀態：P01～P09 維持已完成，全案維持結案
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：登記 W0126～W0128 的合併授權與檢查結果；程式、設定與測試沒有修改
- 工作區：feat/p09-delivery;head=5895980;working_tree=modified（只有文件）
- 驗證：合併前在 5895980 加 W0126～W0128 文件變更上執行 `python docs/ai/quality.py`，7 項檢查全部以結束碼 0 通過：pytest 559 項、Node 260 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome 與文件檢查（LOCAL-01）；之後只新增本筆紀錄，並重跑文件檢查
- 已知限制：無
- 人工決定：使用者授權提交、推送、合併到 `main`，並刪除已合併的分支。盤點後只有 `feat/p09-delivery` 符合，本機與遠端各一份
- 驗收依據：無新增，沿用 W0123、W0125
- 交接：本次變更合併後由 `main` 取得；後續修改請由 `main` 另開分支

## W0130 P10 登記全專案健檢並開始修正

- 時間與工作者：2026-12-28T16:29+08:00，Claude Code（P10 實作）
- 開工確認：P10 使用者看過健檢結果後，要求 23 項全部修正；不包含提交、推送或合併授權
- 任務與狀態：P10-T01～P10-T04 進行中；P01～P09 的簽收保留
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P10
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-002
- 變更與原因：新增 HC-002 與 P10。健檢由 5 個只讀子代理分區檢查，主代理核對；沒有子代理修改檔案
- 工作區：fix/p10-health-check;head=85fa13d;working_tree=modified（只有文件）
- 驗證：健檢證據見 HC-002；本筆只登記範圍，尚未修改程式
- 已知限制：`detectors/` 的 `analyzer.py`、`features.py`、`flow.py`、`limits.py`、`mp4.py`、`video.py`、`events.py`，以及 `experiments/pipelines.py`、`experiments/scoring.py` 列入規則雜湊，修改後須重新調參，本階段不改
- 人工決定：使用者選擇 23 項全部修正，而非只修 5 項
- 驗收依據：無，P10 尚未驗收
- 交接：先完成 P10-T01

## W0131 P10 完成健檢修正並送驗

- 時間與工作者：2026-12-28T16:42+08:00，Claude Code（P10 實作）
- 開工確認：沿用 W0130 的授權
- 任務與狀態：P10-T01～P10-T04 完成，P10-AC01～P10-AC05 有證據；P10 由進行中改為待驗收
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P10
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-002
- 變更與原因：（1）前端：定格播放器沿用主播放器的起始時間，並在畫面較晚呈現時補上核對結果；上傳失敗時先確認影片檔能否讀取；載入後的影片錯誤會提示；兩則訊息補上下一步；失敗原因輸出到主控台；擷取介面改為一次一幀；刪除未使用的顏色。（2）工具與測試：評估失敗訊息改為繁中並移除本機路徑；`"normal"` 與專案資料夾共用一處定義；量測工具使用 `Method`；環境檢查固定以 UTF-8 讀取；日誌測試補查上傳內容。（3）文件：速度倍數標明裝置、說明測試位置的篩選與門檻固定時間、更正過期說明、Windows 補上 Visual C++ 執行階段、環境檢查移到下載權重之前、補上睡眠與高幀率限制
- 工作區：fix/p10-health-check;head=85fa13d;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"fix/p10-health-check;head=85fa13d;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-28T08:42:28.187475+00:00"}
- 驗證：六項品質關卡通過：pytest 561 項、Node 272 項、CT-001 提供端、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件。新測試在修正前失敗（前端 17 項、Python 3 項），修正後通過。Chrome 159 以真實分析重測：分析期間切換分頁後定格顯示相符，選檔後改動檔案時說明檔案問題。以故意把上傳內容寫進日誌的副本反向確認，日誌測試能抓到。`hash_rules()` 與第二輪 `tuning.json` 相同。240 FPS、時間刻度 600 的影片會被拒絕，依 README 的指令轉成 30 FPS 後可分析
- 已知限制：播放中途失敗只以自動測試模擬；以損壞的影片與播放中改動的大檔案在 Chrome 嘗試，瀏覽器都沒有回報錯誤。只重測 Chrome，未重測 Edge 與展示用的 Mac。兩項以文件說明、一項重複函式保留，原因見 HC-002
- 人工決定：無；提交、推送與合併未授權
- 驗收依據：P10-AC01～P10-AC05 都有證據；人工驗收未確認
- 交接：變更未提交。等待使用者驗收 P10，並決定是否提交、推送與合併

## W0132 P10 程式碼審查後重開修正

- 時間與工作者：2026-12-28T16:55+08:00，Claude Code（程式碼審查登記）
- 開工確認：使用者要求審查這批修改，看過結果後回覆「先修好再合併」；包含修正後登記驗收、提交、推送並合併到 `main`
- 任務與狀態：P10 由待驗收改為需修改；重開 P10-T01、P10-T02、P10-T04 與 P10-AC01～P10-AC04
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P10
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-002
- 變更與原因：兩個只讀子代理分別檢查規範與需求，主代理核對並重現。要修的 8 項：（1）擷取定格時的例外沒有回報，畫面停在「擷取中」；（2）評估讀檔失敗只留錯誤碼；（3）一個測試的斷言超出名稱；（4）分析途中斷線會誤稱影片檔有問題；（5）影片播放失敗後逐幀仍停在「定位中」；（6）確認影片檔時若磁碟沒有回應，取消無法結束；（7）光流失敗時評估報表仍有英文與套件路徑；（8）取消或清理時連線失敗沒有留下原因。另將重複的測試替身合併
- 工作區：fix/p10-health-check;head=85fa13d;working_tree=modified
- 驗證：（4）（5）（6）以測試替身重現，（1）（2）（7）以程式片段或程式碼核對；尚未修正
- 驗證失效：W0131
- 已知限制：子代理沒有修改檔案；尚未在 Chrome 重測這些情境
- 人工決定：退回；使用者先前回覆「P10 驗收通過」時尚不知道這些問題，修正完成後再登記簽收
- 驗收依據：無，P10 尚未驗收
- 交接：先補測試，再修正

## W0133 P10 修正審查問題並重跑關卡

- 時間與工作者：2026-12-28T17:03+08:00，Claude Code（P10 實作）
- 開工確認：沿用 W0132 使用者「先修好再合併」的授權
- 任務與狀態：P10-T01、P10-T02、P10-T04 與 P10-AC01～P10-AC04 重新完成；P10 由需修改改為待驗收
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P10
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-002
- 變更與原因：（1）擷取定格時的例外交回呼叫端，不再停在「擷取中」；（2）只在上傳途中斷線時檢查影片檔，並以 5 秒為限，期間可取消；（3）播放器記住影片已失敗，逐幀顯示無法確認，擷取回報失敗，結果頁保留提示；（4）取消或清理時的連線失敗保留原因；（5）評估讀檔失敗保留系統說明，光流失敗在報表只寫繁中，原始錯誤印在執行畫面；（6）拆開斷言超出名稱的測試，共用無法讀取的檔案替身
- 工作區：fix/p10-health-check;head=85fa13d;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 關卡結果：{"baseline":"fix/p10-health-check;head=85fa13d;working_tree=modified;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti","config":"5cc30d55621e731259acb4350f23d6cc26123e6db6f3f3d4550de645df0fb434","contracts":["CT-001"],"checks":[{"name":"Ruff lint","cwd":".","argv":["ruff","check","."],"exitCode":0},{"name":"Ruff format","cwd":".","argv":["ruff","format","--check","."],"exitCode":0},{"name":"Biome","cwd":".","argv":["npx","--yes","@biomejs/biome@2.3.10","check","static/js","tests/js"],"exitCode":0},{"name":"pytest","cwd":".","argv":["python","-m","pytest"],"exitCode":0},{"name":"CT-001 消費端","cwd":".","argv":["node","--test","tests/js/*.test.js"],"exitCode":0},{"name":"CT-001 提供端","cwd":".","argv":["python","-m","pytest","tests/contracts"],"exitCode":0}],"time":"2026-12-28T09:03:11.237622+00:00"}
- 驗證：六項品質關卡通過：pytest 562 項、Node 283 項、CT-001 提供端 26 項、Ruff、Ruff format、Biome；關卡執行期間與之後只改文件。新增的測試在修正前不通過（前端 10 項、Python 2 項），修正後通過。Chrome 159 以真實分析重測：切換分頁後定格相符；選檔後改動檔案時說明檔案問題；分析途中關閉伺服器並改動檔案時說明連線問題；模擬播放錯誤後提示保留。`hash_rules()` 與第二輪 `tuning.json` 相同
- 已知限制：播放中途失敗以模擬的錯誤事件驗證。只重測 Chrome，未重測 Edge 與展示用的 Mac
- 人工決定：無
- 驗收依據：P10-AC01～P10-AC05 都有證據
- 交接：登記簽收後提交

## W0134 P10 人工驗收通過並合併

- 時間與工作者：2026-12-28T17:03+08:00，Claude Code（人工驗收登記）
- 開工確認：使用者授權提交、推送並合併到 `main`
- 任務與狀態：P10-T01～P10-T04、P10-AC01～P10-AC05 完成；P10 由待驗收改為已完成，P01～P10 全部完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P10
- 異動規則：無
- 規則待辦：無
- 管理項目：HC-002
- 變更與原因：登記簽收並結案 HC-002；程式、測試與設定沒有修改
- 工作區：fix/p10-health-check;head=85fa13d;working_tree=modified
- 驗證：程式、測試、設定與契約檔和 W0133 相同，沿用該次品質關卡；本筆只改文件並重跑文件檢查
- 已知限制：驗收前已向使用者說明：Edge 與展示用的 Mac 未重測，播放中途失敗只有模擬；3 項為保留正式成績而維持原樣
- 人工決定：通過
- 驗收依據：使用者於 2026-12-28 回覆「P10 驗收通過，提交並推送，然後合併到 main」；審查找到問題後，再回覆「先修好再合併」，同意修正後登記驗收並合併
- 交接：展示用的 Mac 需更新 `main` 並試跑一次；規則條文中的 `python3` 寫法仍待使用者決定

## W0135 P09 補上 M3 Pro 分析 120 秒影片的實測時間

- 時間與工作者：2026-12-28T23:35+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者要求在這台 Mac 實際測試，把推估的分析時間換成實測值；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：README 的 120 秒影片時間原為由 10 秒影片推估的約 9 分鐘，改為實測約 6 分鐘；10 秒影片同時列出 W0096 的 42 秒與本次的 28 秒。SPEC N06 與 `docs/presentation-brief.md` 同步更新。程式、測試與設定沒有修改
- 工作區：main;head=34e9dc9;working_tree=modified（只有文件）;python=3.12.3;torch=2.7.1;device=cpu
- 驗證：Apple M3 Pro、18 GB、macOS 26.5.1，接上電源並防止睡眠，以 `python -m detectors.analyzer` 依序各測 1 次，時間取 `total_analysis_s`。展示案例 1（1280×720、30 FPS、300 幀）需 28.1 秒，RAFT 每秒 11.6 對、Farneback 每秒 249 對。120 秒影片（1280×720、30 FPS、3,600 幀，由案例 1 重複 12 次重新轉檔）需 358.0 秒，RAFT 329.2 秒、每秒 10.9 對，Farneback 14.8 秒、每秒 244 對，記憶體最高 709 MB；Farneback 標出的 11 處刪幀正好是 11 個接點，確認全片都有分析。量測期間每 15 秒檢查一次，沒有其他 FrameGuard 分析同時執行
- 已知限制：各只測 1 次，沒有平均與誤差。以命令列量測，不含網頁上傳與顯示結果的時間。使用 Python 3.12.3，不是專案指定的 3.11。電腦上有 Chrome、VS Code 等一般程式開著。10 秒影片比 W0096 的 42.4 秒快，兩次影片不同，原因未查。測試影片放在暫存資料夾，沒有保留。完整品質關卡未執行，合併前須重跑
- 人工決定：使用者指定以實測值取代推估
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：變更未提交。工作區原有的 `datasets/demo_showcase/README.md` 刪除不是本次造成，未處理

## W0136 P09 更新展示手冊的等待時間與案例 3 在 Mac 上的結果

- 時間與工作者：2026-12-28T23:45+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者還原展示手冊後，要求確認 W0135 的修改是否需要同步到手冊；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：手冊的等待時間原為依 42.4 秒推估的約 40 秒，改為網頁實測約 35 秒。5 部案例在 Mac 上都有結果，案例 3 與答案表不同，因此更正答案表、漏抓說明與現場操作建議，`docs/presentation-brief.md` 的案例 3 同步更正。程式、測試與設定沒有修改
- 工作區：main;head=34e9dc9;working_tree=modified（只有文件）;python=3.12.3;torch=2.7.1;device=cpu
- 驗證：在 M3 Pro 啟動 `app.py`，以無介面 Chrome 操作實際頁面，各測 1 次：案例 2 從按下開始分析到顯示結果為 34.4 秒，凍結與刪幀位置和答案表相同；案例 3 為 29.2 秒，兩種方法都沒有標出。另讀取同日另一個工作階段在這台 Mac 以命令列分析 5 部案例的輸出：案例 1、2、4、5 與答案表相同，案例 3 同樣沒有標出，第 125 幀的 RAFT Small 位移 0.5122、門檻 0.5181，手冊記載的 Windows 數值為 0.5261、0.5179
- 已知限制：案例 1、4、5 沒有在 Mac 上用網頁測過。案例 3 的差異推測來自不同平台的浮點運算，沒有進一步查證，也沒有核對兩台電腦的影片檔雜湊。使用 Python 3.12.3，不是專案指定的 3.11。完整品質關卡未執行，合併前須重跑
- 人工決定：無
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0135、W0136 的變更未提交。使用者已還原 `datasets/demo_showcase/README.md`

## W0137 P09 登記 Mac 實測文件的提交與推送授權

- 時間與工作者：2026-12-28T23:55+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者回覆「提交並推送這次的文件更新」；不包含合併到 `main` 的授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：依 D03 使用短期分支 `docs/p09-mac-timing` 提交 W0135～W0137。程式、測試與設定沒有修改
- 工作區：docs/p09-mac-timing;parent=34e9dc9;提交編號以 Git 紀錄為準
- 驗證：在這台 Mac 將 `quality.json` 的檢查分組同時執行，全部通過：pytest 562 項（tests/detectors 200、tests/api 與 tests/contracts 107、其他 255）、Node 283 項、Ruff、Ruff format、Biome；之後只新增這筆紀錄，並重跑文件檢查
- 已知限制：沒有以 `quality.py --project` 產生關卡結果；使用 Python 3.12.3，不是專案指定的 3.11
- 人工決定：使用者授權提交與推送
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：合併到 `main` 待使用者授權

## W0138 P09 將 Mac 實測文件合併到 main

- 時間與工作者：2026-12-28T23:45+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者回覆「合併到 main」，包含推送 `main`
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：將 `docs/p09-mac-timing` 以快轉方式合併到 `main` 並推送；程式、測試與設定沒有修改
- 工作區：main;head=a4d5723;working_tree=modified（只有本筆紀錄與同步標記）
- 驗證：合併後本機與遠端 `main` 都在 a4d5723，內容和 W0137 通過品質檢查的版本相同；合併前文件檢查通過
- 已知限制：同 W0137。更正：W0136、W0137 的時間是登記時預估的，並不準確；依檔案與 Git 紀錄，W0136 在 23:39～23:44 之間，W0137 為 23:44
- 人工決定：使用者授權合併、刪除 `docs/p09-mac-timing`，以及提交並推送本筆紀錄
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：本筆紀錄依使用者授權直接提交並推送到 `main`。`docs/p09-mac-timing` 確認已完全合併後，依使用者授權刪除本機與遠端分支

## W0139 P09 更新 AI 使用說明

- 時間與工作者：2026-12-30T00:15+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者逐項確認簡報修改建議，同意更新 `docs/ai-usage.md` 並另存 v3 簡報；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`docs/ai-usage.md` 的階段表缺 P10，且只寫 OpenAI Codex 製作簡報，與簡報第 31 頁不一致；補上 P10、總階段數與 Claude Code 協助修改簡報。README 與 `docs/presentation-brief.md` 有相同敘述，一併更正。程式、測試與設定沒有修改。簡報檔不在專案內
- 工作區：main;head=24d0398;working_tree=modified（只有文件）;python=3.12.3;torch=2.7.1;device=cpu
- 驗證：P10 使用的工具依 W0130～W0134 的「時間與工作者」核對。為核對簡報內容，在 M3 Pro 以命令列重跑展示案例 2、3、5，數值與簡報相同；另在 PATH 沒有 FFmpeg 時，2 秒影片可以完成分析，`scripts.check_env` 以結束碼 1 結束，與 README 的說明相符
- 已知限制：完整品質關卡未執行，合併前須重跑。三部案例同時執行，耗時不能當成效能數據。使用 Python 3.12.3，不是專案指定的 3.11
- 人工決定：使用者決定採用的簡報修改項目，並同意更新 AI 使用說明
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0139 的變更未提交

## W0140 P09 登記 AI 使用說明的提交與推送授權

- 時間與工作者：2026-12-30T00:20+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者回覆「提交並推送這次的文件更新」；不包含合併到 `main` 的授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：依 D03 使用短期分支 `docs/p09-ai-usage` 提交 W0139、W0140。程式、測試與設定沒有修改
- 工作區：docs/p09-ai-usage;parent=24d0398;提交編號以 Git 紀錄為準
- 驗證：在這台 Mac 將 `quality.json` 的檢查分組同時執行，全部通過：pytest 562 項（tests/detectors 200、tests/api 與 tests/contracts 107、其他 255）、Node 283 項、Ruff、Ruff format、Biome；之後只新增這筆紀錄，並重跑文件檢查
- 已知限制：沒有以 `quality.py --project` 產生關卡結果；使用 Python 3.12.3，不是專案指定的 3.11
- 人工決定：使用者授權提交與推送
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：合併到 `main` 待使用者授權

## W0141 P09 將 AI 使用說明合併到 main

- 時間與工作者：2026-12-30T00:25+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者回覆「合併到 main」，包含推送 `main`
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：將 `docs/p09-ai-usage` 以快轉方式合併到 `main` 並推送；程式、測試與設定沒有修改
- 工作區：main;head=d80f4aa;working_tree=modified（只有本筆紀錄與同步標記）
- 驗證：合併後本機與遠端 `main` 都在 d80f4aa，內容和 W0140 通過品質檢查的版本相同；合併前文件檢查通過
- 已知限制：同 W0140
- 人工決定：使用者授權合併；另回覆「收尾」，授權提交並推送本筆紀錄、刪除 `docs/p09-ai-usage`
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：本筆紀錄依使用者授權直接提交並推送到 `main`。`docs/p09-ai-usage` 確認已完全合併後，依使用者授權刪除本機與遠端分支

## W0142 P09 重整 datasets 並提供老師測試說明

- 時間與工作者：2026-12-30T09:30+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者要求 `datasets/demo_showcase` 改為 `datasets/cases`、`datasets/cpu_vs_cuda`、`datasets/recordings`，後兩者只保留空資料夾、不提供給老師，並在 `datasets/README.md` 寫明影片網址、處理程式與產生答案的方式；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：3 個資料夾移到 `datasets` 下，`.gitignore` 只放行 `datasets/README.md` 與 3 個 `.gitkeep`；新增 `datasets/README.md`，使用現有的 `experiments.generate_test` 產生影片與答案，沒有新增程式；原展示手冊移到 `docs/demo-guide.md`，README、簡報資料、影片來源與評估檢查表的連結同步更新；SPEC 新增 D30
- 工作區：main;head=861f1d6;working_tree=modified（文件、.gitignore 與資料夾搬移）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：以說明的參數剪出 3 部 10 秒影片並執行 `generate_test`，21 部全部產生且驗證通過，共 82 秒；用命令列分析其中 9 部（3 個來源的 normal、deletion_30、freeze_30），正常版沒有誤報，3 處刪幀兩種方法都在正確位置找到，3 處凍結都找到，其中 walk 的起點晚 5 幀（第 207～231 幀，答案為第 202～231 幀）。3 個下載頁都能開啟且有下載按鈕。文件的相對連結都存在。將 `quality.json` 的檢查分組同時執行，全部通過：pytest 3 組（tests/detectors、tests/api 與 tests/contracts 107 項、其他 255 項）、Node 283 項、Ruff、Ruff format、Biome
- 已知限制：本機沒有原始下載檔，試跑使用 `datasets/original_test_ready` 的轉檔版並換算相同的起始秒數，沒有從網站重新下載測試；其餘 12 部沒有分析，也沒有用網頁操作。沒有以 `quality.py --project` 產生關卡結果
- 人工決定：使用者決定資料夾安排與不提供給老師的內容
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0142 的變更未提交。本機的案例、錄影、比較影片與腳本都已隨資料夾搬移，沒有刪除，仍不進版本控制；`make_demo.py` 移到 `datasets` 並修正專案根目錄的路徑

## W0143 P09 一行指令產生測試影片與答案

- 時間與工作者：2026-12-30T10:00+08:00，Claude Code（結案後維護）
- 開工確認：使用者要求資料夾預先建好，老師只要放入下載的影片並執行程式，就能取得處理好的影片和答案；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P04、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：新增 `experiments/prepare_cases.py`，把 `datasets/cases/download` 的影片剪成 10 秒、短邊最多 720 像素，沿用 `generate_test` 產生 7 版，並輸出可用 Excel 開啟的 `answers.csv`；不需改檔名或自行執行 FFmpeg。`generate_test.py` 公開 3 個共用函式，輸出資料夾只有隱藏檔時視為空的。預先建立 `download`、`output` 兩個資料夾並更新 `.gitignore`；`datasets/README.md` 簡化為下載、執行、核對三步
- 工作區：main;head=861f1d6;working_tree=modified（含未提交的 W0142）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：先寫測試再實作，新增 11 項。以 3 部影片試跑，56 秒產生 21 部並全部通過驗證；用命令列分析 9 部（normal、deletion_30、freeze_30），3 部正常版沒有誤報，3 處凍結位置完全相同，刪幀找到 2 處，吊橋的 deletion_30（第 15、16 幀之間）兩種方法都漏掉，原因未查。`quality.json` 的檢查分組執行，全部通過：pytest 573 項、Node 283 項、Ruff、Ruff format、Biome
- 已知限制：試跑影片由 `datasets/original_test_ready` 補回開頭秒數模擬原始下載檔，沒有從網站重新下載測試；其餘 12 部沒有分析，也沒有用網頁操作。沒有以 `quality.py --project` 產生關卡結果
- 人工決定：使用者決定改為放入影片後執行一次程式
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0142、W0143 的變更未提交

## W0144 P09 依審查修正測試影片的準備程式

- 時間與工作者：2026-12-30T10:10+08:00，Claude Code（結案後維護；審查由 2 個唯讀子代理執行，修正由主代理單獨完成）
- 開工確認：使用者執行程式審查後回覆「全部修正」，並要求 README 說明其他資料夾供上台報告與簡報使用，所以不提供影片；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P04、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：答案表寫入失敗時清除未完成的輸出，原指令可直接重跑；輸出資料夾已有內容時，訊息寫出位置與清空的做法；`answers.csv` 新增「備註」標示看不出變化的版本，修改內容改用名詞表的「刪幀」。事件名稱對照表、位置說明、格式檢查與略過來源的訊息改為共用，不再重複。README 新增資料夾用途表、改以連結說明判斷標準，並寫明試跑條件；SPEC 補列新程式
- 工作區：main;head=861f1d6;working_tree=modified（含未提交的 W0142、W0143）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：紅燈：修正前執行 `python -m pytest tests/experiments/test_prepare_cases.py`，4 項失敗、10 項通過，失敗原因為用詞、訊息缺少資料夾位置、寫入失敗後留下檔案、缺少備註欄；綠燈：修正後同一指令 14 項通過。以同樣 3 部影片重跑，21 部全部產生，`annotations.json` 與 W0143 完全相同，因此沿用 W0143 的 9 部比對結果；再次執行時依預期停下並顯示做法。`quality.json` 的檢查分組執行，全部通過：pytest 576 項、Node 283 項、Ruff、Ruff format、Biome
- 已知限制：更正 W0143：當時新增的測試雖然先寫，但失敗原因是程式檔尚未存在，不符合 TEST-02 對紅燈的要求。仍沒有從網站重新下載原檔測試，也沒有用網頁操作；沒有以 `quality.py --project` 產生關卡結果
- 人工決定：使用者決定全部修正
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0142～W0144 的變更未提交；`datasets/README.md`、`datasets/cases/output/.gitkeep`、`experiments/prepare_cases.py` 與 `tests/experiments/test_prepare_cases.py` 是新檔案，提交時要一併加入

## W0145 P09 精簡 README 與測試影片說明

- 時間與工作者：2026-12-30T10:30+08:00，Claude Code（結案後文件維護）
- 開工確認：使用者反映 README 內容太多、製作影片與測試的部分看不懂，要求檢查兩份 README；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：README 有兩段製作測試影片的說明，和 `datasets/README.md` 重複且混有開發細節；改為只教 `prepare_cases` 一種做法，README 由 275 行減為 191 行。`datasets/README.md` 改寫成 3 個步驟與常見問題。評估用的產生指令與答案欄位移到 `docs/development.md`；執行設定、實測時間、斷網測試方式與較少遇到的限制移到新的 `docs/usage-notes.md`。前端驗收清單的指引同步更新，SPEC 新增 D31
- 工作區：main;head=861f1d6;working_tree=modified（含未提交的 W0142～W0144）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：README、`datasets/README.md`、`docs` 與 `tests/manual` 的相對連結與標題錨點全部有效；依說明的轉檔指令把一部 HEVC 10 位元的 MOV 轉成 MP4，再執行 `prepare_cases`，7 個版本全部產生；檢查 README 安裝指令的 `tests/test_requirements.py` 通過。程式在 W0144 全部檢查通過後沒有修改，沒有重跑完整測試
- 已知限制：同 W0144，仍沒有從網站重新下載原檔測試
- 人工決定：使用者要求精簡說明
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0142～W0145 的變更未提交；`docs/usage-notes.md` 是新檔案，提交時要一併加入

## W0146 P09 依第二次審查整理程式並補充說明

- 時間與工作者：2026-12-30T10:33+08:00，Claude Code（結案後維護；審查由 2 個唯讀子代理執行，修正由主代理單獨完成）
- 開工確認：使用者執行第二次程式審查後回覆「連程式一起修」；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P04、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：說明文件補上程式只取第 2～12 秒並縮成 720p、如何由檔名找到原始影片、PowerShell 不允許啟用時的做法，判斷標準改為正確的「重疊部分占合併區間一半以上」，README 的 120 秒分析時間註明為 M3 Pro。程式將失敗清理集中到 `discard_output_on_failure`、兩個指令的錯誤處理集中到 `run_and_report`、秒數換算集中到 `Edit`，剪輯時不再計算用不到的雜湊，並改用較清楚的函式名稱；答案表的測試依沒有修改、刪幀、凍結拆開
- 工作區：main;head=861f1d6;working_tree=modified（含未提交的 W0142～W0145）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：程式整理不改變行為，由既有測試確認，沒有新的紅燈。以同樣 3 部影片重跑，`annotations.json` 與 `answers.csv` 和修改前逐位元組相同，因此沿用 W0143 的 9 部比對結果。`quality.json` 的檢查分組執行，全部通過：pytest 583 項、Node 283 項、Ruff、Ruff format、Biome；文件的相對連結與錨點全部有效
- 已知限制：仍沒有從網站重新下載原檔測試，也沒有用網頁操作；沒有以 `quality.py --project` 產生關卡結果
- 人工決定：使用者決定程式與說明一起修正
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0142～W0146 的變更未提交；5 個新檔案（`datasets/README.md`、`datasets/cases/output/.gitkeep`、`docs/usage-notes.md`、`experiments/prepare_cases.py`、`tests/experiments/test_prepare_cases.py`）提交時要一併加入

## W0147 P09 登記老師測試影片的提交與推送授權

- 時間與工作者：2026-12-30T10:40+08:00，Claude Code（結案後維護）
- 開工確認：使用者回覆「提交並推送」；不包含合併到 `main` 的授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：依 D03 使用短期分支 `feat/p09-teacher-cases` 提交 W0142～W0147，包含 5 個新檔案；影片、答案檔與報告用素材不進版本控制
- 工作區：feat/p09-teacher-cases;parent=861f1d6;提交編號以 Git 紀錄為準
- 驗證：程式與測試在 W0146 全部檢查通過後沒有修改；之後只新增這筆紀錄，並重跑文件檢查。暫存清單沒有影片、`answers.csv` 或資料集 JSON
- 已知限制：同 W0146，沒有從網站重新下載原檔測試；沒有以 `quality.py --project` 產生關卡結果，合併前須執行
- 人工決定：使用者授權提交與推送
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：合併到 `main` 待使用者授權

## W0148 P09 以網站下載的原檔試跑老師的操作步驟

- 時間與工作者：2026-12-30T11:15+08:00，Claude Code（結案後維護）
- 開工確認：使用者回覆「你幫我試跑」，3 部影片由使用者在瀏覽器存檔後回覆「都存好了」；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：`datasets/README.md` 補上 Pixabay 選尺寸的位置、下載後的檔名對照、建議先試的影片，並以這次的實測表取代先前轉檔版的 9 部結果
- 工作區：feat/p09-teacher-cases;head=5eaf8d5;working_tree=modified（只有文件）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：來源為 `62217-502889166.mp4`、`84974-587646759.mp4`、`coverr-touch-lamp-6697-1080p.mp4`。`python -m experiments.prepare_cases` 57 秒完成，產生 21 部、失敗 0 部。`python -m experiments.evaluate --dataset datasets/cases/output --split test` 以 CUDA 分析全部 21 部（未指定 `--tuning`，使用 `config.py` 現行門檻）：凍結 TP 9、FP 0、FN 0；Farneback＋SSIM TP 5、FP 0、FN 4；RAFT Small＋SSIM TP 4、FP 0、FN 5；正常影片 3 部都沒有誤報。兩種方法都漏掉吊橋的 `deletion_5`、`deletion_15`、`deletion_30` 與夜燈的 `deletion_5`；水岸步道的 `deletion_5` 只有 Farneback 找到。網頁實際操作 3 部（夜燈 `deletion_30`、`normal`，吊橋 `freeze_30`），顯示的結果與位置都和 `answers.csv` 相同
- 已知限制：吊橋 `deletion_30` 剪接處的平均絕對差為 2.87，低於約 3.1 的門檻（附近中位數 0.69 加最小增量 2.4），屬於既有方法的限制，沒有調整門檻；網頁以選檔測試，沒有測拖曳；沒有在只用 CPU 的電腦上比對這 21 部；沒有以 `quality.py --project` 產生關卡結果，合併前須執行
- 人工決定：使用者要求由 AI 試跑，並自行完成影片存檔
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0148 的文件變更未提交；下載的影片與輸出留在使用者電腦，不進版本控制

## W0149 P09 依合併前審查更正說明並抽出輸出資料夾程式

- 時間與工作者：2026-12-30T11:14+08:00，Claude Code（結案後維護；審查由 2 個唯讀子代理執行，修正由主代理單獨完成）
- 開工確認：使用者以 `main` 為基準執行合併前審查後回覆「全部修正」；不包含提交、推送或合併授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P04、P08、P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：更正 W0148 對吊橋漏抓原因的說法。W0148 以平均絕對差未達門檻解釋，但刪幀規則要求結構變化與光流位移同時超過門檻；重新計算後，`deletion_30` 的結構變化約 0.077，超過約 0.069 的門檻，漏抓是因為兩種光流位移都不夠大；`deletion_5` 與 `deletion_15` 則是結構變化和光流位移都未超過。W0148 記載的時間為預估值，實際早於本筆。`datasets/README.md` 另寫清楚重做時要刪除 `videos` 資料夾，檔名範例改用實際會出現的代碼；`docs/development.md` 補上隱藏檔不算輸出內容；輸出資料夾的檔名、檢查與清理移到 `experiments/output_folder.py`，`DatasetError` 移到 `dataset.py`；測試 `test_running_again_keeps_the_existing_output` 改名為 `test_output_folder_with_content_is_refused_and_kept`
- 工作區：feat/p09-teacher-cases;head=5eaf8d5;working_tree=modified（含未提交的 W0148）;python=3.11.9;torch=2.7.1+cu128;gpu=RTX5060Ti
- 驗證：搬移程式不改變行為，由既有測試確認，沒有新的紅燈。以使用者下載的 3 部原檔重跑，`annotations.json` 與 `answers.csv` 和 W0148 逐位元組相同，因此沿用 W0148 的 21 部比對結果。`quality.json` 的檢查分組執行，全部通過：pytest 583 項、Node 283 項、Ruff、Ruff format、Biome；文件的相對連結與錨點全部有效
- 已知限制：同 W0148 的測試範圍限制；沒有以 `quality.py --project` 產生關卡結果，合併前須執行
- 人工決定：使用者決定審查發現全部修正，包含可延後的模組拆分
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：W0148、W0149 的變更未提交；新檔案 `experiments/output_folder.py` 提交時要一併加入

## W0150 P09 登記試跑與審查修正的提交與推送授權

- 時間與工作者：2026-12-30T11:14+08:00，Claude Code（結案後維護）
- 開工確認：使用者回覆「提交並推送」；不包含合併到 `main` 的授權
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：提交 W0148～W0150 並推送到 `feat/p09-teacher-cases`，包含新檔案 `experiments/output_folder.py`
- 工作區：feat/p09-teacher-cases;parent=5eaf8d5;提交編號以 Git 紀錄為準
- 驗證：程式與測試在 W0149 全部檢查通過後沒有修改；之後只新增這筆紀錄，並重跑文件檢查。暫存清單沒有影片、`answers.csv` 或資料集 JSON
- 已知限制：同 W0148、W0149；沒有以 `quality.py --project` 產生關卡結果，合併前須執行
- 人工決定：使用者授權提交與推送
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：合併到 `main` 待使用者授權

## W0151 P09 將老師測試影片的變更合併到 main

- 時間與工作者：2026-12-30T11:23+08:00，Claude Code（結案後維護）
- 開工確認：使用者回覆「合併並推送」，包含推送 `main`；合併前已告知會登記本筆紀錄
- 任務與狀態：P01～P10 維持已完成
- 規格確認：V1 沿用，需求與驗收條件不變
- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 管理項目：無
- 變更與原因：將 `feat/p09-teacher-cases`（W0142～W0150）以快轉方式合併到 `main` 並推送
- 工作區：main;head=7060a36;working_tree=modified（只有本筆紀錄與同步標記）
- 驗證：合併前在 7060a36、工作區乾淨時執行 `quality.py --project`，6 項全部通過；`quality.py --docs` 通過。合併後本機與遠端 `main` 都在 7060a36
- 已知限制：同 W0148、W0149；沒有在全新電腦上從安裝到測試完整走過一次
- 人工決定：使用者授權合併與推送
- 驗收依據：無新增，沿用 W0123、W0134
- 交接：本筆紀錄直接提交並推送到 `main`。`feat/p09-teacher-cases` 已完全合併，尚未刪除，待使用者決定
