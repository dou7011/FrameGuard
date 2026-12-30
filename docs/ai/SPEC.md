# FrameGuard 完整計畫規格書

<!-- project-pilot:begin -->
> 專案同步：W0151（P09）｜當前：既有階段已驗收

## 實作與驗收現況

| 階段 | 狀態 | 任務 | 驗收 | 人工驗收 | 品質關卡 | 契約測試 |
| --- | --- | --- | --- | --- | --- | --- |
| [P01 開發環境、專案骨架與品質關卡可執行](phases/P01.md) | 已完成 | 6/6 | 4/4 | 通過 W0007 | 通過 W0006 | 不適用：本階段尚無 API 邊界，CT-001 於 P06 實作 |
| [P02 RAFT Small 與 Farneback 雙光流離線可行性](phases/P02.md) | 已完成 | 3/3 | 4/4 | 通過 W0011 | 通過 W0011 | 不適用：本階段只有分析模組內部函式，無 API 邊界 |
| [P03 影片探測、固定幀率驗證與逐幀解碼時間軸](phases/P03.md) | 已完成 | 3/3 | 3/3 | 通過 W0014 | 通過 W0013 | 不適用：本階段只有分析模組內部函式，無 API 邊界 |
| [P04 受控刪幀與凍結測試資料產生器](phases/P04.md) | 已完成 | 5/5 | 5/5 | 通過 W0023 | 通過 W0022 | 不適用：命令列工具，無 API 邊界 |
| [P05 共用特徵、事件判定與分析核心可輸出完整結果](phases/P05.md) | 已完成 | 5/5 | 7/7 | 通過 W0028 | 通過 W0027 | 不適用：本階段產生 `result.data` 結構，API 邊界與 CT-001 於 P06 驗證 |
| [P06 本機任務 API、取消清理與 CT-001 契約](phases/P06.md) | 已完成 | 4/4 | 5/5 | 通過 W0035 | 通過 W0033 | 通過 W0033 |
| [P07 前端預覽、結果並列與精確播放器](phases/P07.md) | 已完成 | 5/5 | 8/8 | 通過 W0038 | 通過 W0037 | 通過 W0037 |
| [P08 小規模評估、門檻固定與比較報表](phases/P08.md) | 已完成 | 17/17 | 24/24 | 通過 W0093 | 通過 W0092 | 通過 W0092 |
| [P09 跨平台整合、交付文件與展示準備](phases/P09.md) | 已完成 | 7/7 | 9/9 | 通過 W0123 | 通過 W0121 | 通過 W0121 |
| [P10 健檢修正與回歸](phases/P10.md) | 已完成 | 4/4 | 5/5 | 通過 W0134 | 通過 W0133 | 通過 W0133 |

最新紀錄：[W0151](WORKLOG.md) 將老師測試影片的變更合併到 main

- 影響階段：P09
- 異動規則：無
- 規則待辦：無
- 變更與原因：將 `feat/p09-teacher-cases`（W0142～W0150）以快轉方式合併到 `main` 並推送
- 驗證：合併前在 7060a36、工作區乾淨時執行 `quality.py --project`，6 項全部通過；`quality.py --docs` 通過。合併後本機與遠端 `main` 都在 7060a36

## 變更、決策與改善紀錄

- [CR-001](changes/CR-001.md) 拒絕縮放後短邊不足 7 像素的影片｜已完成｜W0028
- [CR-002](changes/CR-002.md) 統一 API 回應格式｜已完成｜W0123
- [CR-003](changes/CR-003.md) 對齊斷線判定、本機主機檢查與訊息通道的條文｜已完成｜W0035
- [CR-004](changes/CR-004.md) 提前處理依賴漏洞與第三方授權｜已完成｜W0093
- [CR-005](changes/CR-005.md) 補上凍結的單特徵對照｜已完成｜W0093
- [CR-006](changes/CR-006.md) 補上計畫書 §7.2 的兩項補充比較｜已完成｜W0093
- [CR-007](changes/CR-007.md) 凍結期間不列刪幀，並讓調參結果穩定可追溯｜已完成｜W0093
- [CR-008](changes/CR-008.md) 評估規模改為約 30 個來源，其中 10 個調參｜已完成｜W0093
- [CR-009](changes/CR-009.md) 新增第二輪調參與測試，並使用 40 部獨立測試影片｜已完成｜W0093
- [CR-010](changes/CR-010.md) 同一次凍結被壓縮殘差切斷時合併為一筆｜已完成｜W0093
- [CR-011](changes/CR-011.md) 結果頁改為影片與資料同屏，並簡化整體外觀｜已完成｜W0123
- [ADR-001](decisions/ADR-001.md) 本機單一 Flask 程序＋spawn 分析子程序＋NDJSON 串流｜已採用｜W0001
- [ADR-002](decisions/ADR-002.md) 範圍分為展示必備層與延伸層｜已採用｜W0001
- [ADR-003](decisions/ADR-003.md) API 回應採 HTTP 狀態碼＋單一錯誤物件，不加外層包裝｜已採用｜W0029
- [HC-001](HEALTH.md) 交付前健檢｜注意｜W0125
- [HC-002](HEALTH.md) 結案後全專案健檢｜注意｜W0134
<!-- project-pilot:end -->

- 規劃模式：Standard
- 規格版本：V1
- 規格核准：已確認 W0001

需求來源為使用者提供的「整合後 計畫書.md」（v1.1 整合草案，專案根目錄，原檔不修改），並經 2026-12-21 逐題訪談確認。本規格未改寫的細節以計畫書原文為準；兩者衝突時以本規格為準。

## 1. 背景、目的與成功標準

### 問題與價值

固定鏡頭監視器影片中，行人位置突然跳躍或畫面整幅停住，都可能是時間不連續的線索。FrameGuard 協助檢視者定位值得回看的片段，只描述觀測到的跡象，不判定人為意圖、不輸出「造假機率」。這是電腦視覺期末專題，1 月 2 日展示（30 分鐘含問答）。

### 研究問題

- 疑似影格刪除：同樣使用 SSIM 時，換用 RAFT Small 深度光流相較 Farneback 能否改善短刪幀定位？代價多少運算時間？
- 畫面凍結：結合 SSIM 與影格差異能否降低自然靜止與緩慢移動的誤報？

### 成功標準（可重現）

1. 在無獨立顯卡的筆電上，以 CPU 完成一部固定幀率 H.264 MP4 的分析，並列顯示兩種真實光流的刪幀結果與共用凍結結果（R02、R03、N01）。
2. 取消、失敗、斷線及成功後伺服器都不留任務檔案；重新整理無法找回結果（R06、N02）。
3. 播放器可跳轉、重播前後 3 秒、慢速及逐幀，以可見幀號核對（R07）。
4. 小規模評估以調參組固定門檻、測試組產生可重現的分方法指標與耗時（R09）。
5. 新環境依 README 斷網可完成一次分析與一次取消（R10、N07）。
不承諾任何準確率、最低可偵測幀數或處理秒數；沒有實測前不得填入假定值。

### 名詞（CORE-13）

| 名詞 | 定義 | 識別字 |
| --- | --- | --- |
| 接點 | 修改後影片中兩個相鄰影格的接合處；第 `i` 個接點比較影格 `i−1` 與 `i`，記在 `pts_s[i]` | `frame` |
| 刪幀事件 | 某管線判定的疑似影格刪除接點，`end_s = start_s` | `deletion` |
| 凍結事件 | 左閉右開影格區間 `[start_frame, end_frame_exclusive)` 內影格近似相同 | `freeze` |
| 管線／方法 | Farneback＋SSIM 或 RAFT Small＋SSIM。API 的 `methods.farneback`、`methods.raft_small` 就是這兩條主規則 | API：`farneback`、`raft_small`；評估報表：`farneback_ssim`、`raft_small_ssim` |
| 光流單特徵基準 | 評估報表中只看光流位移的對照組，不含 SSIM，與 API 的同名方法不同 | 評估報表：`farneback`、`raft_small` |
| 任務 | 一次上傳到結果送出或終止的工作 | `job` |
| 調參組／測試組 | 依原始來源分組的資料集，同源衍生片永遠同組 | `tune`、`test` |
| 來源識別 | 原始影片內容 SHA-256 的前 12 碼，同源的所有版本共用 | `source_id` |
| 版本 | 由一個來源產生的一部影片；`variant` 是修改類型與長度，例如 `freeze_15` | `versions`、`variant` |
| 低可辨識度 | 修改後看不出變化的版本；看得出變化但兩側活動不足者不算 | `is_low_discernibility` |
| 選位問題 | 未採用最佳修改位置的原因：兩側活動不足或看不出變化 | `placement_issue` |
| 位置已確認 | 重新解碼後，能從畫面排除答案前後各差一幀 | `is_position_confirmed` |
| 影格組 | 一對相鄰影格，數量為 N−1；曲線陣列索引 `j` 對應接點 `frame = j + 1` | `pair` |
| 無法判定區間 | 分不出自然靜止與凍結，或無法建立局部門檻的影格區間，不算檢出 | `undetermined_intervals` |
| 邊界候選 | 落在凍結起點到恢復點之間（含兩端）的刪幀候選，只註記、不列為刪幀 | `boundary_candidates` |
| 壓縮殘差 | 凍結期間因影片壓縮而略有變化的影格，計入凍結區間；起訖處最多 3 組，兩段凍結中間最多 1 組 | `freeze_residue_*`、`freeze_max_gap_pairs` |
| 結果條件 | 評估報表的一組結果所用的條件；`main` 為主結果，其餘為補充結果 | `condition` |
| 補充結果 | 與主結果只差一個條件的對照結果，沿用相同門檻，不用於選門檻 | `supplementary` |
| 未抑制凍結邊界 | 補充結果之一：刪幀管線保留落在凍結起點到恢復點之間的候選 | `unsuppressed_boundaries` |
| 門檻在搜尋範圍邊緣 | 選到的門檻是候選範圍的最小或最大值，更好的值可能在範圍外 | `edge_thresholds` |
| 規則版本 | 判定、量測與計分程式內容的雜湊，用來確認調參後規則沒有改變 | `rules_sha256` |
| 凍結至少 0.5 秒 | 補充結果之一：凍結管線只計持續時間至少 0.5 秒的區間 | `min_half_second` |

### 外部依賴、限制與假設

- 依賴 FFmpeg／ffprobe 在 PATH、TorchVision 官方 `Raft_Small_Weights.DEFAULT`（安裝時準備，執行時離線）。
- 2 人小組，組長為各階段簽收人；組員名單與分工只寫在簡報，`LICENSE` 不列姓名（D26）。
- 展示機為 MacBook Pro M3 Pro，沒有 NVIDIA 顯示卡；Apple Silicon 第一版用 CPU，不用 MPS。評估在 RTX 5060 Ti 電腦執行。

## 2. 範圍與現況

### 現況

P01～P10 已完成並經人工驗收：環境檢查、雙光流、影片讀取、測試資料產生器、單片分析、本機任務 API、網頁介面與評估工具都可使用。P08 的評估器、調參與比較報表已實作並通過自動測試，第一輪調參與測試已完成（W0082、W0085），第二輪的分組工具、資料集、調參、測試與新舊凍結規則的比較已完成（W0086、W0088～W0091），P08 已驗收通過（W0093）。結果頁已依 CR-011 改為影片與資料同屏，自動檢查通過，正式版 Chrome、Edge 已重驗（W0106、W0121）。P09 已於 2026-12-25 開工（W0095），2026-12-28 驗收通過（W0123）。專案於 2026-12-21 從零建立，當時沒有任何程式或測試。

### 展示必備層（本規格 R01～R10、N01～N08）

計畫書 §1.1 不可變更需求全部保留：每次正式分析都執行 Farneback 與 RAFT Small；CPU 為最低基準、CUDA 自動；跳轉／重播前後 3 秒／上一幀／下一幀／慢速；可取消；不保存影片與結果；獨立的測試資料產生與評估程式；繁體中文介面。評估採小規模（約 10 個來源調參、約 20 個來源測試，以實際可取得來源為準；CR-008）。第一輪完成後進行第二輪：現有 43 個來源全部調參，另以 40 個新來源測試（CR-009）。

### 延伸層（必備層全部送驗後才開始，需另行核准；ADR-002）

- E1：WebCodecs＋MP4 demux 精確逐幀退路（計畫書 §2.3-3）。必備層在無法精確定位時明示瀏覽器限制。
- E2：8×8 分區位移中位數取第 95 百分位統計（計畫書 §7.2）。
- E3：原版三選二刪幀規則與低光流凍結變體對照（計畫書 §7.2）。
- E4：140 部完整評估（20 來源 × 7 版本）。由 P08 的兩輪評估涵蓋（D27）：第一輪測試組 33 個來源、231 個版本，第二輪 40 個來源、280 個版本。

### 明確不做（計畫書 §1.2）

YouTube 或遠端網址、攝影機錄製、帳號、資料庫、歷史紀錄、網頁匯出報告、網頁剪輯、指定分析區間、手動框選、浮水印 OCR、場景分類、片段插入／複製、換臉、精確估算刪除幾幀、自行訓練模型、雲端部署、Redis、Celery、前後端分離框架。

## 3. 角色、流程與功能需求

### 角色

| 角色 | 權限與範圍 |
| --- | --- |
| 本機使用者（檢視者） | 選擇本機影片、分析、取消、檢視結果；無帳號，單次一部 |
| 實驗操作者 | 以命令列執行測試資料產生與評估，指定輸入與輸出資料夾 |

### 端到端流程

選擇／拖曳本機影片 → 瀏覽器預覽 → 開始分析 → `POST /api/jobs` 保留 → 上傳與驗證 → 逐幀解碼 → 共用特徵 → Farneback 與 RAFT 逐對處理 → 共用凍結判定與兩組刪幀判定 → 清除暫存檔 → 回傳 `result` → 瀏覽器並列檢視。取消／錯誤／斷線 → 停止工作並清理 → 回到可操作狀態。狀態優先順序：失敗 → 疑似異常 → 證據不足 → 未發現明顯異常；取消為獨立終止事件。

### R01 影片輸入與驗證（必備）

- 使用者、觸發與前置：本機使用者選擇或拖曳一部影片。
- 主流程：前端檢查大小（≤ 209,715,200 bytes）與可播放性，以 `URL.createObjectURL` 預覽，顯示檔名、容量、解析度、FPS、長度、影格數（未確認顯示「讀取中」）、實際運算裝置及「每次均執行兩種光流，CPU 分析時間可能較長」。後端獨立以 PyAV 檢查容器、H.264、視訊軌、長度 ≤ 120 秒、有效影格 ≥ 17、縮放後短邊 ≥ 7 像素（CR-001）、以有理數 FPS 與 PTS 判斷 CFR（容許時間基準量化誤差，29.97 不誤判）。以顯示順序、`pts_s[i] = (PTS[i] − PTS[0]) × time_base` 建立時間軸；長邊等比例縮至 320（不放大），產生 RGB 與灰階。
- 替代與失敗流程：損毀、無視訊軌、時間戳無法對齊、VFR、非 H.264 MP4、超過容量或長度、影格不足，回對應錯誤碼與繁中提示（可轉成固定幀率 H.264 MP4）；不自動補幀或重新取樣。
- 可觀察結果：30、29.97、25 FPS 測試片得到 N 個遞增時間戳與 N−1 組相鄰影格；VFR 片被拒絕並顯示轉檔提示。
- 目前實作與證據：後端部分已實作於 `detectors/video.py`（`probe_video`、`iter_frames`）、`detectors/mp4.py`（分段檔結尾檢查）、`detectors/limits.py` 與 `detectors/errors.py`；原實作人工驗收通過（W0014），審查修正後 `tests/detectors/test_video.py` 81 項通過（W0020），P04 人工驗收通過 W0023；容量檢查屬 P06。前端部分實作於 `static/js/app.js`（選檔、拖曳與畫面切換）、`static/js/labels.js`（容量檢查與顯示文字）與 `static/js/player.js`（可播放性），載入完成前顯示「正在載入」且不能開始分析，選到過大或多個檔案時只提示並保留目前的影片與結果，上傳上限由伺服器設定帶入頁面，驗證見 W0037，人工驗收通過 W0038。幀率與影格數在分析確認前顯示「讀取中」。

