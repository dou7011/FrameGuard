# FrameGuard｜監視器影片刪幀與凍結偵測系統

> 狀態：全部功能已完成並驗收（2026-12-28）。進度與紀錄見 [STATUS.md](docs/ai/STATUS.md)。

## 專案簡介

FrameGuard 是在本機執行的網頁工具，協助檢視者在固定鏡頭影片中找出**疑似影格刪除的接點**與**疑似畫面凍結的區間**，並提供影像、曲線、時間與判斷依據供回看。每次分析同時執行 Farneback 與 RAFT Small 兩種光流（各搭配 SSIM）並列比較；凍結以 SSIM 與影格差異共用判定。結果只描述觀測到的跡象，不判定人為意圖，也不輸出「造假機率」。電腦視覺期末專題。

## 技術與環境需求

- Python 3.11（其他版本未列入支援）
- FFmpeg 與 ffprobe，需在 PATH。環境檢查與自動測試會用到；分析影片使用 PyAV 內附的函式庫。
- 瀏覽器：桌面版 Chrome 或 Edge
- 只用 CPU 就能執行；有 NVIDIA 顯示卡並安裝 CUDA 版 PyTorch 時，RAFT 會自動使用顯示卡。Apple Silicon 使用 CPU。
- 開發另需 Node.js LTS（Biome 2.3.10 與契約測試），一般使用不需要

### 各平台實測狀態

| 環境 | 狀態 | 已確認的內容 |
| --- | --- | --- |
| Windows，CPU | 已實測（Windows 11） | Python 3.11 下依本文件全新安裝、自動測試，以及封鎖外部網路後在 Chrome 分析與取消 |
| Windows，NVIDIA CUDA | 已實測（RTX 5060 Ti 16 GB） | Python 3.11 下的自動測試與兩輪批次評估 |
| macOS，Apple Silicon，CPU | 已實測（M3 Pro、macOS 26） | Python 3.11 下依本文件全新安裝、自動測試，以及封鎖外部網路後在 Chrome 分析與取消 |
| Linux | 未實測 | 只確認固定版本的套件有提供 x86_64 安裝檔 |
| macOS，Intel | 不支援 | PyTorch 2.7.1 沒有提供 Intel Mac 的安裝檔 |

在全新環境安裝後斷網使用：Windows（CPU 版）與 macOS 已實測。兩者都以封鎖外部連線的方式測試，沒有關閉 Wi-Fi；CUDA 版沒有做這項測試。

### 硬體需求

- 記憶體：分析 720p 影片時，程式約使用 0.7 GB（M3 Pro，CPU）。
- 磁碟：CPU 版的虛擬環境在 macOS 約 1 GB、Windows 約 1.8 GB，RAFT 權重約 4 MB。CUDA 版需要更多空間，未量測。

分析時間大致與影格數成正比。分析前會把長邊縮到 320 像素，因此提高原始解析度的影響不大。

| 環境 | 影片 | 分析時間 |
| --- | --- | --- |
| Apple M3 Pro，CPU | 1280×720、30 FPS、10 秒 | 28 秒、42 秒（不同影片與日期，各測 1 次） |
| Apple M3 Pro，CPU | 1280×720、30 FPS、120 秒（長度上限） | 約 6 分鐘（實測 358 秒，測 1 次） |
| Windows，Ryzen 7 2700X，CPU | 640×360、30 FPS、10 秒 | 約 50 秒 |
| RTX 5060 Ti | 第二輪評估的 280 部影片 | 平均每秒 12 幀，300 幀約 25 秒 |

## 安裝與設定

安裝與準備權重需要網路，完成後可以斷網使用。以下指令都在專案根目錄執行。

