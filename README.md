# FrameGuard｜監視器影片刪幀與凍結偵測系統

> 狀態：開發中。環境檢查、光流比較、影片讀取、測試資料產生器與單片分析已可由命令列使用；網頁可選檔、分析、取消與回看結果；批次評估可執行，尚未以實際影片驗收；標示「待確認」者在對應階段完成前不可使用。最新進度見 [STATUS.md](docs/ai/STATUS.md)。

## 專案簡介

FrameGuard 是在本機執行的網頁工具，協助檢視者在固定鏡頭影片中找出**疑似影格刪除的接點**與**疑似畫面凍結的區間**，並提供影像、曲線、時間與判斷依據供回看。每次分析同時執行 Farneback 與 RAFT Small 兩種光流（各搭配 SSIM）並列比較；凍結以 SSIM 與影格差異共用判定。結果只描述觀測到的跡象，不判定人為意圖，也不輸出「造假機率」。電腦視覺期末專題。

## 技術與環境需求

- 作業系統：Windows、macOS、Linux（各平台實測狀態：待確認，P09 記錄）
- Python 3.11、FFmpeg 與 ffprobe（需在 PATH）
- 最低以 CPU 執行；有 NVIDIA CUDA 時 RAFT 自動使用 GPU。Apple Silicon 第一版使用 CPU。
- 瀏覽器：桌面版 Chrome、Edge（驗收對象）
- 開發另需 Node.js LTS（Biome 2.3.10 與契約測試），使用者執行不需要
- 硬體需求：待確認（P09 依實測數據填入）

## 安裝與設定

P01 建立的基礎流程如下：

```sh
python -m venv .venv
# Windows：
.venv\Scripts\activate
# macOS／Linux：
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install -r requirements-dev.txt
```

CPU 版固定版本（Windows、macOS、Linux）：

```sh
python -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cpu
```

NVIDIA CUDA 版固定版本（CUDA 12.8，僅在 NVIDIA 顯示卡環境使用）：

```sh
python -m pip install torch==2.7.1+cu128 torchvision==0.22.1+cu128 --index-url https://download.pytorch.org/whl/cu128
```

環境檢查：

```sh
python -m scripts.check_env
```

## 啟動方式

先執行一次 `python -m scripts.prepare_model` 準備 RAFT 權重，再執行：

```sh
python app.py
```

啟動後於瀏覽器開啟 `http://127.0.0.1:8765`，按 Ctrl+C 停止。

1. 拖曳或選擇一部 MP4，可先預覽；超過上限或無法播放的檔案會立即提示，不會上傳。
2. 按「開始分析」，過程中可隨時「取消分析」。
3. 結果頁左側為影片與曲線，右側為事件與判斷依據，不需捲動頁面即可對照。點選事件會跳到該處；「並排對照」在影片旁顯示異常前的定格畫面，「重播前後 3 秒」播放所選事件的前後片段。兩種方法的耗時、裝置與影片資訊在右上角「方法與影片資訊」。
4. 播放器支援 0.25×、0.5×、1× 與逐幀；空白鍵播放／暫停，← → 上一幀／下一幀。影格編號從 0 起算。

- 只接受本機連線，一次只分析一部影片；連接埠固定為 8765（`config.py` 的 `SERVER_PORT`），已被使用時會顯示原因並結束。
- 上傳上限、取消與斷線的時限集中在 `config.py` 的 `JobConfig`。
- 執行紀錄以單行 JSON 輸出到標準錯誤，含請求或任務代碼、結果與耗時（秒），時刻為 UTC；不含檔名、路徑、分析結果與完整任務 ID。
- API 的路由、回應格式與錯誤碼見 [SPEC.md 第 5 章](docs/ai/SPEC.md)與 [CT-001](docs/ai/contracts/CT-001.json)。

### 以命令列分析一部影片

先執行一次 `python -m scripts.prepare_model` 準備 RAFT 權重，再執行：

```sh
python -m detectors.analyzer 影片.mp4
```

- 結果以 JSON 輸出到標準輸出，進度與錯誤輸出到標準錯誤；失敗時結束碼為 1，且不輸出結果。
- `methods` 分別列出兩種光流的疑似刪幀，`shared.freeze_events` 是共用的疑似凍結，`shared.undetermined_intervals` 是無法判定區間（前後活動不足，分不出自然靜止與凍結）。
- `boundary_candidates` 是落在凍結起點到恢復點之間的刪幀候選，只供參考，不算刪幀。
- 判定參數集中在 `config.py`，刪幀與凍結門檻由第二輪的 43 部實拍影片選出，數值見[參數表](docs/tuning-parameters.md)。兩輪的正式成績與限制見[測試結果](docs/evaluation-results.md)。

## 測試方式