### R02 雙光流疑似刪幀偵測（必備）

- 使用者、觸發與前置：分析開始，模型權重已準備。
- 主流程：同一批縮放影格逐對執行 Farneback（`pyr_scale=0.5, levels=3, winsize=15, iterations=3, poly_n=5, poly_sigma=1.2, flags=0`）與 RAFT Small（`model.eval()`、`inference_mode`、配套 `weights.transforms()`、邊緣延伸填補至高寬 ≥128 且為 8 的倍數、取最後一次迭代、裁掉填補區），各產生 `motion` 序列。各管線對 `diff`、`1−ssim`、`motion` 計算前後各 15 個接點（排除自身）的 median／MAD 局部基準，尖峰條件 `x > m + max(5×MAD, min_delta)`；必須同時命中自身 motion 與共用 1−SSIM 尖峰，diff 僅輔助。落在凍結起點到恢復點之間（含兩端）者註記為邊界不列刪幀（CR-007）；其餘相差 ≤ 2 幀歸群，以兩必要特徵 `(x−m)/max(5×MAD,min_delta)` 較小值為分數取最高、同分取最早。參數集中於 `config.py`。
- 替代與失敗流程：有效鄰居少於 15 不補零，標示該處證據不足；CUDA 失敗或記憶體不足改用 CPU 從第一組影格重新完成 RAFT 並記錄；CPU 也失敗則整體 `failed`，不交付單方法結果；不得以傳統光流冒充 RAFT、不跳幀。
- 可觀察結果：已知刪 15 幀的測試片，結果同時列出 `methods.farneback` 與 `methods.raft_small` 的事件、三項證據值與門檻、光流耗時；兩方法同接點不相加。
- 目前實作與證據：已實作於 `detectors/flow.py`、`detectors/events.py`、`detectors/analyzer.py`，RAFT 使用 RGB、Farneback 使用灰階；`tests/detectors/` 通過（W0025），真實 RAFT 於 CPU 檢出合成刪 15 幀片的接點，P05 人工驗收通過 W0028。顯示卡載入模型或推論時的任何執行錯誤（含 cuDNN 錯誤）都改用 CPU，並在結果的警告中說明（W0049）。凍結邊界上的候選另列 `boundary_candidates`；凍結區間內的壓縮殘差也不再誤列為刪幀（CR-007、W0061）。改用 CPU 後，其餘影格都由 CPU 模型計算；改用途中權重遺失仍回報 `MODEL_NOT_READY`，OpenCV 的錯誤回報 `ANALYSIS_FAILED`（W0061）。CUDA 與實拍影片已於兩輪評估使用（W0085、W0090），目前門檻由第二輪的 43 部調參影片選出（W0089），數值見 `docs/tuning-parameters.md`。

### R03 共用疑似凍結偵測（必備）

- 使用者、觸發與前置：分析中逐對取得 `diff`、`ssim`。
- 主流程：`diff ≤ τd` 且 `ssim ≥ τs` 為低變化接點；連續低變化接點 `a..b` 至少 4 組，對應影格 `[a−1, b+1)`、長度 `b−a+2 ≥ 5`；片尾結算。前後各 15 個接點（排除進出接點），任一側至少 5 個有效接點且其中至少 3 個 `diff > τd` 且 `ssim < τs` 才有活動支持；只有單側標原因；兩側不足記無法判定區間不算檢出。低變化段外側最多 3 組壓縮殘差若緊接明顯變化，併入凍結區間，使起訖對齊實際接點。兩段低變化各自至少 4 組、中間只隔 1 組且在壓縮殘差範圍內時，合併為同一次凍結（CR-010）。光流不是必要條件。
- 替代與失敗流程：整片無符合活動條件的視窗且無事件 → `insufficient_evidence`。
- 可觀察結果：凍結 `[100,115)` 的 30 FPS 片得到 `start_frame=100`、`end_frame_exclusive=115`、0.5 秒。
- 目前實作與證據：已實作於 `detectors/features.py`、`detectors/events.py`，片頭、片尾、單側活動與兩側不足皆有測試（W0025），P05 人工驗收通過 W0028；兩側不足者列入 `shared.undetermined_intervals`。證據分別列出前後的有效接點數與有活動的接點數，看得出是哪一個條件不足（W0050）。凍結期間的刪幀候選一律只註記（CR-007）。關鍵影格的壓縮殘差不再把一次凍結切成兩筆，間隔上限為 `freeze_max_gap_pairs`；第一輪 301 個版本重算後，凍結誤報由 11 次降為 0（CR-010、W0087），第二輪測試的凍結沒有誤報與漏判（W0090）；同一批影片以舊規則重算會切斷 7 次，新規則為 0 次且沒有錯誤合併（W0091）。

### R04 結果狀態與用語（必備）

- 使用者、觸發與前置：分析完成或失敗。
- 主流程：`suspected`「偵測到疑似異常」、`none_detected`「未發現明顯異常」、`insufficient_evidence`「畫面變化不足，無法可靠判斷」、失敗「分析未完成」（以 `error` 事件傳達）。另列無法判定區間。刪幀時間是修改後影片兩幀的接合位置。
- 替代與失敗流程：任一必要方法失敗、無法解碼或清理失敗不得顯示成功結論；串流未收到終止事件即視為失敗。所有失敗以第 5 章的錯誤物件呈現，前端自行判定的失敗使用 `STREAM_INCOMPLETE`、`INVALID_RESPONSE`、`NETWORK_ERROR`（CR-002）。
- 可觀察結果：一方法拋錯時前端顯示「分析未完成」，不顯示「未發現明顯異常」。
- 目前實作與證據：後端狀態判定已實作於 `detectors/events.py` 與 `detectors/analyzer.py`，可用 `python -m detectors.analyzer <影片>` 輸出（W0025），P05 人工驗收通過 W0028；前端顯示實作於 `static/js/results.js` 與 `static/js/app.js`，所有失敗顯示「分析未完成」與 `message`，不顯示結論；使用者未取消而伺服器送出 `cancelled` 時顯示分析被中止並以 DELETE 確認清理，無法確認時一併告知；驗證見 W0037，人工驗收通過 W0038。

### R05 單一任務 API 與分析進度串流（必備）

- 使用者、觸發與前置：前端開始分析。
- 主流程：依第 5 章契約；`POST /api/jobs` 保留（忙碌 409），`POST /api/jobs/{id}/analyze` 以 `application/octet-stream` 傳送 `File`、伺服器分塊累計大小，回 `application/x-ndjson` 進度與唯一終止事件；兩種光流都完成該對才增加完成數；成功前不顯示 100%。
- 替代與失敗流程：依第 5 章「API 回應通則」與錯誤碼表（CR-002）。串流前錯誤回 HTTP 狀態碼＋`{"code","message"}`，涵蓋同源、任務、上傳類型與大小，以及容器層的影片檢查（格式、編碼、視訊軌、分段索引）；需逐幀解碼才能發現的影片錯誤與分析失敗在串流中以 `error` 事件回報，`code` 與串流前相同；禁止重複提交，同一任務重複上傳回 `409 JOB_ALREADY_STARTED`。
- 可觀察結果：Flask 測試客戶端收到多筆 `progress` 後恰好一筆 `result`，數值無 `NaN`／`Infinity`／本機路徑。
- 目前實作與證據：後端路由與串流實作於 `app.py`、`request_handler.py`、`jobs.py`、`job_events.py`、`api_errors.py`，前端請求與解析於 `static/js/api.js`、`static/js/responses.js`、`static/js/ndjson.js`、`static/js/validation.js`、`static/js/outcomes.js`；自動測試與 CT-001 雙方通過 W0033，人工驗收通過 W0035；畫面實作於 `static/js/progress.js`，上傳沒有百分比，以不定進度條表示，驗證見 W0037，人工驗收通過 W0038。超過大小的訊息顯示實際設定的上限；拒絕請求時，日誌記錄錯誤碼與原始原因的類型和程式位置，不含路徑與訊息內容（W0061）。

### R06 取消與資料清除（必備）

- 使用者、觸發與前置：保留、上傳中或分析中的任務。
- 主流程：上傳中 `AbortController` 停止傳送並送 `DELETE`；`DELETE` 回 `202` 後前端每秒重送直到 `204` 或 `500`。上傳中、解碼時及每次光流推論前後檢查取消旗標；協作停止逾寬限才終止子程序；關閉解碼器與管線後刪檔。成功時父程序取得記憶體結果、等子程序退出、刪除任務目錄後才送 `result`，送出後釋放。所有出口 `finally` 保底；啟動時只清除本應用已失效的任務目錄。前端不使用 `localStorage`、`sessionStorage`、IndexedDB 或 Service Worker 快取，切換檔案或離開頁面時釋放物件網址與結果。
- 替代與失敗流程：清理失敗重試並明示錯誤（`500 CLEANUP_FAILED` 或串流 `error` 事件）；未知或已過確認期的 ID 回 `404 JOB_NOT_FOUND`，與逾時同樣顯示無法確認，不誤報完成（CR-002）；斷線、生成器關閉或心跳失敗由伺服器自行清理。
- 可觀察結果：運算中取消後在 LOCAL-02 時限內回 `204`，暫存目錄不存在，可立即開始下一次分析；重整頁面後無結果。
- 目前實作與證據：伺服器端取消、斷線與清理實作於 `request_handler.py`、`jobs.py`、`job_worker.py`、`workspace.py`，上傳途中取消會立即中止讀取，影片驗證期間逐幀檢查取消；自動測試與實際連線驗證通過 W0033，人工驗收通過 W0035；前端取消實作於 `static/js/session.js`：每秒重送 DELETE，最多 20 次，連續 3 次連線失敗、`JOB_NOT_FOUND` 或達上限時顯示無法確認，其他伺服器錯誤顯示其 `message`；離開頁面時以 `keepalive` 送出 DELETE，並釋放物件網址與結果；驗證見 W0037，人工驗收通過 W0038。上傳途中斷線時先確認影片檔能否讀取（以 5 秒為限），讀不到就說明是檔案被修改或移動；分析途中斷線不檢查，直接說明連線問題（W0133）。保留與取消請求各以 5 秒為限，逾時視為無法連線；保留途中取消而沒有收到有效回應時顯示無法確認（W0050）。上傳開始後 45 秒仍沒有收到伺服器的進度時，前端停止傳送、確認清理並顯示「影片上傳停住」，使用者可直接重新分析；45 秒（`UPLOAD_LIMIT_S`）須大於伺服器放棄等待的 15 秒，並小於 15 秒加上清理紀錄保留的 60 秒，否則會誤報無法確認清理。這是前端自行判定的結果，沒有新增錯誤碼，CT-001 不變（W0121）。

### R07 結果檢視與播放（必備）

- 使用者、觸發與前置：收到 `result`；伺服器已刪檔，前端保留原始 `File`。
- 主流程（呈現方式依 CR-011）：桌面寬度下在一個畫面內完成檢視，不捲動頁面。左側為影片、一張曲線、播放位置與播放按鈕；右側為狀態、兩種方法的刪幀數與共用的凍結數、事件清單，以及所選事件的位置、理由與判斷依據。結果出現時自動選取第一個事件，重播作用於所選事件。Chart.js 曲線（diff、SSIM、兩種光流）依量綱分圖，以按鈕切換、一次顯示一張，共用時間軸，有門檻、事件標記與時間刻度，可點擊或拖曳定位。按「並排對照」才在左側顯示異常前或凍結前的定格畫面，由隱藏播放器與 Canvas 擷取，標示時間與幀號；其餘對照影格由影片本身顯示，時間與幀號列在影片下方。「方法與影片資訊」視窗並列兩種方法的耗時、速度與裝置，以及影片資訊、邊界候選與標記說明。播放器：播放、暫停、拖曳、時間與影格、0.25×／0.5×／1×、上一幀、下一幀。點事件暫停並定位起點；重播 `max(0, start_s−3)` 至 `min(duration_s, end_s+3)` 後暫停；切換事件、手動跳轉或逐幀取消舊停止條件；逐幀使用後端 `pts_s` 定位到目標幀顯示區間內部，以 `seeked` 與 `requestVideoFrameCallback` 的 `mediaTime` 核對；首尾禁用越界；快速連按以最後目標為準。
- 替代與失敗流程：無法精確定位時明示瀏覽器限制，不把近似定位標為精確（精確退路屬延伸 E1）；缺邊界幀時顯示原因。
- 可觀察結果：Chrome／Edge 以帶可見幀號的 25、30、29.97 FPS 測試片逐幀，畫面幀號與 UI 一致。
- 目前實作與證據：已實作於 `static/js/timeline.js`（時間軸與重播範圍）、`static/js/player.js`（定位、逐幀、重播與核對）、`static/js/controls.js`（按鈕與鍵盤）、`static/js/events.js`（事件合併與對照影格）、`static/js/results.js`、`static/js/charts.js`、`static/js/snapshots.js`（隱藏播放器與 Canvas，截圖為影片原始解析度），驗證見 W0037，人工驗收通過 W0038。瀏覽器時間以載入後第一個呈現影格的 `mediaTime` 校正，因部分影片的起始時間不為零；這類影片的瀏覽器長度較短，最後幾幀無法定位，畫面標示無法確認。同一接點由兩種方法檢出時合併為一列並列出兩種方法。重播中暫停再播放仍在原終點停止；切換事件、跳轉、拖曳或逐幀才取消停止條件。畫面離開已核對的影格後，再跳回也要收到新的回報才標示相符；播放中沒有影格回報，或最後一次回報已落後超過 0.5 秒時，位置依播放時間顯示（W0053）。結果顯示時清除分析期間的提示；跳轉、點擊曲線、方法標記、凍結灰底與刪幀直線都有自動測試（W0061）。CR-011 的新畫面已實作：`static/js/comparison.js` 負責並排對照，`static/js/charts.js` 負責切換曲線與時間刻度，凍結改以淺橘色區塊標示；自動檢查通過 W0094，正式版 Chrome、Edge 由 P09-T06 重驗。建立曲線時逐張單獨顯示再量尺寸，因此結果出現的第一個影格就符合外框（W0121）。

### R08 測試資料產生器（必備）