1. 安裝 Python 3.11 與 FFmpeg。

   - Windows、macOS：Python 可用官方的 [3.11.9 安裝程式](https://www.python.org/downloads/release/python-3119/)。
   - FFmpeg：從[官方下載頁](https://ffmpeg.org/download.html)取得並把執行檔所在資料夾加入 PATH；Debian／Ubuntu 可用 `sudo apt install ffmpeg`。
   - Windows 另需 [Visual C++ 執行階段](https://aka.ms/vs/17/release/vc_redist.x64.exe)（x64），多數電腦已經有；缺少時 PyTorch 無法載入。
   - macOS 也可以用 Homebrew 一次裝好兩者：`brew update` 後執行 `brew install python@3.11 ffmpeg`。之後若顯示找不到 `python3.11` 或 `ffmpeg`，在 Apple Silicon 執行以下指令，再重新開啟終端機：

     ```sh
     echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >> ~/.zprofile
     ```

2. 取得程式：

   ```sh
   git clone https://github.com/dou7011/FrameGuard.git
   cd FrameGuard
   ```

3. 建立並啟用虛擬環境。

   Windows（PowerShell）：

   ```powershell
   py -3.11 -m venv .venv
   .venv\Scripts\activate
   ```

   macOS、Linux：

   ```sh
   python3.11 -m venv .venv
   source .venv/bin/activate
   ```

   PowerShell 不允許執行啟用腳本時，可以不啟用，把後面指令的 `python` 都換成 `.venv\Scripts\python`。

4. 安裝套件：

   ```sh
   python -m pip install -r requirements.txt
   ```

5. 安裝 PyTorch，兩種擇一。

   CPU 版（Windows、macOS、Linux）：

   ```sh
   python -m pip install torch==2.7.1 torchvision==0.22.1 --index-url https://download.pytorch.org/whl/cpu
   ```

   CUDA 版（NVIDIA 顯示卡，驅動程式須支援 CUDA 12.8）：

   ```sh
   python -m pip install torch==2.7.1+cu128 torchvision==0.22.1+cu128 --index-url https://download.pytorch.org/whl/cu128
   ```

6. 檢查環境。應看到 Python 3.11 以及 FFmpeg、ffprobe 的版本；安裝 CUDA 版時，「CUDA 可用」應為「是」：

   ```sh
   python -m scripts.check_env
   ```

7. 下載並核對 RAFT 權重，CPU 與 CUDA 版相同：

   ```sh
   python -m scripts.prepare_model
   ```

   檔案存於使用者目錄的 `.cache/torch/hub/checkpoints`。分析時不會自動下載；缺少權重時，網頁會顯示這個指令。

## 啟動方式

完成安裝後執行：

```sh
python app.py
```

啟動後於瀏覽器開啟 `http://127.0.0.1:8765`，按 Ctrl+C 停止。

1. 拖曳或選擇一部 MP4，可先預覽；超過上限或無法播放的檔案會立即提示，不會上傳。
2. 按「開始分析」，過程中可隨時「取消分析」。
3. 結果頁左側為影片與曲線，右側為事件與判斷依據，不需捲動頁面即可對照。點選事件會跳到該處；「並排對照」在影片旁顯示異常前的定格畫面，「重播前後 3 秒」播放所選事件的前後片段。兩種方法的耗時、裝置與影片資訊在右上角「方法與影片資訊」。
4. 播放器支援 0.25×、0.5×、1× 與逐幀；空白鍵播放／暫停，← → 上一幀／下一幀。影格編號從 0 起算。

- 只接受本機連線，一次只分析一部影片；連接埠固定為 8765（`config.py` 的 `SERVER_PORT`），已被使用時會顯示原因並結束。
- 上傳上限、取消與斷線的時限集中在 `config.py` 的 `JobConfig`。上傳超過 45 秒仍未完成時，頁面會停止並說明原因，時限為 `static/js/session.js` 的 `UPLOAD_LIMIT_S`。
- 執行紀錄以單行 JSON 輸出到標準錯誤，含請求或任務代碼、結果與耗時（秒），時刻為 UTC；不含檔名、路徑、分析結果與完整任務 ID。
- API 的路由、回應格式與錯誤碼見 [SPEC.md 第 5 章](docs/ai/SPEC.md)與 [CT-001](docs/ai/contracts/CT-001.json)。

### 自己製作測試影片

`generate_test` 可以把一部正常影片做成 7 個版本：正常、刪除 5／15／30 幀、凍結 15／30／60 幀，並記下修改的位置，方便試用時核對系統找得準不準。以下指令在專案根目錄、已啟用虛擬環境時執行。

1. 準備一部 10～20 秒的影片。鏡頭要固定，畫面中持續有人或物體移動。

2. 建立放影片的資料夾。

   Windows（PowerShell）：

   ```powershell
   mkdir datasets\my_source
   ```

   macOS、Linux：

   ```sh
   mkdir -p datasets/my_source
   ```

3. 轉成系統支援的格式，`影片.MOV` 換成自己的檔案路徑。手機影片常是 MOV、HEVC 或變動幀率，不能直接使用。`-t 20` 表示只取前 20 秒：

   ```sh
   ffmpeg -i "影片.MOV" -t 20 -an -vf "scale=-2:720,fps=30,format=yuv420p" -c:v libx264 -crf 18 datasets/my_source/sample.mp4
   ```

4. 產生 7 個版本：

   ```sh
   python -m experiments.generate_test --input datasets/my_source --output datasets/my_test
   ```

5. 執行 `python app.py`，把 `datasets/my_test/videos` 裡的影片拖進網頁分析。檔名結尾是修改內容，例如 `normal` 是正常版、`deletion_30` 是刪除 30 幀、`freeze_30` 是凍結 30 幀。

6. 開啟 `datasets/my_test/annotations.json`，找到同檔名的 `events`，和網頁結果比對。正常版沒有事件，所以是空的。

   | 類型 | 欄位 | 意義 |
   | --- | --- | --- |
   | 刪幀 | `frame` | 刪除後接上的第一個影格。`frame` 為 75 時，網頁會顯示「第 74、75 幀之間」 |
   | 凍結 | `start_frame` | 凍結的第一個影格 |
   | 凍結 | `end_frame_exclusive` | 恢復正常的第一個影格 |
   | 兩者 | `start_s`、`end_s` | 對應的秒數 |

- 正式評估的標準是：刪幀位置相差 3 幀以內、凍結區間的交集達聯集的一半以上，才算找到。
- 修改位置由程式挑選，每個版本只改一處。想換位置時，在第 4 步加上 `--seed 7` 之類的數字，並指定新的輸出資料夾。
- 系統不保證每次都能找到。刪除的影格少或畫面動作小時，刪幀較容易漏掉，實拍影片的成績見[測試結果](docs/evaluation-results.md)。
- `datasets` 資料夾不進版本控制，只有 `demo_showcase` 的展示手冊與空資料夾例外。其他選項與限制見[產生測試資料](#產生測試資料)。

## 產生測試資料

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

## 自行實作、修改與整合

「整合」與「本專題實作」的程式全部由 AI 工具依組員核准的規格撰寫，分工見[生成式 AI 使用說明](docs/ai-usage.md)。

| 類別 | 項目 | 說明 |
| --- | --- | --- |
| 直接使用 | RAFT Small 模型與權重 | 使用 TorchVision 提供的版本，沒有重新訓練或修改 |
| 直接使用 | Farneback 光流、SSIM | 使用 OpenCV 與 scikit-image 的函式 |
| 直接使用 | Flask、PyAV、NumPy、Chart.js | 分別用於網頁伺服器、影片解碼、數值計算與曲線圖，沒有修改 |
| 整合 | 兩種光流並列比較 | 讓 Farneback 與 RAFT Small 使用相同的影格、SSIM 與判定流程；RAFT 可離線執行，顯示卡失敗時改用 CPU（`detectors/flow.py`、`detectors/analyzer.py`） |
| 本專題實作 | 刪幀與凍結的判定規則 | 依影片本身的變化計算門檻、合併事件，並標示無法判定的區間（`detectors/events.py`） |
| 本專題實作 | 影片檢查與時間軸 | 檢查格式、固定幀率與檔案完整性（`detectors/video.py`、`detectors/mp4.py`） |
| 本專題實作 | 測試影片產生器 | 產生刪幀與凍結版本並記錄答案（`experiments/generate_test.py`） |
| 本專題實作 | 調參與評估 | 選門檻、計分並輸出比較報表（`experiments/evaluate.py`） |
| 本專題實作 | 本機 API | 上傳、進度、取消與暫存檔清理（`app.py`、`jobs.py`、`request_handler.py`） |
| 本專題實作 | 網頁介面 | 逐幀播放、事件定位、並排對照與曲線互動（`templates/`、`static/js/`） |

## 開源元件與模型來源

- 套件、模型權重與授權：[THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)
- RAFT、Farneback 與 SSIM 的論文：[THIRD_PARTY_NOTICES 的「演算法與論文」](THIRD_PARTY_NOTICES)
- 影片素材：[docs/video-sources.md](docs/video-sources.md)

## 生成式 AI 使用說明

本專題的程式碼、測試與文件全部由 Claude Code 與 GitHub Copilot 撰寫，開發流程使用組長自己製作的 skill [project-pilot-kit](https://github.com/dou7011/project-pilot-kit)，簡報以 OpenAI Codex 製作，再用 Claude Code 協助修改。project-pilot-kit 在開案時先逐題訪談，經組員確認後才建立規範、階段計畫與驗收條件。需求、取捨、計畫確認、影片準備與逐階段驗收由組員負責。FrameGuard 執行時不使用生成式 AI。

各階段的使用範圍、檢查方式與查證方法見 [docs/ai-usage.md](docs/ai-usage.md)。

## 已知限制

- 第一版只支援 MP4／H.264、固定幀率、長度 ≤ 120 秒、≤ 200 MiB；長邊縮到 320 像素後，短邊不足 7 像素的狹長影片會被拒絕。
- 部分高幀率影片（例如 240 FPS）的時間刻度較粗，即使是固定幀率也可能被當成變動幀率而拒絕；可先用 `ffmpeg -i 輸入.mp4 -r 30 輸出.mp4` 轉成 30 FPS。
- 凍結離影片開頭或結尾不到 15 幀時，附近的一般移動可能被多報為疑似刪幀。
- 影片壓縮可能讓凍結期間的某一幀略有變化，程式會把只隔 1 組影格的兩段合併；因此兩段很接近的靜止，若中間只有極小變化，也會列為同一次凍結。
- 分段式 MP4 若沒有結尾索引（`mfra`），無法確認是否完整，會被拒絕；確認檔案完整後可用 `ffmpeg -i 輸入.mp4 -c copy 輸出.mp4` 轉成一般 MP4。
- 掉幀、正常剪輯、光線改變、鏡頭晃動、自然靜止與重新壓縮都可能影響結果，事件須人工回看確認。
- 瀏覽器無法確認畫面就是指定影格時會明示，不會標成相符。起始時間不為零的影片，最後幾幀可能無法定位。
- 分析途中電腦進入睡眠會被當成斷線，該次分析會中止並清除暫存影片。分析長影片前請先關閉自動睡眠。
- 分析中重新整理頁面後，伺服器需要短暫時間清理，立刻再分析可能顯示忙碌。
- 偵測結果會有誤報與漏判。以 40 部公開影片人工刪幀、凍結後的第二輪測試，刪幀的 F1 為 RAFT Small＋SSIM 0.466、Farneback＋SSIM 0.205，凍結為 1.000；刪除的影格越少越難找到，燈光突然變化容易誤報。這些影片不能代表實際監視器的故障，引用前請先看[測試結果與限制](docs/evaluation-results.md)。
- 只用 CPU 時分析較久，見[硬體需求](#硬體需求)。
- 在 Windows 分析途中按 Ctrl+C，視窗可能多出一段 `forrtl: error (200)` 開頭的英文訊息。這是 PyTorch 使用的程式庫印出的中止通知，程式仍會正常結束並清除暫存影片。

## 相關文件

- 開發與測試（命令列分析、自動測試、批次評估）：[docs/development.md](docs/development.md)
- 測試結果與限制：[docs/evaluation-results.md](docs/evaluation-results.md)
- 展示手冊：[datasets/demo_showcase/README.md](datasets/demo_showcase/README.md)（只供簡報與上台展示，執行程式不需要）
- CPU 與 CUDA 的速度比較：[docs/speed-comparison.md](docs/speed-comparison.md)
- 規劃與進度：[docs/ai/STATUS.md](docs/ai/STATUS.md)、[docs/ai/SPEC.md](docs/ai/SPEC.md)
- AI 工作約定：[AGENTS.md](AGENTS.md)
- 原始計畫書：[整合後 計畫書.md](<整合後 計畫書.md>)
- 簡報資料（給組員與 AI 製作簡報使用）：[docs/presentation-brief.md](docs/presentation-brief.md)
- 開發流程使用的 skill（組長自己製作）：[project-pilot-kit](https://github.com/dou7011/project-pilot-kit)