需先準備 RAFT 權重；完整測試在開發機約需數分鐘。

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
python -m pytest tests/api tests/contracts
ruff check .
ruff format --check .
npx --yes @biomejs/biome@2.3.10 check static/js tests/js
node --test tests/js/
python3 docs/ai/quality.py
```

2026-12-24 以前在 Windows 取得的專案，更新後若 Biome 回報格式錯誤，是前端檔案還保留 CRLF 換行。重新 `git clone` 到另一個資料夾即可，舊資料夾的影片與未提交的變更不會受影響。

檢查依賴的已知漏洞（需連網；PyTorch 不在 `requirements.txt`，要另外檢查）：

```sh
pip-audit -r requirements.txt
pip-audit -r requirements-torch.txt
pip-audit -r requirements-dev.txt
```

`requirements-torch.txt` 只供檢查，安裝 PyTorch 請用前面的指令。已知且不影響本專案的項目見 [SPEC.md 的 N08](docs/ai/SPEC.md)。

網頁操作依[前端人工驗收清單](tests/manual/frontend_checklist.md)在桌面版 Chrome 與 Edge 驗收。

批次評估先跑調參組選門檻，確定寫入設定後才跑測試組（第一輪已完成，P08 尚未人工驗收）：

```sh
python -m experiments.evaluate --dataset datasets/generated --split tune --output experiments/output/tune
python -m experiments.evaluate --dataset datasets/generated --split test --output experiments/output/test --tuning experiments/output/tune/tuning.json
```

CPU 上每部影片可能需要數分鐘，畫面會顯示進度；中斷後用同一個輸出資料夾重跑，會從未完成的影片接續。

實際影片的完整操作步驟見 [P08 實測與驗收清單](tests/manual/evaluation_checklist.md)。

### 產生測試資料

把自有或已授權的 MP4 放進 `datasets/original`（不進版本控制），同一段原始影片只放一個檔案，再執行：

```sh
python -m experiments.generate_test --input datasets/original --output datasets/generated --seed 42
python -m experiments.frame_clips --output datasets/frame_clips
```

- 每個來源產生正常、刪 5／15／30 幀、凍結 15／30／60 幀共 7 版，統一移除音訊並以相同參數重新編碼。
- `annotations.json` 是答案，只供評估使用，並記錄每部影片的 SHA-256；評估前內容不符的影片會列為失敗，不計分；`manifest.json` 記錄種子、來源、分組、影格數，以及未產生或驗證失敗的原因。
- 輸出資料夾必須是新的或空的。`--tune-sources` 指定調參組來源數，預設 5，最多為可用來源的一半；實際數量記在 `manifest.json` 的 `splits`。
- 要自行決定分組時，以 `--tune-input` 與 `--test-input` 取代 `--input`，分別指定調參與測試的來源資料夾；同一個檔案同時出現在兩組會停止並列出檔名。
- `--workers` 指定同時處理的來源數，預設 1；數量不影響產生的內容，只影響時間、處理器與記憶體用量。
- 來源至少要有「修改長度＋32」幀才能產生該版本，例如凍結 60 幀需要 92 幀。
- 選位優先採用前後都有活動且看得出變化的位置，其次是看得出變化的位置；所有位置都看不出變化時才標 `is_low_discernibility`，例如全靜止的影片。未採用最佳位置的原因記在 `manifest.json` 的 `placement_issue`。
- `manifest.json` 的 `is_position_confirmed` 為 `false` 時，表示畫面變化太小，無法從畫面核對答案是否差一幀，請人工確認。
- 磁碟空間不足等讀寫錯誤會中止執行並移除未完成的輸出，排除原因後可用相同指令重跑。
- 非 MP4 或無法使用的檔案不會中斷執行，會列在 `manifest.json` 並顯示原因。
- `frame_clips` 產生帶可見幀號（從 0 起）的 25、30、29.97 FPS 影片，只供播放器驗收。

## 資料生命週期

不保存影片與分析結果。上傳的影片只暫存在作業系統暫存區中本程式專屬的任務目錄，分析完成、取消、失敗或斷線即刪除；程式被強制關閉時，殘留的檔案會在下次啟動時清除，且只清除本程式留下的目錄；結果只存在目前網頁，重新整理後無法復原。不使用資料庫或瀏覽器持久儲存。實驗資料只存在操作者指定的資料夾，且不進版本控制。

## 模型來源與授權

RAFT Small 使用 TorchVision 官方 `Raft_Small_Weights.DEFAULT`，安裝階段由 `scripts/prepare_model.py` 準備，執行時不連網。權重的訓練資料集僅供研究並禁止商業用途，因此本專案只用於課程研究與展示。本專案程式碼採 MIT 授權（`LICENSE`）；第三方元件與權重授權列於 `THIRD_PARTY_NOTICES`。

## 評估影片來源

評估影片取自 [Pexels](https://www.pexels.com/)、[Pixabay](https://pixabay.com/)、[Coverr](https://coverr.co/) 與 [Mixkit](https://mixkit.co/)，只在本機使用，不隨專案提供。每部影片的作者與網址見 [docs/video-sources.md](docs/video-sources.md)。

## 已知限制

- 第一版只支援 MP4／H.264、固定幀率、長度 ≤ 120 秒、≤ 200 MiB；長邊縮到 320 像素後，短邊不足 7 像素的狹長影片會被拒絕。
- 凍結離影片開頭或結尾不到 15 幀時，附近的一般移動可能被多報為疑似刪幀。
- 影片壓縮可能讓凍結期間的某一幀略有變化，程式會把只隔 1 組影格的兩段合併；因此兩段很接近的靜止，若中間只有極小變化，也會列為同一次凍結。
- 分段式 MP4 若沒有結尾索引（`mfra`），無法確認是否完整，會被拒絕；確認檔案完整後可用 `ffmpeg -i 輸入.mp4 -c copy 輸出.mp4` 轉成一般 MP4。
- 掉幀、正常剪輯、光線改變、鏡頭晃動、自然靜止與重新壓縮都可能影響結果，事件須人工回看確認。
- 瀏覽器無法確認畫面就是指定影格時會明示，不會標成相符。起始時間不為零的影片，最後幾幀可能無法定位。
- 分析中重新整理頁面後，伺服器需要短暫時間清理，立刻再分析可能顯示忙碌。
- 所有參數待驗證，沒有實測前不提供準確率或處理時間。

## 相關文件

- 規劃與進度：[docs/ai/STATUS.md](docs/ai/STATUS.md)、[docs/ai/SPEC.md](docs/ai/SPEC.md)
- AI 工作約定：[AGENTS.md](AGENTS.md)
- 原始計畫書：`整合後 計畫書.md`