- 使用者、觸發與前置：實驗操作者指定原始來源資料夾、輸出資料夾與種子。
- 主流程：`python -m experiments.generate_test --input … --output … --seed 42`；依原始來源自動分組（調參／測試），或以 `--tune-input`、`--test-input` 分別指定兩組來源（CR-009），每來源產生正常、刪 5／15／30、凍結 15／30／60 共 7 版；刪除 `[k,k+n)` → 接點 `k`、總幀 `N−n`；凍結把 `[k,k+n)` 改成原第 `k` 幀；預留前後活動區；同參數重新編碼；答案另存 JSON；manifest 記種子、來源、版本、FPS、影格數、篩選理由；生成後重新解碼驗證。另提供帶可見幀號的 25、30、29.97 FPS 播放器驗收片產生功能。
- 替代與失敗流程：指定分組時同一部影片出現在兩組，不產生資料集並列出檔名；無法選位者不生成並記原因；全靜止來源保留正常版，靜態修改版列低可辨識度。
- 可觀察結果：同種子重跑得到相同標註；重新解碼的影格數、接點與區間與答案一致。
- 目前實作與證據：已實作於 `experiments/`（`generate_test.py` 命令列與產生流程、`dataset.py` 版本與 JSON 紀錄、`edits.py` 刪幀與凍結、`placement.py` 選位、`splits.py` 分組、`sources.py` 來源檢查、`verification.py` 重解碼驗證、`reasons.py` 原因碼、`encoding.py` 共用編碼器、`frame_clips.py` 幀號片），`tests/experiments/` 78 項通過（W0022），人工驗收通過 W0023。輸出 `videos/`、`annotations.json`（答案）與 `manifest.json`；選位前後各保留 16 幀，優先選兩側 15 對中至少 3 對有變化且修改本身看得出來的位置，其次選看得出來的位置，都沒有才標 `is_low_discernibility`，原因記於 `placement_issue`；無法從畫面排除答案差一幀時 `is_position_confirmed` 為 `false`；讀寫錯誤會移除未完成的輸出；調參組預設 5 個來源，最多為可用來源的一半；音訊一律移除。已用於兩輪實拍素材：第一輪測試組 231 個版本（W0085）、第二輪測試組 280 個版本（W0090），全部分析成功。每個版本另記影片的 `sha256`，供評估前核對內容（W0053）。指定分組時 `manifest.json` 的 `requested_tune` 為 `null`，未採用的來源另記所屬組別；`--workers` 可同時處理多個來源，產生的內容相同（W0086）。`prepare_cases.py` 供老師試用：把 `datasets/cases/download` 的影片剪成 10 秒、短邊最多 720 像素，再以同一流程產生 7 版，另輸出 `answers.csv`；輸出資料夾只有隱藏檔時視為空的（W0143）。

### R09 小規模批次評估與調參（必備）

- 使用者、觸發與前置：已有產生的資料集與分組。
- 主流程：`python -m experiments.evaluate --dataset … --split test --output …`，與網頁共用 `analyze_video` 與 `config.py`；刪幀接點差 ≤ 3 幀、凍結 IoU ≥ 0.5 確定性一對一配對；分事件類型及修改長度計 TP／FP／FN、Precision、Recall、F1（分母 0 標 `N/A`）；另列接點平均絕對誤差、凍結起迄誤差與 IoU、正常影片誤報比例、證據不足比例、處理 FPS、兩種光流耗時、硬體與解析度；比較 diff、SSIM、Farneback、RAFT 刪幀單特徵基準與兩組主規則；凍結比較影格差異、SSIM、兩者合併，三組使用相同活動檢查（CR-005）。刪幀主結果先排除凍結邊界，另列未抑制凍結邊界的結果；凍結主設定為 5 幀，另列持續至少 0.5 秒的結果，依時間戳計算（CR-006）。門檻只在調參組決定並固定，記錄最終值。
- 替代與失敗流程：證據不足不算正確；執行失敗另列，不剔除；報表只寫入指定輸出資料夾。
- 可觀察結果：同資料與種子重跑，指標檔內容相同。
- 目前實作與證據：評估器分為 `experiments/evaluate.py`（命令列與流程）、`annotations.py`（讀取標註）、`reports.py`（報表）、`tuning.py`（調參紀錄與門檻核對）、`scoring.py`（配對與指標）、`pipelines.py`（四個刪幀單特徵基準、兩組主規則、兩個凍結單特徵基準、共用凍結與調參）、`measurement.py`（特徵量測與存檔）。調參組另輸出 `tuning.json`；兩組都輸出 `metrics.json`、`metrics.csv`、`cases.csv`（誤報與漏判）與 `timing.json`，特徵存於輸出資料夾的 `measurements/`，影片或量測程式改變即重算。證據不足比例為整片狀態是證據不足的影片占已分析影片的比例；分長度統計以版本（事件類型加長度）分組。凍結單特徵基準 `freeze_diff`、`freeze_ssim` 只替換低變化與壓縮殘差的條件，活動檢查沿用合併規則的門檻，壓縮殘差門檻沿用 `config.py`；刪幀的主結果一律以合併規則的凍結邊界排除候選（W0048）。`timing.json` 分別列出原始與實際分析解析度、顯示卡型號、是否改用 CPU、套件版本與 Git 版本；耗時依硬體與運算裝置分組，不合併平均。`tuning.json` 在沒有成功影片時 `selected` 為 `null`，並以 `untuned_event_kinds` 與 `warnings` 標示沒有樣本的事件類型與失敗部數；調參時顯示進度（W0049）。自動測試通過，合成資料 4 個來源 28 部已跑完兩組（W0044，當時尚無凍結單特徵基準）；第一輪已以 10 個實際來源調參，選定值寫入 `config.py`（W0082）；33 個測試來源共 231 個版本全部成功，刪幀主規則 F1 為 Farneback＋SSIM 0.494、RAFT Small＋SSIM 0.443，凍結合併規則 0.952，完整比較與案例見 `docs/evaluation-results.md`（W0085）。第一輪凍結的 10 次誤報都是關鍵影格把一段凍結切成兩筆，之後依 CR-010 修正，第一輪成績不改寫。第二輪以 43 個來源重新調參，選定值已取代 `config.py` 的第一輪門檻，兩輪數值見 `docs/tuning-parameters.md`（W0089）。第二輪測試組 280 個版本全部成功，主規則 F1 為 Farneback＋SSIM 0.205、RAFT Small＋SSIM 0.466、凍結 1.000；Farneback 的 414 次誤報有 324 次來自一部舞台燈反覆變暗的影片，兩輪影片不同，不直接相減（W0090）。影片內容的 SHA-256 與標註不同時不分析並列為失敗，因此同長度的版本互換也會被發現（W0053）；測試組可用 `--tuning` 指定 `tuning.json`，門檻、資料集不一致或沒有選出門檻時，在分析影片前停止，`metrics.json` 以 `is_tuning_verified` 記錄是否核對（W0050）。補充結果列於 `metrics.json` 的 `supplementary`，`metrics.csv`、`cases.csv` 以 `condition` 欄區分：`main` 為主結果，`unsuppressed_boundaries` 為六條刪幀管線未抑制凍結邊界的結果，`min_half_second` 為三條凍結管線只計至少 0.5 秒的結果；兩者沿用調參組為主設定選定的門檻，不另外調參，也不影響主結果與門檻選擇。持續時間取偵測區間的起訖時間（含壓縮殘差），容許 3 毫秒的時間戳誤差（W0054）。未抑制的主規則與產品偵測共用 `detectors/events.py` 的 `build_deletion_baselines`，確保只差凍結邊界一個條件（W0055）。調參一律從固定的起點開始，與 `config.py` 目前的門檻無關，因此重跑結果相同；搜尋範圍以起點的倍數計算，刪幀門檻為 1/16～500 倍（W0082 由 20 倍擴大），凍結門檻為 1/16～4 倍，且不超過壓縮殘差的門檻。選到範圍邊緣的門檻列於 `edge_thresholds` 並警告先擴大範圍；`rules_sha256` 記錄規則版本，調參後規則改變時測試組會在分析前停止。凍結單特徵與主規則的門檻都集中在 `config.py`。顯示卡失敗而改用 CPU 的影片，在顯示卡可用時重跑會重新量測（CR-007、W0061）。

### R10 安裝、模型準備與跨平台交付（必備）

- 使用者、觸發與前置：新環境（Windows、macOS、Linux）。
- 主流程：`python -m venv .venv` → 依平台安裝固定版本 PyTorch／TorchVision（CPU 或 CUDA，指令在 README）→ `python -m pip install -r requirements.txt` → `python -m scripts.prepare_model` → `python app.py`。README 依核准結構撰寫。環境檢查工具確認 FFmpeg／ffprobe。
- 替代與失敗流程：缺 FFmpeg、缺權重時顯示繁中指令，不臨時下載；未實測的平台標「未實測」。
- 可觀察結果：新環境依 README 一次準備後，斷網可開啟網頁並完成一次分析與一次取消。
- 目前實作與證據：安裝流程、環境檢查與模型準備已實作（P01、P02），README 已有安裝與使用說明；模型準備會核對已存權重的 SHA-256，不符時停止並說明處理方式，PyTorch 無法載入時環境檢查以繁中說明（W0061）。README 已補齊安裝步驟、各平台實測狀態、硬體需求與已知限制；PyTorch 2.7.1 沒有 Intel Mac 安裝檔，macOS 只支援 Apple Silicon；FFmpeg、ffprobe 只供環境檢查與測試使用，分析使用 PyAV（W0096）。macOS 以 Python 3.11.18 依 README 全新安裝並封鎖外網實測通過；用 Homebrew 安裝時終端機可能找不到指令，README 已加入處理方式（W0098）。自製測試影片的步驟在 `datasets/README.md`，README 只留摘要，供試用者核對偵測結果（W0099）。AI 使用方式見 `docs/ai-usage.md`，命令列分析與測試方式移到 `docs/development.md`（W0126）。Windows 11 以 Python 3.11.9 依 README 全新安裝 CPU 版並封鎖外部連線實測通過；README 更正 Windows 的磁碟用量與分析時間，並說明分析途中按 Ctrl+C 可能出現的 `forrtl` 訊息（W0102）。環境檢查會核對 FFmpeg、ffprobe 回報的程式名稱，找到其他程式時列出路徑並視為不可用（W0121）。

## 4. 技術選型、系統架構與專案規則

| 層／模組 | 現況與版本 | 目標與版本約束 | 理由、替代方案與代價 | 目錄與規則 ID |
| --- | --- | --- | --- | --- |
| 執行環境 | 已建立（P01） | Python 3.11、`venv`；依賴以 `==` 固定於 `requirements.txt`，開發工具於 `requirements-dev.txt`，PyTorch 指令列 README（D05） | 替代：pip-tools 雜湊鎖檔；跨平台與 PyTorch 雜湊成本高 | 根目錄；PY、CORE-07 |
| Web 後端 | 已建立（P06） | Flask（應用工廠 `create_app`）、Jinja；內建伺服器本機 `127.0.0.1`、`threaded=True`（D08、ADR-001） | 替代：Waitress 會緩衝串流；不需 Redis／Celery | `app.py`、`jobs.py`；FLASK、API、LOCAL-02 |
| 分析核心 | 已建立（P02、P03、P05） | PyAV＋FFmpeg、OpenCV（單一套件，預設 `opencv-python-headless`）、NumPy、scikit-image、PyTorch／TorchVision `raft_small` | 計畫書指定；核心不引用 Flask | `detectors/`；PY、TEST |
| 前端 | 已建立（P07） | 原生 JS（ES module）、CSS、Chart.js 隨附於 `static/vendor/`；Biome 檢查（D07） | 替代：ESLint＋Prettier 需 npm 專案 | `templates/`、`static/`；WEB、JS |
| 實驗工具 | 已建立（P04、P08） | `experiments/generate_test.py`、`prepare_cases.py`、`output_folder.py`、`evaluate.py`（`annotations.py`、`reports.py`、`tuning.py`、`scoring.py`、`pipelines.py`、`measurement.py`），標準庫 CSV／JSON | 與網頁共用分析核心與設定 | `experiments/`；PY |
| 測試 | 已建立（P01 起） | pytest（含 Flask test client）、`node --test`（CT-001 消費端）、人工驗收腳本（D04、D11） | 替代：Playwright；成本約多 1～2 天 | `tests/`；TEST、LOCAL-01 |
| 品質 | 已建立（P01） | Ruff（lint＋format）、Biome、`docs/ai/quality.py`；不做型別檢查（PY-04 例外） | D06、D10 | 根目錄；LOCAL-01、LOCAL-03 |

### 架構與資料流

```
瀏覽器（index.html＋app.js 流程；session.js 分析與取消；player.js／timeline.js 播放定位；
        results.js／charts.js／comparison.js／snapshots.js 結果；api.js／responses.js／ndjson.js／validation.js 請求、解析與檢查；保留原始 File）
   │ 同源 fetch（octet-stream 上傳；NDJSON 回應）
Flask 程序（app.py：路由、同源檢查、no-store；request_handler.py：可中止的上傳讀取；
            jobs.py：單一任務登錄、取消；job_events.py：串流事件與心跳；
            job_worker.py：子程序監管；workspace.py：暫存目錄）
   │ multiprocessing spawn；取消 Event＋有界 Pipe（進度／數值）
分析子程序（detectors.analyzer.analyze_video → video → features → flow → events）
```

- 依賴方向：`app.py → jobs.py → job_worker.py → job_events.py → detectors/*`；`detectors/` 不引用 Flask；`experiments/` 只引用 `detectors/` 與 `config.py`。
- 失敗模式：模型缺失 → `MODEL_NOT_READY`（串流前 503 或串流 `error`）；CUDA 失敗 → CPU 重算；光流方法失敗 → `ANALYSIS_FAILED`；子程序卡在原生推論 → 寬限後終止；清理失敗 → 重試後回 `500`／`error` 的 `CLEANUP_FAILED`；其他例外 → `INTERNAL_ERROR`，不回堆疊（第 5 章錯誤碼）。
- 目錄依計畫書 §3.2，另加 `pyproject.toml`、`requirements-dev.txt`、`biome.json`、`LICENSE`、`THIRD_PARTY_NOTICES`、`scripts/check_env.py`、`static/js/ndjson.js`（逐行解析）、`static/js/responses.js`（HTTP 回應判讀）、`static/js/validation.js`（欄位檢查）、`static/js/outcomes.js`（結果與錯誤類型）、`static/js/contract.js`（契約的列舉值）、`static/js/api.js`（API 請求）、`static/js/session.js`（分析流程）、`static/js/timeline.js`、`static/js/controls.js`、`static/js/events.js`、`static/js/labels.js`、`static/js/progress.js`、`static/js/results.js`、`static/js/comparison.js`（並排對照）、`static/js/snapshots.js`、`static/js/dom.js`、`workspace.py`（任務目錄）、`api_errors.py`（錯誤碼、狀態與訊息）、`request_handler.py`（連線處理）、`job_events.py`（串流事件）、`job_worker.py`（分析子程序）、`structured_log.py`（結構化日誌）、`tests/js/`、`tests/manual/frontend_checklist.md`；`detectors/`、`scripts/`、`experiments/` 為套件（含 `__init__.py`）以支援 `python -m`。
- 核心函式邊界依計畫書 §6.1（`probe_video`、`iter_frames`、`compute_shared`、`compute_farneback`、`compute_raft`、`detect_events`、`analyze_video`），實作時加入完整型別與資料結構。
- 重大決策：[ADR-001](decisions/ADR-001.md) 本機單一 Flask＋spawn 子程序＋NDJSON；[ADR-002](decisions/ADR-002.md) 範圍分兩層；[ADR-003](decisions/ADR-003.md) API 回應採 HTTP 狀態碼＋單一錯誤物件，不加外層包裝。
- 有效規則見 [RULES.md](RULES.md)：CORE、GIT、TEST、PY（PY-04 例外）、FLASK（FLASK-04 例外）、API、JS、WEB（WEB-03 精簡版）、LOCAL-01～LOCAL-03。

## 5. 畫面與介面契約

### 畫面

單一頁面依狀態切換：選檔 → 預覽 → 分析中（上傳中、驗證中、模型準備中、逐幀分析中、整理結果中、清理中、取消中；上傳與分析進度分開；未知進度用不定進度條；顯示已完成對數、預估總對數、經過時間、RAFT 裝置）→ 結果（第 3 章 R07）或錯誤（明確原因＋重新選擇）。不導向需要伺服器重新讀檔的結果網址。結果分左右兩欄，視窗不小於 1280×640 時不捲動頁面；事件很多時，事件清單與判斷依據在各自的區塊內捲動（CR-011）。無障礙依 WEB-03 精簡版（N04）；只驗收桌面寬度。

### API

| 方法與路徑 | 用途 | 成功回應 | 錯誤 |
| --- | --- | --- | --- |
| `GET /` | 頁面與靜態資源 | HTML（`no-store`） | — |
| `POST /api/jobs` | 保留工作、檢查模型與裝置 | `201`：`job_id`（不可預測隨機值）、`device`、`limits`（`max_upload_bytes`、`max_duration_s`、`min_frame_count`、`reservation_timeout_s`） | `403`、`409 JOB_BUSY`、`503 MODEL_NOT_READY`、`500 INTERNAL_ERROR` |
| `POST /api/jobs/{id}/analyze` | 上傳單一影片並串流進度與結果 | `200 application/x-ndjson`，每行一個 JSON，最後恰好一筆終止事件 | 串流前：`400/403/404/409/413/415/422/500/503`＋錯誤物件；串流中：`error` 事件 |
| `DELETE /api/jobs/{id}` | 取消並清理 | `202` 清理中、`204` 已清理，皆無本文 | `403`、`404 JOB_NOT_FOUND`（前端顯示無法確認）、`500 CLEANUP_FAILED` |

- 只允許同源請求（檢查 `Origin`／`Sec-Fetch-Site`，並要求 `Host` 為 `127.0.0.1` 或 `localhost` 以防 DNS 重新綁定，不符回 `403 CROSS_ORIGIN_FORBIDDEN`）；串流與頁面 `Cache-Control: no-store`；不提供查詢舊結果、下載影片或伺服器截圖的 API。
- NDJSON 事件：`progress`（`stage`、`completed_pairs`、`total_pairs`、`elapsed_s`、`device`）、心跳 `{"type":"heartbeat"}`（分析期間依 LOCAL-02 間隔送出，前端忽略內容）、`result`（`data`）、`cancelled`、`error`（`code`、`message`）。終止事件為 `result`、`cancelled`、`error`，每次串流恰好一筆且為最後一行。`result.data` 欄位：`status`、`video`（`width, height, fps, frame_count, duration_s, pts_s`）、`shared`（`diff`、`ssim`、門檻序列、`freeze_events`）、`methods.farneback`／`methods.raft_small`（`device, motion, thresholds, deletion_events, flow_elapsed_s, flow_pairs_per_second`）、`timing`（`total_analysis_s, model_load_s, preprocessing_s, analysis_fps`）、`warnings`。事件元素格式依計畫書 §5.2 範例。無法計算的門檻用 `null` 並附原因。P05 另新增欄位：`shared.undetermined_intervals`（無法判定區間，格式同凍結事件，`kind` 為 `undetermined`）、`methods.*.boundary_candidates`（與凍結邊界重合、不列為刪幀的候選）、證據元素的 `operator`。`stage` 值為 `validating`、`preparing_model`、`analysis`、`summarizing`，以及 P06 在刪除任務目錄、送出 `result` 前使用的 `cleaning`（CR-002）；驗證階段的 `total_pairs` 為 `null`。
- 列舉值小寫蛇形；錯誤 `code` 大寫蛇形（API-08、API-02 已依計畫書指定）。

### API 回應通則（CR-002、ADR-003）

1. HTTP 狀態碼表示成功或失敗，本文不重複狀態碼。成功回應不加外層包裝：`201` 直接回資料物件，`200` 回 NDJSON 串流，`202`、`204` 沒有本文。
2. 全部錯誤使用同一個錯誤物件 `{"code","message"}`：HTTP 錯誤的本文就是錯誤物件，串流錯誤為 `{"type":"error","code","message"}`。同一 `code` 不論在串流前或串流中出現，意義相同。
3. `code` 為大寫蛇形字串，只能取下方錯誤碼表的值；`message` 為繁體中文，說明原因與下一步，不含堆疊、例外原文、本機路徑或使用者檔名。前端以 `code` 決定處理方式、畫面顯示 `message`；不認得的 `code` 仍視為失敗並顯示 `message`。
4. 所有 `/api/` 回應（含錯誤、`202`、`204` 與串流）帶 `Cache-Control: no-store`；JSON 本文為 `application/json`，串流為 `application/x-ndjson`，皆為 UTF-8。
5. `/api/` 下不存在的路徑、不允許的方法與未預期例外也回錯誤物件，不回 Flask 預設的 HTML 錯誤頁。
6. 欄位與列舉值為小寫蛇形；數值不得為 `NaN` 或 `Infinity`，無法計算時為 `null`。允許新增欄位，前端忽略不認得的欄位。

### 錯誤碼

完整清單與各代碼情境以 [CT-001](contracts/CT-001.json) 的 `error_codes`、`client_error_codes` 為準；HTTP 狀態在串流開始前回應時使用。

| 類別 | `code` 與 HTTP 狀態 | 串流中 |
| --- | --- | --- |
| 請求 | `CROSS_ORIGIN_FORBIDDEN` 403、`ROUTE_NOT_FOUND` 404、`METHOD_NOT_ALLOWED` 405、`JOB_NOT_FOUND` 404、`JOB_BUSY` 409、`JOB_ALREADY_STARTED` 409、`EMPTY_UPLOAD` 400、`UNSUPPORTED_CONTENT_TYPE` 415、`FILE_TOO_LARGE` 413 | 不出現 |
| 影片（`detectors/errors.py`） | `UNSUPPORTED_FORMAT` 415；`NO_VIDEO_STREAM`、`ROTATION_UNSUPPORTED`、`RESOLUTION_CHANGED`、`TIMESTAMP_INVALID`、`VFR_UNSUPPORTED`、`VIDEO_TOO_LONG`、`VIDEO_TOO_SHORT`、`FRAME_TOO_NARROW`、`FRAGMENTS_INCOMPLETE`、`DECODE_FAILED` 422 | 會出現 |
| 分析與系統 | `MODEL_NOT_READY` 503、`CLEANUP_FAILED` 500、`INTERNAL_ERROR` 500；`ANALYSIS_FAILED` 只在串流中 | 會出現 |
| 前端自產 | `STREAM_INCOMPLETE`（缺終止事件）、`INVALID_RESPONSE`（格式錯誤、缺欄位、含 `NaN`）、`NETWORK_ERROR`（非主動取消的連線失敗） | 伺服器不送 |

例外對應（`job_worker.py`）：`VideoError` 用其 `code`；`ModelNotReadyError` 為 `MODEL_NOT_READY`（它是 `RuntimeError` 的子類別，須先判斷）；其他 `RuntimeError`（含任一光流方法失敗，OpenCV 的錯誤會先轉成 `RuntimeError`）為 `ANALYSIS_FAILED`；`AnalysisCancelledError` 送 `cancelled` 事件；其他例外（含磁碟與記憶體錯誤）為 `INTERNAL_ERROR`。

### 契約 CT-001

| 項目 | 內容 |
| --- | --- |
| 契約版本與路徑 | V2（CR-002；V1 為規劃基線），[contracts/CT-001.json](contracts/CT-001.json) |
| 消費端 | `static/js/ndjson.js`（NDJSON 逐行解析、終止判定）、`static/js/validation.js`（事件、理由與證據檢查）、`static/js/responses.js`（HTTP 狀態判讀、失敗統一為錯誤物件），測試入口 `node --test "tests/js/*.test.js"` |
| 提供端 | Flask 真實路由與序列化，測試入口 `python -m pytest tests/contracts` |
| 正例 | 保留任務成功（含 `limits`）；進度與心跳後接成功結果；取消事件；`202`、`204` 無本文 |
| 反例 | 跨源 403；不存在路徑 404 與不允許方法 405；未知任務 404（分析與 DELETE）；忙碌與重複上傳 409；上傳類型 415；空上傳 400；超限 413；不支援容器 415；串流中影片錯誤、模型未就緒、方法失敗、未預期錯誤；清理失敗 500；缺少終止事件；結果含 `NaN`；欄位改名（`deletion_events` → `deletions`）與錯誤物件改格式須被抓到 |
| 相容政策 | 允許新增欄位，消費端忽略不認得的欄位；移除或改名必填欄位、改變列舉值、錯誤 `code` 或其 HTTP 狀態為破壞性變更，需 CR |

## 6. 資料設計

不使用資料庫（計畫書明確排除）。資料生命週期：上傳影片只存在作業系統暫存區下本應用專屬的任務子目錄，處理完成、取消、失敗或斷線即刪除；分析數值只在記憶體，送出 `result` 後釋放；前端結果只存在目前頁面記憶體，重新整理即遺失，不寫任何瀏覽器持久儲存。模型權重是可重用應用資源，存於 TorchVision 快取（`prepare_model` 記錄來源與版本），不是任務資料。實驗資料只存在操作者指定的資料夾（預設 `datasets/`、`experiments/output/`，皆不進版本控制），不得蒐集網頁上傳內容。非預期斷電時不保證當下清除，下次啟動只清除本應用已失效的任務目錄。

## 7. 非功能需求與安全

### N01 CPU 最低基準與 CUDA 自動使用

無獨立顯卡必須可完成分析；`torch.cuda.is_available()` 為真時 RAFT 使用 CUDA。量測：分別在 CPU 與（如有）NVIDIA 環境執行，記錄實際裝置與 `flow_pairs_per_second`；未實測環境標「未實測」。

### N02 本機安全邊界與隱私

只綁定 `127.0.0.1`、關閉除錯與自動重載、同源檢查、`job_id` 不可預測且不接受路徑、上傳分塊累計大小上限 200 MiB、`no-store`；日誌為單行 JSON，含請求或任務代碼、結果與耗時，不得寫入完整 `job_id`、完整結果、使用者檔名、影像或請求內容（CORE-04、CORE-08；ASVS L1 適用項：輸入驗證、檔案上傳限制、錯誤不洩漏堆疊。未涵蓋：身分驗證、工作階段管理，因無帳號）。

### N03 取消與清理時限（LOCAL-02）

按下取消 2 秒內 UI 顯示「取消中」；寬限 5 秒；10 秒內 `204`；心跳 5 秒，寫入失敗一次或連續 3 個心跳間隔沒有收送即視為斷線（CR-003）；保留後 60 秒未上傳即釋放。前端等待保留與取消回應的 5 秒上限不屬於 LOCAL-02 的伺服器時限，以具名常數放在 `static/js/api.js`（W0053）。量測：在 CPU RAFT 推論中取消並計時，確認暫存目錄已清空。

### N04 無障礙（WEB-03 精簡版）

語意化 HTML、標籤、焦點可見、鍵盤可完成選檔→分析→播放→逐幀（空白鍵、方向鍵）、狀態不只靠顏色、錯誤可讀；只驗收桌面寬度。「方法與影片資訊」視窗開著時，空白鍵與方向鍵不控制影片，按 Esc 關閉（CR-011）。

### N05 繁體中文

介面、錯誤訊息、安裝與操作說明使用繁體中文；程式識別字、檔名、API 欄位使用英文。量測：P09 依 CT-001 錯誤碼表（含前端自產代碼）逐一檢查畫面訊息；27 個代碼都顯示對應的繁中訊息，沒有例外字串或本機路徑（W0104）。

### N06 效能量測（不承諾即時）

單調時鐘分開量測前處理、模型載入、兩種光流與整體；CUDA 計時前後同步；`flow_pairs_per_second = (N−1)/flow_elapsed_s`、`analysis_fps = N/total_analysis_s`。在展示機實測後估算等待時間（120 秒 30 FPS 共 3,599 對）。M3 Pro 以 CPU 分析 1280×720、300 幀合成影片需 42.4 秒（RAFT 每秒 7.6 對、Farneback 每秒 170 對，記憶體最高約 0.7 GB），量測時為 Python 3.12.3（W0096）。同一台 M3 Pro 於 2026-12-28 以相同的 Python 版本實測 1280×720、30 FPS 影片各 1 次：10 秒、300 幀的展示案例 1 需 28.1 秒，120 秒、3,600 幀需 358.0 秒（RAFT 每秒 10.9 對、Farneback 每秒 244 對，記憶體最高約 0.7 GB），取代原本約 8.5 分鐘的推估；兩次 10 秒影片時間不同的原因未查（W0135）。以網頁分析展示案例 2，從按下開始分析到顯示結果為 34.4 秒（W0136）。Windows 的 Ryzen 7 2700X 以 CPU 分析 640×360、300 幀影片需 49.4 秒（RAFT 每秒 6.6 對、Farneback 每秒 94 對，W0102）；早期紀錄的 182 秒不再引用。同一台 Windows（Ryzen 7 2700X、RTX 5060 Ti）分析 1280×720、500 幀的 20 秒影片，從開始分析到顯示結果，CPU 需 107.4 秒、CUDA 需 47.9 秒（W0109）；組成與適用範圍見 `docs/speed-comparison.md`。

### N07 離線執行

權重與前端資源準備完成後，斷網可開啟網頁、跑兩種方法並顯示圖表；正常分析不連 CDN。

### N08 程式品質與依賴安全（LOCAL-01、LOCAL-03）

合併前品質關卡全數通過；交付前 `pip-audit` 與第三方授權清單核對。RAFT 權重以官方檔名中的 SHA-256 前 8 碼核對，完整雜湊記錄於 `models/raft_small_metadata.json`。

目前實作與證據（W0047，2026-12-23 稽核）：`THIRD_PARTY_NOTICES` 已列出隨附資源、RAFT 權重與執行依賴；PyTorch 不在 `requirements.txt`，另以 `requirements-torch.txt` 稽核。已知漏洞的處理結論：

| 套件 | 漏洞 | 結論 |
| --- | --- | --- |
| Flask 3.1.2 | CVE-2026-27205 | 已升級至 3.1.3 |
| PyTorch 2.7.1 | CVE-2025-55551、55552、55554、CVE-2025-2999、3000、3001、3730 | 不受影響：自有程式與 RAFT Small 推論未直接呼叫 `linalg.lu`、`rot90`、`nan_to_num`、`unpack_sequence`、`jit.script`、`lstm_cell`、`ctc_loss` |
| PyTorch 2.7.1 | CVE-2026-4538 | 不受影響：不載入 pt2 檔 |
| PyTorch 2.7.1 | CVE-2026-24747 | 風險可接受：需載入惡意權重檔；本專案只載入 `prepare_model` 由官方網址下載並驗證雜湊的檔案，不接受使用者提供權重。前提是使用者的權重快取未被他人改寫 |
| Pillow 13.0.0（間接依賴） | CVE-2026-137940 | 不受影響：未使用 ImageMath；尚無修正版 |
| pytest 8.4.2（僅開發） | CVE-2025-71176 | 不影響使用者：只在 UNIX 多人共用主機的暫存目錄有風險；修正需升級至 9，暫不升級 |

2026-12-25 重跑三份稽核，漏洞項目與上表相同，沒有新增；PyTorch、TorchVision 的光流程式與自有程式仍未呼叫受影響的函式。以 Python 3.11 解析 Windows 與 macOS 的依賴，版本與 `THIRD_PARTY_NOTICES` 一致（W0096）。macOS 實際安裝後，執行依賴只有 filelock 不同：PyTorch 的安裝來源提供 4.6.1，清單原列 4.7.0；授權相同，清單已註明（W0098）；Windows 的情況相同（W0102）。

PyTorch 維持 2.7.1：升級可能改變光流數值與 CUDA 相容性，須重做驗證與調參。

## 8. 實作路線、依賴與追溯

實作順序：P01 → P02 → P03 → P04 → P05 → P06 → P07 → P08 → P09 → P10（建議日期：P01 12/22、P02 12/22～23、P03 12/23、P04 12/24、P05 12/24～25、P06 12/26～27、P07 12/27～29、P08 12/29～30、P09 12/31～1/1）。預設單一 AI；2 人小組可人工平行的候選：P04 與 P02／P03（共用前置：P01 目錄與依賴），P07 與 P05／P08（共用前置：CT-001 與 `result` 結構）。提案不代表已授權，實際分工由對應階段表格同步。延伸層 E1～E4 不排入階段。

| 需求 | 階段與前置 | 實作步驟／任務 | 產出 | 測試與驗收 | 證據 |
| --- | --- | --- | --- | --- | --- |
| R10 | [P01](phases/P01.md)；無 | P01-T01、P01-T02、P01-T03、P01-T04、P01-T06 建立骨架、依賴、環境檢查、Biome、README 骨架 | 目錄、`pyproject.toml`、`requirements*.txt`、`scripts/check_env.py`、`biome.json`、README、LICENSE | P01-AC01、P01-AC02 套件可匯入、缺 FFmpeg 有提示 | 自動測試通過 W0006，人工驗收通過 W0007 |
| N08 | [P01](phases/P01.md)；無 | P01-T05 建立 `quality.json` 並執行關卡 | `docs/ai/quality.json` | P01-AC03、P01-AC04 關卡通過、格式錯誤會失敗且忽略規則正確 | 自動測試通過 W0006，人工驗收通過 W0007 |
| R02 | [P02](phases/P02.md)；P01 | P02-T01、P02-T02、P02-T03 權重準備、雙光流、速度量測 | `scripts/prepare_model.py`、`detectors/flow.py`、`scripts/benchmark_flow.py` | P02-AC01、P02-AC02、P02-AC03、P02-AC04 離線推論、缺權重、位移正確、裝置回退 | 自動測試與人工驗收通過 W0011；真實 CUDA 於 P08 兩輪評估使用（W0085、W0090） |
| N01 | [P02](phases/P02.md)；P01 | P02-T02 裝置選擇與 CPU 回退 | `detectors/flow.py` | P02-AC01、P02-AC04 CPU 完成、CUDA 失敗回退 | 自動測試與人工驗收通過 W0011；CUDA 失敗以替身測試；真實 CUDA 於 P08 兩輪評估使用（W0085、W0090） |
| R01 | [P03](phases/P03.md)；P01 | P03-T01、P03-T02、P03-T03 探測驗證、解碼時間軸、錯誤碼 | `detectors/video.py`、`detectors/errors.py` | P03-AC01、P03-AC02、P03-AC03 時間軸、拒絕條件、縮放 | 自動測試通過 W0013，人工驗收通過 W0014 |
| R01 | [P04](phases/P04.md)；P03 | P04-T05 P03 審查修正 | `detectors/video.py`、`detectors/mp4.py`、`detectors/errors.py`、`detectors/limits.py` | P04-AC04、P04-AC05 轉封裝、剪尾、截斷、尺寸與錯誤原因 | 自動測試通過 W0020，人工驗收通過 W0023 |
| R08 | [P04](phases/P04.md)；P03 | P04-T01、P04-T02、P04-T03、P04-T04 產生器、分組、重解碼驗證、幀號片；指定調參與測試來源由 P08 實作（CR-009，W0086，見 R09） | `experiments/generate_test.py`、`experiments/frame_clips.py`、`experiments/prepare_cases.py`（W0143、W0144） | P04-AC01、P04-AC02、P04-AC03 標註正確、可重現、答案隔離 | 自動測試通過 W0022（W0016、W0018 經審查退回），人工驗收通過 W0023 |
| R01 | [P05](phases/P05.md)；P03 | P05-T05 拒絕極窄影片（CR-001） | `detectors/video.py`、`detectors/errors.py` | P05-AC06、P05-AC07 過窄拒絕、7 像素可分析 | 自動測試通過 W0027，人工驗收通過 W0028 |
| R02 | [P05](phases/P05.md)；P02、P03 | P05-T02、P05-T03 刪幀判定與分析串接 | `detectors/events.py`、`detectors/analyzer.py` | P05-AC01、P05-AC04、P05-AC05 尖峰與合併、真實 CPU 端到端、方法失敗 | 自動測試通過 W0027，人工驗收通過 W0028 |
| R03 | [P05](phases/P05.md)；P03 | P05-T01、P05-T02 共用特徵與凍結判定 | `detectors/features.py`、`detectors/events.py` | P05-AC02、P05-AC03 凍結長度與片尾、活動不足 | 自動測試通過 W0027，人工驗收通過 W0028 |
| R04 | [P05](phases/P05.md)；P02、P03 | P05-T02、P05-T03、P05-T04 狀態判定、JSON 安全、CLI | `detectors/analyzer.py`、`config.py` | P05-AC03、P05-AC04、P05-AC05 證據不足、結構完整、失敗與取消 | 自動測試通過 W0027，人工驗收通過 W0028 |
| R05 | [P06](phases/P06.md)；P05 | P06-T02、P06-T03 路由、串流與 CT-001 | `app.py`、`api_errors.py`、`static/js/ndjson.js`、`static/js/api.js`、`tests/contracts/`、`tests/js/` | P06-AC01、P06-AC02、P06-AC04 串流成功、錯誤碼、契約雙方 | 自動測試通過 W0033，人工驗收通過 W0035 |
| R06 | [P06](phases/P06.md)；P05 | P06-T01、P06-T04 任務管理、取消清理、時限常數 | `jobs.py`、`job_worker.py`、`request_handler.py`、`workspace.py`、`config.py`、`detectors/video.py` | P06-AC01、P06-AC03、P06-AC05 成功清理、取消時限、斷線與啟動清理 | 自動測試通過 W0033，人工驗收通過 W0035 |
| N02 | [P06](phases/P06.md)；P05 | P06-T02 同源、no-store、上傳限制、日誌 | `app.py`、`structured_log.py` | P06-AC01、P06-AC02、P06-AC05 結果前刪檔、跨源拒絕與超限、斷線清理 | 自動測試通過 W0033，人工驗收通過 W0035 |
| N03 | [P06](phases/P06.md)；P05 | P06-T01、P06-T04 心跳與 LOCAL-02 常數及計時測試 | `config.py`、`jobs.py` | P06-AC03、P06-AC05 取消時限、心跳失敗清理 | 自動測試通過 W0033，人工驗收通過 W0035 |
| R01 | [P07](phases/P07.md)；P06 | P07-T01 選檔、拖曳、預覽與前端檢查 | `templates/index.html`、`static/js/app.js`、`static/js/labels.js`、`static/js/player.js` | P07-AC01、P07-AC07 預覽、超限與無法播放提示 | 自動測試與瀏覽器驗證通過 W0037，人工驗收通過 W0038 |
| R04 | [P07](phases/P07.md)；P06 | P07-T02、P07-T03 狀態顯示、失敗呈現與回看 | `static/js/app.js`、`static/js/results.js`、`static/js/contract.js` | P07-AC03、P07-AC05 狀態文字、失敗不顯示未發現異常 | 自動測試與瀏覽器驗證通過 W0037，人工驗收通過 W0038 |
| R06 | [P07](phases/P07.md)；P06 | P07-T01、P07-T02 前端取消、不持久化與本機回看 | `static/js/session.js`、`static/js/app.js` | P07-AC03、P07-AC04 刪檔後仍可回看、各時點取消與重整無結果 | 自動測試與瀏覽器驗證通過 W0037，人工驗收通過 W0038 |
| R07 | [P07](phases/P07.md)；P06 | P07-T02、P07-T03、P07-T05 結果、播放器、人工驗收腳本 | `static/js/player.js`、`static/js/timeline.js`、`static/js/controls.js`、`static/js/results.js`、`static/js/snapshots.js`、`static/js/charts.js`、`tests/manual/frontend_checklist.md` | P07-AC02、P07-AC03、P07-AC08 逐幀幀號、跳轉重播與截圖、快速操作 | 自動測試與瀏覽器驗證通過 W0037，人工驗收通過 W0038 |
| N04 | [P07](phases/P07.md)；P06 | P07-T04 無障礙精簡版 | `templates/index.html`、`static/css/style.css`、`static/js/controls.js` | P07-AC06、P07-AC07 鍵盤主流程、非顏色狀態、錯誤可讀 | 自動測試與瀏覽器驗證通過 W0037，人工驗收通過 W0038 |
| R09 | [P08](phases/P08.md)；P04、P05 | P08-T01、P08-T02、P08-T03、P08-T05、P08-T06、P08-T07、P08-T08、P08-T09、P08-T10、P08-T11、P08-T14、P08-T15、P08-T16、P08-T17 評估器、調參、比較輸出、凍結單特徵對照（CR-005）、補充比較（CR-006）、調參前修正、標註與門檻核對、第二輪調參與測試（CR-009，產生器、資料集、調參與測試已完成）、新舊凍結規則比較（CR-010） | `experiments/evaluate.py`、`annotations.py`、`reports.py`、`tuning.py`、`scoring.py`、`pipelines.py`、`measurement.py`、`environment.py`、`config.py` 最終值；`tests/experiments/conftest.py`、`.gitattributes` | P08-AC01、P08-AC02、P08-AC03、P08-AC06、P08-AC07、P08-AC08、P08-AC09、P08-AC13、P08-AC14、P08-AC15、P08-AC20、P08-AC21、P08-AC22、P08-AC23、P08-AC24 可重現、N/A 與失敗、實測結果、凍結對照、補充比較、硬體與解析度、樣本不足標示、第二輪結果 | P08-AC01、P08-AC02 自動測試通過 W0044；P08-AC06 自動測試通過 W0048；P08-AC07、P08-AC08 自動測試通過 W0049；P08-AC09 自動測試通過 W0053；P08-AC13、P08-AC14 自動測試通過 W0055；P08-AC15 自動測試通過 W0061；P08-AC20 自動測試通過 W0076；P08-AC03 以實際影片測試通過 W0085；P08-AC21 自動測試通過 W0086；P08-AC23 自動測試與第一輪特徵重算通過 W0087；P08-AC22 以實際影片測試通過 W0090；P08-AC24 以第二輪特徵比較通過 W0091 |
| R03 | [P08](phases/P08.md)；P05 | P08-T07、P08-T12、P08-T17 凍結證據列出有效接點數、凍結期間不列刪幀（CR-007）、合併被切斷的凍結（CR-010） | `detectors/events.py`、`static/js/labels.js`、`config.py` | P08-AC10、P08-AC11、P08-AC16、P08-AC23、P08-AC24 單側有效接點不足時列出條件、足夠時全部符合、凍結期間只註記、切斷時合併、第二輪比較 | 自動測試通過 W0050、W0061、W0087；P08-AC24 以第二輪特徵比較通過 W0091 |
| R06 | [P08](phases/P08.md)；P07 | P08-T07 請求逾時與保留途中取消的結果 | `static/js/api.js`、`static/js/session.js` | P08-AC10、P08-AC11 逾時與斷線不誤報已取消、正常清理後顯示已取消 | 自動測試通過 W0050 |
| R07 | [P08](phases/P08.md)；P07 | P08-T07、P08-T08、P08-T13 影格核對與播放位置、提示清除與曲線標記 | `static/js/player.js`、`static/js/app.js`、`static/js/charts.js` | P08-AC10、P08-AC11、P08-AC18 未核對不標相符、位置前進、已核對維持相符、跳轉與曲線標記正確 | 自動測試與內建 Chromium 驗證通過 W0053；P08-AC18 自動測試通過 W0061；正式版 Chrome、Edge 的逐幀與跳轉以自動操作通過 W0106 |
| R05 | [P08](phases/P08.md)；P06 | P08-T12、P08-T13 錯誤訊息、拒絕原因的日誌、前端解析拆檔 | `app.py`、`api_errors.py`、`structured_log.py`、`static/js/responses.js`、`static/js/validation.js`、`static/js/outcomes.js` | P08-AC17、P08-AC19 上限依實際設定、日誌有原因且不含路徑、契約案例相符 | 自動測試通過 W0061，CT-001 不變 |
| R10 | [P08](phases/P08.md)；P02 | P08-T12 權重核對與環境檢查訊息 | `scripts/prepare_model.py`、`scripts/check_env.py` | P08-AC17、P08-AC19 權重不符時停止、相符時記錄版本、PyTorch 無法載入時說明 | 自動測試通過 W0061 |
| R02 | [P08](phases/P08.md)；P02 | P08-T06、P08-T07、P08-T12 顯示卡載入失敗的 CPU 回退、量測工具改用正式影格、凍結期間不列刪幀 | `detectors/flow.py`、`detectors/analyzer.py`、`scripts/benchmark_flow.py` | P08-AC07、P08-AC12、P08-AC16 失敗時改用 CPU、量測影格與產品相同、凍結期間只註記 | 自動測試通過 W0049、W0053、W0061；真實 CUDA 於 P08 兩輪評估使用（W0085、W0090） |
| N06 | [P08](phases/P08.md)；P04、P05 | P08-T01、P08-T07 耗時與 FPS 統計、量測工具改用正式影格 | 評估報表 | P08-AC02、P08-AC03、P08-AC12 失敗耗時排除、分方法耗時 | P08-AC02 失敗耗時排除與分方法耗時自動測試通過 W0044；P08-AC12 自動測試通過 W0053；P08-AC03 以實際影片測試通過 W0085 |
| R10 | [P09](phases/P09.md)；P08 | P09-T01、P09-T02、P09-T04 README、跨平台實測、展示準備 | README、展示錄影 | P09-AC01、P09-AC02 新環境離線分析、未實測標示 | README 與平台標示完成 W0096；macOS、Windows 新環境實測通過 W0098、W0102；展示案例、錄影與流程完成 W0112；使用者回報展示機分析案例 2 結果相符 W0122 |
| N05 | [P09](phases/P09.md)；P07 | P09-T05 端到端回歸與繁中檢查 | 驗收紀錄 | P09-AC03、P09-AC04 全清單通過、錯誤訊息繁中 | 自動操作與品質關卡通過 W0104、W0121；人工驗收通過 W0123 |
| R07 | [P09](phases/P09.md)；P07 | P09-T06 結果頁改版後重驗（CR-011） | `templates/index.html`、`static/css/style.css`、`static/js/app.js`、`static/js/results.js`、`static/js/charts.js`、`static/js/comparison.js`、`static/js/events.js`、`static/js/labels.js`、`static/js/dom.js`、`tests/manual/frontend_checklist.md` | P09-AC06、P09-AC07 同屏檢視、並排對照、缺少影格與無法核對的說明 | 自動檢查通過 W0094；正式版 Chrome、Edge 視窗自動操作通過 W0106；使用者接受以此代替人工操作 W0107 |
| N04 | [P09](phases/P09.md)；P07 | P09-T06 結果頁改版後的鍵盤操作（CR-011） | `templates/index.html`、`static/js/controls.js` | P09-AC06、P09-AC07 以鍵盤選取事件、視窗開著時按鍵不控制影片 | 自動檢查通過 W0094；正式版 Chrome、Edge 視窗自動操作通過 W0106；使用者接受以此代替人工操作 W0107 |
| N07 | [P09](phases/P09.md)；P02、P07 | P09-T02 斷網實測 | 驗收紀錄 | P09-AC01、P09-AC05 斷網分析、無外部請求 | macOS、Windows 通過 W0098、W0102，以封鎖外部連線測試 |
| N08 | [P08](phases/P08.md)；P01 | P08-T04 依賴漏洞處理與授權清單（CR-004） | `requirements*.txt`、`THIRD_PARTY_NOTICES` | P08-AC04、P08-AC05 授權清單與漏洞處理 | 自動驗證通過 W0047 |
| N08 | [P09](phases/P09.md)；P01 | P09-T03、P09-T05 交付前複查漏洞與授權、關卡重跑 | `THIRD_PARTY_NOTICES`、稽核結果 | P09-AC02、P09-AC03 漏洞與授權處理、關卡全通過 | 漏洞與授權複查完成 W0096；修正小問題後重跑稽核與品質關卡通過 W0121，之後若改程式須重跑 |
| R06 | [P09](phases/P09.md)；P07 | P09-T07 上傳停住時自行結束（HC-001） | `static/js/session.js`、`static/js/app.js` | P09-AC08、P09-AC09 停住後說明原因並可重試、不誤停正常上傳 | 自動測試與 Chrome、Edge 實際操作通過 W0121 |
| R07 | [P09](phases/P09.md)；P07 | P09-T07 曲線一出現就符合外框（HC-001） | `static/js/charts.js` | P09-AC08、P09-AC09 沒有尺寸不符的影格、切換正常 | 自動測試與 Chrome、Edge 實際操作通過 W0121 |
| R10 | [P09](phases/P09.md)；P01 | P09-T07 環境檢查核對程式名稱（HC-001） | `scripts/check_env.py` | P09-AC08、P09-AC09 正確時可用、找錯程式時說明 | 自動測試與實際執行通過 W0121 |
| R07 | [P10](phases/P10.md)；P09 | P10-T01、P10-T04 定格核對、播放中途失敗提示（HC-002） | `static/js/player.js`、`static/js/snapshots.js`、`static/js/comparison.js`、`static/js/app.js` | P10-AC01、P10-AC02 切換分頁後仍可核對、播放失敗時說明 | 自動測試與 Chrome 實際操作通過 W0131、W0133；播放中途失敗以模擬驗證；人工驗收通過 W0134 |
| R06 | [P10](phases/P10.md)；P09 | P10-T01、P10-T04 影片檔無法讀取時的說明（HC-002） | `static/js/session.js`、`static/js/app.js` | P10-AC02、P10-AC03 不誤稱無法連線、既有流程不變 | 自動測試與 Chrome 實際操作通過 W0131、W0133；人工驗收通過 W0134 |
| R09 | [P10](phases/P10.md)；P09 | P10-T02 評估讀檔失敗訊息與重複常數（HC-002） | `experiments/evaluate.py`、`experiments/reports.py`、`experiments/tuning.py` | P10-AC03、P10-AC04 雜湊不變、訊息不含路徑 | 自動測試通過 W0131、W0133；人工驗收通過 W0134 |
| R10 | [P10](phases/P10.md)；P09 | P10-T02、P10-T03、P10-T04 環境檢查解碼、量測工具、文件更正（HC-002） | `scripts/check_env.py`、`scripts/benchmark_flow.py`、README、`docs/` | P10-AC03、P10-AC04、P10-AC05 不誤報、說明正確 | 自動測試與文件核對通過 W0131、W0133；人工驗收通過 W0134 |
| N02 | [P10](phases/P10.md)；P09 | P10-T02 日誌測試補查上傳內容（HC-002） | `tests/api/test_logs.py` | P10-AC03、P10-AC04 上傳內容寫進日誌時測試失敗 | 自動測試與反向驗證通過 W0131、W0133；人工驗收通過 W0134 |
| N05 | [P10](phases/P10.md)；P09 | P10-T03 文件更正（HC-002） | `docs/presentation-brief.md`、`docs/evaluation-results.md` | P10-AC03、P10-AC05 說明正確 | 文件核對 W0131；人工驗收通過 W0134 |

## 9. 測試與整體驗收

### 測試層次

- 單元（pytest）：`detectors/` 的時間軸、特徵、MAD、凍結、合併、狀態；合成數值序列精確驗證（TEST-02 測試先行）。
- 整合（pytest＋Flask test client）：API、串流、取消、清理、錯誤碼；測試影片於執行時由程式產生到 `tmp_path`，不進版本控制（D12）。
- 契約：CT-001 V2 提供端 `python -m pytest tests/contracts`（含錯誤碼表與 `detectors/errors.py` 一致）、消費端 `node --test "tests/js/*.test.js"`。
- 端到端真實 RAFT：至少一個不用模擬 RAFT 的 CPU 案例（P05-AC04、P09-AC01）。
- 前端人工驗收：`tests/manual/frontend_checklist.md`，Chrome／Edge 以帶幀號測試片逐項勾選並截圖。

### 必要品質關卡（LOCAL-01，P01-T05 建立後生效）

| 檢查 | 工作目錄 | 指令 | 成功條件 |
| --- | --- | --- | --- |
| Python lint | `.` | `ruff check .` | 結束碼 0 |
| Python 格式 | `.` | `ruff format --check .` | 結束碼 0 |
| JS 檢查 | `.` | Biome 固定版本 `check static/js tests/js` | 結束碼 0 |
| 後端測試 | `.` | `python -m pytest` | 結束碼 0 |
| CT-001 消費端 | `.` | `node --test "tests/js/*.test.js"` | 結束碼 0 |
| CT-001 提供端 | `.` | `python -m pytest tests/contracts` | 結束碼 0 |

本機執行 `python3 docs/ai/quality.py`；未啟用 CI。交付前另執行 LOCAL-03。

### 整體驗收

P09 納入計畫書 §8.1 全部驗收清單：真實雙光流、錯誤訊息、合成情境、兩方法不一致、播放器操作、各時點取消、無持久化、新環境離線。驗收人為組長；只有必要條件全通過、文件同步、組長明確簽收才結案。退回時階段標「需修改」並保留證據。

## 10. 開發、部署與維護

- 必要工具：Python 3.11、FFmpeg／ffprobe（PATH）、Git；開發另需 Node.js LTS（Biome 與 `node --test`）。版本實測後寫入 README。
- 啟動：`python -m venv .venv` → 啟用 → 安裝 PyTorch／TorchVision → `python -m pip install -r requirements.txt`（開發加 `requirements-dev.txt`）→ `python -m scripts.prepare_model` → `python app.py`。
- 環境變數：無必要環境變數；設定在 `config.py`。
- 部署：不部署，只在本機執行（FLASK-04 例外）。CI：未納入，加入前另行核准。
- 支援平台：Windows、macOS 已實測（W0098、W0102）；Linux 未實測。注意 Windows `spawn` 需 `if __name__ == "__main__"`、檔案鎖定需先關閉解碼器再刪檔、路徑大小寫與換行差異。
- 維護交接：依 `AGENTS.md` 與 `docs/ai/STATUS.md`；結案後由組長負責維護（D28）。

## 11. 決策、風險與變更歷程

| ID／日期 | 問題與選項 | 決定、理由與代價 | 影響需求／階段 | 確認依據 |
| --- | --- | --- | --- | --- |
| D01 2026-12-21 | 規則組選擇 | 採 CORE、GIT、TEST、PY、FLASK、API、JS、WEB | 全部／P01～P09 | 確認摘要、W0001 |
| D02 2026-12-21 | 原案全範圍平移 vs 分兩層 | 依建議修改：分展示必備與延伸兩層，從 12/22 重排（[ADR-002](decisions/ADR-002.md)） | R07、R09／P07、P08 | 訪談、W0001 |
| D03 2026-12-21 | 版本控制 | 訪談新增：Git、main＋短期功能分支、繁中 commit（GIT-02） | 全部 | 訪談、W0001 |
| D04 2026-12-21 | 前端測試方式 | 訪談新增：後端 pytest 自動化＋前端人工驗收腳本；不用 Playwright | R07／P07、P09 | 訪談、W0001 |
| D05 2026-12-21 | 依賴鎖定 | 訪談新增：`==` 固定、PyTorch 指令列 README、dev 分檔；不用 pip-tools | R10／P01 | 訪談、W0001 |
| D06 2026-12-21 | 程式品質工具 | 訪談新增：Ruff；PY-04 例外不做型別檢查 | 全部 Python | 訪談、W0001 |
| D07 2026-12-21 | JS lint | 訪談新增：Biome，不建 npm 專案 | P01、P06、P07 | 訪談、W0001 |
| D08 2026-12-21 | 伺服器與架構 | 計畫書指定架構（[ADR-001](decisions/ADR-001.md)）；FLASK-04 例外沿用內建伺服器 | R05、R06／P06 | 訪談、W0001 |
| D09 2026-12-21 | 無障礙 | 訪談新增：WEB-03 精簡版 | N04／P07 | 訪談、W0001 |
| D10 2026-12-21 | 補充建議 | 採用 LOCAL-01 品質關卡、LOCAL-02 時限數值、LOCAL-03 漏洞與授權 | N03、N08／P01、P06、P09 | 訪談、W0001 |
| D11 2026-12-21 | 契約消費端測試 | 訪談新增：`node --test` 驗證 `static/js/ndjson.js` | R05／P06 | 訪談、W0001 |
| D12 2026-12-21 | 影片版本控制 | 訪談新增：所有影片不入庫，測試時即時產生 | R08／P01、P03、P04 | 訪談、W0001 |
| D13 2026-12-21 | 專案授權 | 訪談新增：MIT＋THIRD_PARTY_NOTICES | R10／P01、P09 | 訪談、W0001 |
| D14 2026-12-21 | README 結構與平台 | 核心六章＋資料生命週期、模型來源與授權、已知限制；支援 Windows／macOS／Linux，Chrome／Edge 驗收 | R10／P01、P09 | 訪談、W0001 |
| D15 2026-12-21 | 驗收人與模式 | 2 人小組、組長簽收、Standard 模式、預設單一 AI | 全部 | 訪談、W0001 |
| D16 2026-12-23 | 評估與展示用的電腦 | 評估用 RTX 5060 Ti，1/2 展示用 MacBook Pro M3 Pro；代價是展示時只用 CPU，等待較久，需用短片或預先分析 | N01、R10／P08、P09 | 使用者回覆、W0051 |
| D17 2026-12-23 | 評估影片來源 | 從 Pexels、Pixabay、Coverr、Mixkit 手動下載，只在本機評估，不公開原檔與產生的版本；作者與網址記在 `docs/video-sources.md`，簡報列出來源。代價是他人重現時須自行下載 | R09／P08 | 使用者回覆、W0051、W0052、W0068 |
| D18 2026-12-23 | 實測平台與交付 | 實測 Windows、macOS，Linux 標「未實測」；專案放 GitHub；公開的 Google 雲端只放自錄影片產生的正常、刪幀、凍結版本與答案說明，自錄影片不加入 P08 評估 | R10／P09 | 使用者回覆、W0051、W0052 |
| D19 2026-12-23 | 評估規模與分組 | 約 30 個來源，以 `--tune-sources 10` 分出 10 個調參、其餘測試；代價是處理時間增加（[CR-008](changes/CR-008.md)） | R09／P08 | 使用者回覆、W0064 |
| D20 2026-12-24 | 第二輪調參與測試 | 第一輪完成後，以現有 43 個來源全部調參、40 個新來源測試，兩輪結果都保留；代價是需修改產生器的分組方式並增加分析時間（[CR-009](changes/CR-009.md)） | R08、R09／P08 | 使用者回覆、W0080 |
| D21 2026-12-24 | 一次凍結被關鍵影格切成兩筆 | 第二輪調參前修正，只合併相隔 1 組壓縮殘差的兩段；代價是兩輪規則不同，須註明（[CR-010](changes/CR-010.md)） | R03、R09／P08 | 使用者回覆、W0087 |
| D22 2026-12-25 | 結果頁的排法 | 影片與資料同屏的左右排法；代價是 P07 的前端須重驗，事件很多時在區塊內捲動（[CR-011](changes/CR-011.md)） | R07、N04／P07、P09 | 使用者回覆、W0094 |
| D23 2026-12-28 | 速度比較影片的放置 | 只把 4 倍速的 CPU 與 CUDA 比較影片放在小組的雲端資料夾供組員下載，是 D17、D18 的例外；代價是畫面含 Pixabay 評估影片，須註明來源，原檔與產生的版本仍不上傳 | R10／P09 | 使用者回覆、W0110 |
| D24 2026-12-28 | 展示案例的影片 | 用已下載的 Pixabay、Coverr 影片剪成 5 部 10 秒案例，GPU 預先錄影，現場選一部操作；取代 W0097 的繪製版，也不等自錄影片。代價是素材參加過評估，只能當功能示範，且不放上公開雲端 | R10／P09 | 使用者回覆、W0112 |
| D25 2026-12-28 | 展示影片的交付 | 展示案例與操作錄影放在小組的雲端資料夾供組員製作簡報，是 D18、D24 的例外；`datasets/demo_showcase` 只有手冊與空資料夾進版本控制，影片仍排除。代價是畫面含 Pixabay、Coverr 素材，連結只能給組員，須註明來源 | R10／P09 | 使用者回覆、W0115 |
| D26 2026-12-28 | 組員姓名與分工 | 只寫在簡報，`LICENSE` 維持「FrameGuard contributors」；代價是從授權檔看不出作者 | R10／P09 | 使用者回覆、W0118 |
| D27 2026-12-28 | E4 的 140 部完整評估 | 以 P08 的兩輪評估視為已涵蓋，不另外執行；簡報寫實際數量，不寫成另做過 140 部評估 | R09／P08、P09 | 使用者回覆、W0118 |
| D28 2026-12-28 | 全案結案 | 簽收範圍為 P01～P09，交付版本為 `main` 的 5c0f573，後續維護人為組長；接受 PyTorch 2.7.1 的已知漏洞、Linux 未實測、Mac 只試跑案例 2，E1～E3 不做，以後要做須另行核准 | 全部 | 使用者回覆、W0125 |
| D29 2026-12-28 | 繳交文件的安排 | AI 使用說明獨立成 `docs/ai-usage.md`，自行實作的範圍寫在 README，第三方來源與論文集中在 `THIRD_PARTY_NOTICES`；README 保留產生測試資料，開發用的指令移到 `docs/development.md` | R10／P09 | 使用者回覆、W0126 |
| D30 2026-12-30 | `datasets` 的安排與老師測試 | 取代 D25 的資料夾安排：`cases`、`cpu_vs_cuda`、`recordings` 直接放在 `datasets`，進版本控制的只有 `datasets/README.md` 與空資料夾；老師依說明從素材網站下載 3 部原片，放進預先建好的 `datasets/cases/download`，執行 `python -m experiments.prepare_cases` 一次完成剪輯、測試影片與答案。`cpu_vs_cuda`、`recordings` 的內容不提供給老師，展示手冊移到 `docs/demo-guide.md`。代價是老師拿不到小組的 5 部案例，測試影片的修改位置也可能和小組電腦上的不同，以各自的 `answers.csv` 為準 | R10／P09 | 使用者回覆、W0142、W0143 |
| D31 2026-12-30 | README 精簡 | 取代 D29「README 保留產生測試資料」的部分：README 只留一般使用者需要的內容，製作測試影片只教 `prepare_cases` 一種做法，步驟集中在 `datasets/README.md`；評估用的產生指令移到 `docs/development.md`，執行設定、實測時間與較少遇到的限制移到新的 `docs/usage-notes.md`。各平台實測狀態、安裝、授權、自行實作範圍與 AI 使用說明保留 | R10／P09 | 使用者回覆、W0145 |

- W0007：P01人工驗收通過，階段由待驗收改為已完成；需求、規格與驗收條件無變更，P02仍待開始且未取得開工授權。

- W0006：環境檢查修正為一次探測並驗證 FFmpeg／FFprobe 的版本命令退出碼；無效執行檔不得視為可用，並補測試與公開函式型別標註，影響 R10／P01。

### 風險

| 風險 | 影響 | 緩解 | 觸發條件 |
| --- | --- | --- | --- |
| 時程緊（約 11 天含跨年） | 延誤展示 | 兩層範圍；P02 優先驗證 RAFT；人工平行 | 任一階段延誤超過 1 天 |
| CPU RAFT 速度慢 | 展示等待過長 | 先短片驗收；展示時可預先分析並標示 | P02 實測每秒對數過低 |
| 瀏覽器無法精確逐幀 | R07 驗收失敗 | 明示限制；延伸 E1 | P07-AC02 失敗 |
| Windows spawn／檔案鎖 | 清理失敗 | 先關閉資源再刪；P09 實測 | Windows 實測失敗 |
| 缺少授權原始影片 | P08 無法評估 | 盡早拍攝或取得授權片 | P04 完成時仍無來源 |

### 待決問題

無。

### 規格演進與實作證據

- W0151：使用者授權將 W0142～W0150 的變更合併到 `main`；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0150：正文不變；使用者授權提交並推送 W0148～W0150，需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0149：R10 與實驗工具的現況更新為 `datasets/README.md` 的步驟與新增的 `output_folder.py`；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0148：正文不變；以網站下載的原檔完整試跑老師的操作步驟，依實測結果更新 `datasets/README.md`，需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0147：正文不變；使用者授權提交並推送 W0142～W0147，需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0146：正文不變；依第二次審查整理產生器的共用程式並補充說明文件，產生的標註與答案逐位元組相同，需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0145：新增 D31，精簡 README 與 `datasets/README.md`，細節移到 `docs/development.md` 與 `docs/usage-notes.md`；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0144：依審查修正 `prepare_cases.py`：答案表寫入失敗時清除未完成的輸出，看不出變化的版本在 `answers.csv` 的「備註」標示，輸出資料夾已有內容時寫出位置與做法；第 3 章實驗工具與 R08 追溯列補上此程式。產生版本、選位、判定規則、門檻、驗收條件與 CT-001 不變。
- W0143：R08 新增一鍵準備指令 `experiments/prepare_cases.py` 與中文答案表 `answers.csv`，更新 D30；產生版本、選位、判定規則、門檻、驗收條件與 CT-001 不變。
- W0142：新增 D30，`datasets` 改為可供老師自行下載、處理並核對答案，取代 D25 的資料夾安排；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0141：使用者授權將 W0139、W0140 的文件更新合併到 `main`；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0140：使用者授權提交並推送 W0139 的文件更新；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0139：更新 R10 的 AI 使用說明，補上 P10 與 Claude Code 修改簡報；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0138：使用者授權將 W0135～W0137 的文件更新合併到 `main`；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0137：使用者授權提交並推送 W0135、W0136 的文件更新；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0136：更新 N06，補上 M3 Pro 以網頁分析展示案例 2 的時間；記錄展示案例 3 在 M3 Pro 上 RAFT Small 未達門檻、與 Windows 結果不同；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0135：更新 N06，M3 Pro 分析 120 秒影片的時間由推估約 8.5 分鐘改為實測 358.0 秒，並補上 10 秒影片的重測結果；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0134：P10 人工驗收通過，HC-002 結案；第 2 章現況改為 P01～P10 完成。需求、判定規則、門檻與 CT-001 不變。
- W0133：依 HC-002 的審查結果補修 R06、R07、R09 的實作並更新證據；需求、判定規則、門檻與 CT-001 不變。
- W0132：HC-002 的 P10 修正經審查後重開 R06、R07、R09 的任務；需求、判定規則、門檻與 CT-001 不變。
- W0131：P10 依 HC-002 完成並送驗。R06、R07、R09、R10、N02 的實作證據更新，R08、R07 的過期說明與支援平台改為實測狀態；需求、判定規則、門檻與 CT-001 不變。
- W0130：依 HC-002 新增 P10，修正 R06、R07、R09、R10、N02、N05 的實作與文件問題；需求、判定規則、門檻與 CT-001 不變。
- W0129：登記 W0126～W0128 文件變更的合併授權與品質關卡結果；正文、需求與驗收條件不變，因為只有交付紀錄。
- W0128：README 最後補上原始計畫書與 project-pilot-kit 的連結；正文、需求與驗收條件不變，因為只調整文件入口。
- W0127：更正 R02 過期的現況說明，CUDA、實拍影片與門檻改為實際狀態；新增簡報資料 `docs/presentation-brief.md`。需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0126：依課程繳交規定新增 D29，更新 R10 的文件證據；需求、判定規則、門檻、驗收條件與 CT-001 不變，全案維持結案。
- W0125：全案結案，新增 D28，第 10 章補上後續維護人，HC-001 的合併事項完成；證據索引為第 8 章追溯表與各階段的驗收表。需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0124：正文不變，只登記合併到 `main` 的授權與合併前檢查結果。
- W0123：P09 驗收通過，CR-002、CR-011 結案；依 HC-001 的後續處理更新第 2 章現況與 N05 的驗收證據，需求、判定規則、門檻與 CT-001 不變。
- W0122：依 HC-001 更新 R10 的證據，展示機已試跑案例 2 且結果相符；需求、判定規則、門檻與驗收條件不變。
- W0121：修正 HC-001 的 3 個小問題，更新 R06、R07、R10 的實作與證據、第 2 章現況，第 8 章新增 P09-T07、P09-AC08、P09-AC09；需求、判定規則、門檻與 CT-001 不變。
- W0120：依 HC-001 更正第 5、9 章的前端測試指令寫法，與 LOCAL-01、TEST-01、TEST-02、JS-01、JS-02、JS-03 的更正一致；需求、必要檢查與驗收條件不變。
- W0119：登記交付前健檢 HC-001，規格正文不變；程式與門檻和規格一致，套件漏洞與第 7 章的處理結論相同。
- W0118：新增 D26、D27，第 1 章的組員分工與第 2 章的 E4 改為已決定，待決問題全部解除；需求與驗收條件不變。
- W0117：正文不變，只在展示手冊補充兩個影片資料夾的用途。
- W0116：正文不變，只在展示手冊與 README 註明展示資料夾的用途。
- W0115：新增 D25，記錄展示影片以小組雲端資料夾交付、手冊與空資料夾進版本控制；需求與驗收條件不變。
- W0114：正文不變，只在展示手冊說明案例重點與漏抓原因，判定規則與門檻未修改。
- W0113：正文不變，只重錄展示操作影片並更新展示手冊，不影響需求、架構與驗收條件。
- W0112：新增 D24 並移除已決定的展示影片待決事項，更新第 8 章 R10 的展示準備證據；需求與驗收條件不變。
- W0111：登記提交與推送的授權，規格正文不變。
- W0110：新增 D23，記錄速度比較影片放在小組雲端資料夾，並在 N06 連到 `docs/speed-comparison.md`；需求與驗收條件不變。
- W0109：更新 N06，加入 Windows 上 CPU 與 CUDA 分析同一部 20 秒影片的時間；需求與驗收條件不變。
- W0108：登記提交與推送的授權，規格正文不變。
- W0107：更新第 8 章 R07、N04 的驗收依據：使用者接受以自動操作結果代替 5 個人工步驟；需求與驗收條件不變。
- W0106：更新第 8 章 R07、N04 的正式版 Chrome、Edge 證據；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0105：登記提交與推送的授權，規格正文不變。
- W0104：依 CR-002 完成錯誤碼逐一檢查，更新 N05 的檢查結果，以及第 8 章 N05、R07、N04、N08 的證據；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0103：更正展示影片存放位置的紀錄，規格正文不變。
- W0102：更新 R10 現況、N06 的 Windows 量測、N08 的套件版本，以及第 8 章 R10、N07 的 Windows 證據；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0101：登記合併到 `main` 的授權與品質檢查結果，規格正文不變。
- W0100：登記提交與推送的授權，規格正文不變。
- W0099：更新 R10 現況，README 新增自製測試影片的步驟；只說明既有工具，需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0098：更新 R10 現況、N08 的套件版本差異，以及第 8 章 R10、N07 的 macOS 證據；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0097：備妥 8 部程式繪製的展示影片，待決問題新增展示影片的選擇；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0096：完成 README 與依賴複查，更新 R10 現況、N06 的展示機量測、N08 的複查結果、第 8 章 R02、N01、R10、N08 的證據，並更正第 9 章消費端測試指令（目錄寫法在 Node 24 會失敗，`quality.json` 原本就正確）；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0095：P09 取得開工授權，第 1 章現況更新進度；需求、判定規則、門檻、驗收條件與 CT-001 不變。
- W0094：登記 CR-011，修訂 R07 主流程的呈現方式與第 5 章畫面，N04 補上視窗的按鍵行為，第 1 章現況、第 4 章檔案與第 8 章 R07、N04 同步更新，新增 D22、P09-T06、P09-AC06、P09-AC07；依據為使用者選定的排法。P07-AC03 原條文與簽收保留，新的截圖條件寫在 P09-AC06。分析流程、判定規則、門檻、播放定位與 CT-001 不變。
- W0093：P08 驗收通過，CR-004、CR-005、CR-006、CR-007、CR-008、CR-009、CR-010 結案；第 1 章現況、E4 與待決問題更新進度，需求、門檻、判定規則、指標與 CT-001 不變。
- W0092：P08 送驗，第 1 章現況與待決問題更新進度，兩輪成績的檢視合併為一項；需求、門檻、判定規則、指標與 CT-001 不變。
- W0091：CR-009 與 CR-010 的第二輪比較完成，第 1 章現況、R03 現況、第 8 章 R03、R09 與待決問題更新進度；凍結規則、門檻、需求、指標與 CT-001 不變。
- W0090：CR-009 的第二輪測試完成，第 1 章現況、R03 與 R09 現況、第 8 章 R09 與待決問題更新進度；門檻、需求、判定規則、指標與 CT-001 不變。
- W0089：CR-009 的第二輪調參完成，第 2 章現況、R09 現況、第 8 章 R09 與待決問題更新進度；`config.py` 改用第二輪門檻，需求、判定規則、指標與 CT-001 不變。
- W0088：CR-009 的第二輪資料集產生並核對完成，第 1 章現況、第 8 章 R09 與待決問題更新進度；需求、判定規則、指標、標註格式與 CT-001 不變。
- W0087：依 CR-010 修改 R03 主流程，兩段凍結中間只隔 1 組壓縮殘差時合併；名詞表的壓縮殘差、R03 與 R09 現況、第 8 章 R03、R09 同步更新，新增 D21 並移除對應的待決問題；依據為第一輪 301 個版本的特徵重算。CR-009 的第二輪改用修正後的凍結規則，調參與測試來源不變。計分方式、門檻與 CT-001 不變。
- W0086：CR-009 的產生器修改完成：R08 主流程、失敗流程與實作證據增列指定分組與同時處理，第 8 章 R08、R09 更新 P08-AC21 的證據；判定規則、指標、標註格式與 CT-001 不變。
- W0085：第 2 章現況、R09 現況與第 8 章證據更新為第一輪測試完成，待決問題新增凍結被關鍵影格切成兩筆；依據為 `experiments/output/test` 的報表與影格核對，需求、判定規則與驗收條件不變。
- W0084：CR-009 的判定規則與驗收條件不變；依使用者要求新增 `docs/tuning-parameters.md` 記錄兩輪的參數值，第一輪已填，第二輪由 P08-T16 填入。
- W0083：正文不變，只記錄使用者同意 CR-009 的第二輪規則；需求、判定規則與驗收條件不變。
- W0082：第 2 章現況與第 3 章 R09 現況更新為第一輪調參完成、門檻已寫入 `config.py`，刪幀門檻的搜尋上限由 20 倍改為 500 倍；依據為 P08-T02 的實際調參與操作清單的邊緣警告處理方式，需求、判定規則與驗收條件不變。
- W0081：正文不變，只在 `docs/video-sources.md` 註明 83 部評估影片各自的處理方式；需求、判定規則與驗收條件不變。
- W0080：依 CR-009，第 2 章的評估規模增加第二輪，第 8 章 R09 新增 P08-T15、P08-T16、P08-AC21、P08-AC22，R08 加註指定來源的實作位置，新增 D20 並更新 E4 與待決事項；判定規則、指標與 CT-001 不變，程式不變。
- W0079：正文不變，只記錄 P08 資料集產生完成並開始調參；需求、判定規則與驗收條件不變。
- W0078：正文不變，只記錄 P08 解除阻塞並開始產生資料集；需求、判定規則與驗收條件不變。
- W0077：正文不變，只提交並合併 W0074～W0076 的變更；需求、判定規則與驗收條件不變。
- W0076：第 8 章 R09 補上 P08-T14 的產出，P08-AC20 改以 W0076 為證據並涵蓋模組與套件版本；需求與判定規則不變。
- W0075：第 8 章 R09 新增 P08-T14、P08-AC20，測試不再受執行電腦有無顯示卡影響；需求、判定規則與既有驗收條件不變。
- W0074：正文不變，只記錄評估用電腦環境就緒與試跑結果；需求、判定規則與驗收條件不變。
- W0073：正文不變，只提交並推送 W0070～W0072 的文件變更；需求、判定規則與驗收條件不變。
- W0072：正文不變，只縮小一部評估影片的檔案；需求、判定規則與驗收條件不變。
- W0071：更新第 11 節待決事項：評估影片 43 部已備妥，待產生資料集；需求、判定規則與驗收條件不變。
- W0070：更新第 11 節待決事項：影片出處已補齊，緩慢移動候選待下載與檢查；需求、判定規則與驗收條件不變。
- W0069：正文不變，只提交並合併 W0064～W0068 的文件變更；需求、判定規則與驗收條件不變。
- W0068：修訂 D17：評估影片來源由 Pexels 增為 Pexels、Pixabay、Coverr、Mixkit，並新增逐部來源清單；需求、判定規則與驗收條件不變。
- W0067：R09 的評估影片增為 38 部並完成檢查、修改與命名；需求、評估規模、指標與判定規則不變，正文只更新待決事項的進度。
- W0066：R09 的評估影片修改完成，現有 27 部可用，另有 12 部候選待下載；需求、評估規模、指標與判定規則不變，正文只更新待決事項的進度。
- W0065：R09 的評估影片已下載 33 部並完成檢查與命名，待剪短、重新封裝與補片；需求、評估規模、指標與判定規則不變，正文只更新待決事項的進度。
- W0064：依 CR-008，第 2 章的評估規模由約 5 個來源調參、5～10 個測試改為約 10 個調參、約 20 個測試，P08-AC03 同步調整，新增 D19 並註記 E4；R09 的流程、指標與判定規則不變，程式不變。
- W0063：正文不變，只記錄 W0061、W0062 的變更合併至 `main`。
- W0062：正文不變，只記錄 W0061 的修正提交並推送至 `fix/p08-project-review`。
- W0061：依 CR-007 修改 R02、R03 的凍結邊界範圍（由起點與恢復點改為整段凍結）與 R09 的調參方式（固定起點、較寬範圍、邊緣警告、規則版本核對）；更正 R10 現況、第 5 章例外對應的檔案、名詞表的管線名稱與 N08 的權重核對；新增 P08-T11～P08-T13、P08-AC15～P08-AC19；CT-001 的欄位與狀態不變。
- W0060：正文不變，只記錄 W0058、W0059 的文件變更合併至 `main`。
- W0059：正文不變，只記錄 W0058 的文件變更提交與推送。
- W0058：正文不變，只補充 R09 評估操作清單的影片場景、解析度與分組檢查；需求、判定規則與驗收條件不變。
- W0057：正文不變，只記錄 P08 的補充比較合併至 `main`。
- W0056：正文不變，只重跑 P08 的完整品質關卡並記錄結果；程式與 W0055 相同。
- W0055：CR-006 審查後修正 R09 現況中「刪幀管線一律排除凍結邊界」的矛盾，限定為主結果；名詞表新增結果條件、補充結果與兩種條件；新增 P08-T10，P08-AC13、P08-AC14 補上門檻與時間戳誤差的情境；CR-005、CR-006 補記交付順序與成本。需求正文與產品判定不變。
- W0054：依 CR-006，R09 補上計畫書 §7.2 的未抑制凍結邊界刪幀結果與至少 0.5 秒凍結結果，解除對應的待決問題；新增 P08-T09、P08-AC13、P08-AC14；R03 的產品判定、網頁與 CT-001 不變。
- W0053：依程式審查修正 R07 的影格核對與播放位置、R09 的標註核對（改比影片內容），R08 的標註新增 `sha256`，N03 註明前端回應上限的位置，補上 R02、N06 的追溯；需求與判定規則不變，新增 P08-T08、P08-AC12。
- W0052：修訂 D17、D18：評估改用 Pexels 影片且不公開，雲端只放自錄影片的各版本；取代 W0051 的授權限制，需求、判定規則與驗收條件不變。
- W0051：記錄組長對評估與展示電腦、影片來源、實測平台及交付方式的決定（D16～D18），更新待決問題；需求、判定規則與驗收條件不變。
- W0050：依檢查報告非必要 2、3、6、10～15 修正：R03 證據多列有效接點數，R06 請求加上逾時且不誤報已取消，R07 不誤標影格相符，R09 核對標註幀數與門檻來源；需求與判定規則不變，新增 P08-T07、P08-AC09、P08-AC10、P08-AC11。
- W0049：依檢查報告必要 1～5、8 修正：R02 的 CPU 回退涵蓋模型載入與所有顯示卡執行錯誤，R09、N06 的報表補上實際分析解析度、顯示卡型號、依硬體分組的耗時與樣本不足標示；新增 P08-T06、P08-AC07、P08-AC08。需求正文不變；第 2 章現況、第 4 章現況欄與第 8 章 P01、P02 追溯列更新為實際狀態。評估將在 RTX 5060 Ti 16 GB 執行。CR-005 轉為待驗收。
- W0048：依 CR-005，R09 的比較清單增加凍結的影格差異與 SSIM 單特徵基準，依據為計畫書 §7.2 與研究問題二；新增 P08-T05、P08-AC06，R03 的產品判定、網頁與 CT-001 不變。
- W0047：CR-004 實作完成並待驗收；N08 需求正文不變，補上漏洞處理結論與授權清單的證據；P08-T04、P08-AC04、P08-AC05 完成；Flask 固定版本改為 3.1.3，API 與 CT-001 不變。
- W0046：依 CR-004，N08 的漏洞與授權處理由 P09-T03 提前至新增的 P08-T04、P08-AC04、P08-AC05，P09-T03 改為交付前複查；需求正文不變。
- W0045：需求正文、驗收條件與階段順序不變；為 R09 的 P08-AC03 補上組長操作清單 `tests/manual/evaluation_checklist.md`，並更正 W0044 的平行效益數字，不影響實作。
- W0044：R09、N06 需求正文與驗收條件不變；評估器原計分不符 R09 的單特徵比較與凍結 IoU ≥0.5，已重寫並更新目前實作、追溯證據與元件清單；W0041 選定的門檻撤回，P08-T02、P08-T03 重開，P08-AC03 仍待實際影片。
- W0043：P08 報表補齊刪幀 MAE、凍結起迄誤差與 IoU、證據不足區間數、正常影片誤報比例及按修改長度彙總；窄測試 10/10 通過。完整合成 5／5調參批次約 10 分鐘仍未產生報表並已停止，P08-AC03 與人工驗收仍未完成。
- W0042：P08 品質關卡全通過，修正 CT-001 消費端品質入口；377 pytest、199 Node、26 提供端契約、Ruff、格式與 Biome 均通過。完整合成 5／5調參批次於約 5 分鐘停止且未產生報表，P08-AC03 與人工驗收仍未完成。
- W0041：P08-T02／P08-T03 以迷你合成資料完成調參與固定測試；調參選定 main_a，門檻已固化於 config.py，兩次測試報表排除耗時後逐欄相同，P08-AC01／P08-AC02 通過；P08-AC03 完整約 5／5來源與人工檢視仍未完成。
- W0040：P08-T01 核心完成並通過窄測試與 Ruff；P08 因無資料集、缺 FFmpeg／ffprobe 及原始影片授權來源待決而已阻塞，調參、測試組實測與人工驗收未完成，需求與驗收條件不變。
- W0039：使用者明確授權開始 P08，P08 由待開始改為進行中；依既有 R09、N06 與 P08-T01～P08-T03、P08-AC01～P08-AC03 綢維持範圍，需求與驗收條件無變更，下一步先撰寫配對、指標與失敗清單的測試。
- W0038：使用者確認「已驗收」，P07-AC01～P07-AC08 全部通過，P07 由待驗收改為已完成；CR-002 的 P07 部分完成；需求正文不變，只更新 R01、R04、R05、R06、R07、N04 的驗收證據。
- W0037：R01（前端）、R04、R06、R07、N04 的前端完成並送驗，需求正文、驗收條件與 CT-001 V2 不變；CR-002 的 P07 部分已實作；更新上述需求的目前實作、第 4 章檔案清單、契約消費端說明與追溯證據。重播中暫停後續播的行為原文未寫明，記為仍停在原終點，依據為計畫書只列切換事件、跳轉與逐幀會取消停止條件。
- W0036：使用者授權 P07，P07 由待開始進入進行中；依既有 R01（前端）、R04、R06、R07、N04、CT-001 V2 與 P07-T01～P07-T05、P07-AC01～P07-AC08 實作，需求及驗收條件維持 V1，正文不變。
- W0035：使用者確認「驗收通過」，P06-AC01～P06-AC05 全部通過，P06 由待驗收改為已完成；CR-003 結案，CR-002 的 P06 部分完成；需求正文不變，只更新 R05、R06、N02、N03 的驗收證據；P07 仍未取得開工授權。
- W0034：使用者選擇 LOCAL-02 異動不掃描全案，只適用後續變更；N03 與其他需求正文不變，因本筆只記錄決定，沒有行為變更。
- W0033：P06 審查修正完成並重新送驗；依 CR-003 對齊 N03 斷線判定、第 5 章 `Host` 檢查與 CT-001 說明、第 4 章有界 Pipe，秒數、錯誤碼與必填欄位不變。R05、R06 需求正文不變，修正上傳停住時的取消、關閉時的清理、未知任務不讀取上傳與影片驗證期間的取消；N02 補充結構化日誌；第 4 章列入拆分後的後端模組。
- W0032：P06 依程式碼審查退回，R05、R06、N02、N03 的伺服器端證據因即將修改上傳、清理與日誌而失效，待修正後重驗；需求與驗收條件正文本筆不變，文字落差由後續 CR-003 處理。
- W0031：R05、R06、N02、N03 的伺服器端完成並送驗，需求正文、驗收條件與 CT-001 V2 不變；CR-002 的 P06 部分已實作。第 4 章訊息通道由 Queue 改記為 Pipe（子程序異常結束時父程序不會卡住，符合計畫書 §5.1 的有界訊息通道），並列入 `workspace.py`、`api_errors.py`、`static/js/api.js`；第 5 章補充 `Host` 檢查；更新追溯證據。
- W0030：使用者授權 P06，P06 由待開始進入進行中；依既有 R05、R06、N02、N03、CT-001 V2 與 P06-T01～P06-T04、P06-AC01～P06-AC05 實作，需求及驗收條件維持 V1，正文不變。
- W0029：使用者核准 CR-002，採用 ADR-003：API 回應以 HTTP 狀態碼表示成敗，全部錯誤使用單一錯誤物件 `{code, message}`，成功回應不加外層包裝。R04、R05、R06 失敗流程與第 4、5 章改依「API 回應通則」與錯誤碼表；CT-001 由 V1 改為 V2，新增 `limits`、`heartbeat`、`cleaning` 階段、24 個伺服器錯誤碼與 3 個前端自產代碼，案例由 8 個增為 25 個，既有欄位與代碼不改名；N05 與第 9 章改以錯誤碼表檢查。P06-T02、P06-T03、P06-AC02～P06-AC04、P07-T01、P07-T02、P07-AC05、P09-AC04 同步修訂。計畫書原檔不改，跨源 403、`/api/` 的 404／405／500 錯誤物件與 `202`／`204` 無本文為本規格補充；規則與規格版本不變。
- W0028：使用者確認「驗收通過」，P05-AC01～P05-AC07 全部通過，P05 由待驗收改為已完成；CR-001 結案；需求正文不變，只更新 R01～R04 的驗收證據；P06 仍未取得開工授權。
- W0027：P05 審查修正完成並重新送驗。R01 依 CR-001 拒絕極窄影片；R02 載明改用 CPU 時從第一組影格重算；R03 增加壓縮殘差併入規則，修正編碼影片的凍結終點提早與恢復點誤報；第 1 章名詞表增列四項並統一「無法判定區間」用語；CT-001 不變。
- W0026：P05 依程式碼審查退回修正；CR-001 核准，R01 增加「縮放後短邊 ≥ 7 像素」的驗證條件，取代計畫書 §4.2 的警告；R02、R03、R04 需求正文不變；CT-001 不變。
- W0025：R02、R03、R04 後端完成並送驗；需求正文與驗收條件不變。第 5 章依「允許新增欄位」補記 `undetermined_intervals`、`boundary_candidates`、`operator` 與 `stage` 值，CT-001 不變；RAFT 輸入由灰階改為 RGB，修正與計畫書 §4.3 的落差。
- W0024：使用者授權 P05，P05 由待開始進入進行中；依既有 R02、R03、R04 與 P05-T01～P05-T04、P05-AC01～P05-AC05 實作，需求及驗收條件維持 V1；片頭凍結案例依計畫書 §7.1 補測；`detectors/analyzer.py` 可用 `json.dumps` 輸出，仍不得讀檔或解析 JSON。
- W0023：使用者確認「驗收通過」，P04-AC01～P04-AC05 全部通過，P04 由待驗收改為已完成；需求正文不變，只更新 R01 追溯修正與 R08 的驗收證據；P05 仍未取得開工授權。
- W0022：R08 第二次審查修正完成並重新送驗；需求正文與驗收條件不變。選位先求看得出變化，再退而求其次；低可辨識度只指看不出變化；答案位置無法從畫面排除差一幀時明確標示，不視為驗證失敗；第 1 章名詞表增列五個答案檔與 manifest 名詞；答案檔版本清單鍵改為 `versions`；R01 只新增 `VideoInfo.nominal_rate`，行為不變。
- W0021：P04 依第二次程式碼審查退回修正；需求範圍與驗收條件不變。R08「低可辨識度」維持 W0017 的解讀，只指修改後看不出變化的版本；看得出變化但兩側活動不足者另記理由，不列低可辨識度。
- W0020：R01 審查修正完成；需求正文不變。時間戳全部落在毫秒格線時，容許值改為 1 毫秒加 1 個 time base 單位，其餘維持 1 個單位；影片是否完整改以可見影格是否涵蓋宣告長度判斷；分段式 MP4 缺少 `mfra` 結尾索引時拒絕；錯誤碼增列 `ROTATION_UNSUPPORTED`、`RESOLUTION_CHANGED`、`FRAGMENTS_INCOMPLETE`；磁碟與記憶體錯誤保留原例外。R08 的答案隔離檢查增列 `detectors/mp4.py` 讀影片標頭的例外。
- W0019：R01 後端實作經審查發現不符既有要求，於 P04 新增 P04-T05、P04-AC04、P04-AC05 追溯修正；R01 需求正文不變，「容許時間基準量化誤差」包含轉封裝前容器的毫秒取整。
- W0018：R08 審查修正完成並重新送驗；需求正文與驗收條件不變。內容驗證改為「輸出明顯更像另一個來源影格才判為不一致」；答案檔分組值依名詞表改為 `tune`，低可辨識度欄位改名 `is_low_discernibility`；R01、R02、R10 只有共用函式重構，行為不變。
- W0017：P04 依程式碼審查退回修正；需求範圍與驗收條件不變，R08「靜態修改版列低可辨識度」經使用者同意解讀為涵蓋來源中畫面停住、修改後看不出變化的片段。
- W0016：R08 完成並送驗；需求正文與驗收條件不變，只更新 R08 實作證據與追溯列。凍結區間經有損重新編碼後以「區間內無可見變化」驗證，不要求逐位元相同；驗證失敗的版本不寫入答案檔。
- W0015：使用者授權 P04，P04 由待開始進入進行中；依既有 R08 與 P04-T01～P04-T04、P04-AC01～P04-AC03 實作，需求及驗收條件維持 V1。
- W0014：使用者確認「P03 我已驗收」，P03-AC01～P03-AC03 全部通過，P03 由待驗收改為已完成；需求正文不變，只更新 R01 後端部分的驗收證據；P04 仍未取得開工授權。
- W0013：R01 後端部分完成並送驗；需求正文與驗收條件不變，只更新 R01 實作證據與追溯列。CFR 判定以全片 PTS 對等間隔格線的偏差不超過 1 個 time base 單位為準，每幀不足 4 個單位時不給容許值；錯誤碼增列 `TIMESTAMP_INVALID`，對應既有「時間戳無法對齊」拒絕條件。
- W0012：使用者授權 P03，P03 由待開始進入進行中；依既有 R01 後端部分與 P03-T01～P03-T03、P03-AC01～P03-AC03 實作，需求及驗收條件維持 V1。
- W0011：使用者確認「P02我已驗收」，P02-AC01～P02-AC04 全部通過，P02 由進行中改為已完成；P03 仍未取得開工授權。
- W0010：依 code review 修正 P02-T03 效能量測缺漏，benchmark 分別回傳 Farneback 與 RAFT 耗時；合併耗時等於兩者之和，回歸測試與品質關卡通過。
- W0008：使用者授權 P02，P02 由待開始進入進行中；依既有 R02、N01、N06 與 P02-T01～P02-T03、P02-AC01～P02-AC04 實作離線權重準備、雙光流與效能量測，需求及驗收條件維持 V1。
- W0009：P02 權重準備、Farneback／RAFT 雙光流、CUDA CPU 回退及 10 秒 CPU benchmark 已落實；合成位移 Farneback 及 RAFT 接近 3 像素，CPU 約 0.836 對／秒，NVIDIA 未實測；品質關卡五項通過，等待人工驗收。
- W0001：依「整合後 計畫書.md」v1.1 與 2026-12-21 訪談建立 V1 規格：R01～R10、N01～N08，決策 D01～D15，ADR-001、ADR-002、CT-001；範圍分必備與延伸兩層；無既有實作基線。
- W0002：P01 取得開工授權並進入實作；建立目錄骨架、固定依賴檔、環境檢查、Biome 設定、測試骨架、授權骨架及品質設定；需求與驗收條件維持原樣，尚未取得 P01 環境驗收證據。
- W0003：P01 品質關卡五項通過；固定主依賴仍受 Python 3.15／缺 FFmpeg／ffprobe 阻塞，未更新需求或驗收條件。
- W0004：P01 修復環境並完成自動驗收；Windows Python 3.11.9、FFmpeg 9.1、CPU PyTorch 2.7.1／TorchVision 0.22.1 實測；P01 轉待驗收，未人工簽收。
- W0005：P01 文件同步後重跑專案與文件關卡，五項專案檢查及文件一致性全通過，仍待人工驗收。
