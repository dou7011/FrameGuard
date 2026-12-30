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

安裝完成後可以斷網使用，Windows（CPU 版）與 macOS 已實測。

### 硬體需求

- 記憶體：分析 720p 影片約使用 0.7 GB。
- 磁碟：CPU 版約需 1～2 GB，CUDA 版需要更多。
- 時間：只用 CPU 時，10 秒影片約 30～50 秒；120 秒影片在 M3 Pro 約 6 分鐘，較慢的電腦會更久。各電腦的實測數字見[使用細節](docs/usage-notes.md#分析時間)。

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

一次只能分析一部影片。執行設定、紀錄與連接埠見[使用細節](docs/usage-notes.md)。

## 用測試影片試試看

想確認系統找得準不準，可以用我們選好的影片：

1. 下載 3 部影片，放進 `datasets/cases/download`。
2. 執行 `python -m experiments.prepare_cases`，產生測試影片和答案。
3. 把測試影片拖進網頁分析，和答案比對。

影片網址與詳細步驟見 **[測試影片說明](datasets/README.md)**，也可以用自己的影片。

## 資料生命週期

不保存影片與分析結果。上傳的影片只在分析時暫存，分析完成、取消或中斷後就刪除；結果只存在目前的網頁，重新整理後就會消失。不使用資料庫。

## 模型來源與授權

- 本專案程式碼採 MIT 授權（[LICENSE](LICENSE)）。
- RAFT Small 使用 TorchVision 官方權重。權重的訓練資料僅供研究、禁止商業用途，因此本專案只用於課程研究與展示。
- 套件、權重授權與 RAFT、Farneback、SSIM 的論文：[THIRD_PARTY_NOTICES](THIRD_PARTY_NOTICES)。
- 評估影片取自 Pexels、Pixabay、Coverr 與 Mixkit，不隨專案提供。作者與網址見 [docs/video-sources.md](docs/video-sources.md)。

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

## 生成式 AI 使用說明

本專題的程式碼、測試與文件全部由 Claude Code 與 GitHub Copilot 撰寫，開發流程使用組長自己製作的 skill [project-pilot-kit](https://github.com/dou7011/project-pilot-kit)，簡報以 OpenAI Codex 製作，再用 Claude Code 協助修改。project-pilot-kit 在開案時先逐題訪談，經組員確認後才建立規範、階段計畫與驗收條件。需求、取捨、計畫確認、影片準備與逐階段驗收由組員負責。FrameGuard 執行時不使用生成式 AI。

各階段的使用範圍、檢查方式與查證方法見 [docs/ai-usage.md](docs/ai-usage.md)。

## 已知限制

- 只支援 H.264 編碼、固定幀率的 MP4，長度 120 秒以內、檔案 200 MiB 以內。
- 會有誤報與漏判，刪除的影格越少越難找到。以 40 部公開影片人工修改後測試，刪幀的 F1 為 RAFT Small＋SSIM 0.466、Farneback＋SSIM 0.205，凍結為 1.000；這些影片不能代表實際監視器的故障，見[測試結果與限制](docs/evaluation-results.md)。
- 正常剪輯、光線改變、鏡頭晃動、自然靜止與重新壓縮都可能影響結果，事件須人工回看確認。
- 分析長影片前請關閉自動睡眠，電腦睡眠會中止分析。

其他較少遇到的情況與處理方式見[使用細節](docs/usage-notes.md#較少遇到的限制)。

## 相關文件

- 開發與測試（命令列分析、自動測試、批次評估）：[docs/development.md](docs/development.md)
- 測試結果與限制：[docs/evaluation-results.md](docs/evaluation-results.md)
- 測試影片與答案：[datasets/README.md](datasets/README.md)
- 使用細節（執行設定、分析時間、較少遇到的限制）：[docs/usage-notes.md](docs/usage-notes.md)
- 展示手冊：[docs/demo-guide.md](docs/demo-guide.md)（只供簡報與上台展示，執行程式不需要）
- CPU 與 CUDA 的速度比較：[docs/speed-comparison.md](docs/speed-comparison.md)
- 規劃與進度：[docs/ai/STATUS.md](docs/ai/STATUS.md)、[docs/ai/SPEC.md](docs/ai/SPEC.md)
- AI 工作約定：[AGENTS.md](AGENTS.md)
- 原始計畫書：[整合後 計畫書.md](<整合後 計畫書.md>)
- 簡報資料（給組員與 AI 製作簡報使用）：[docs/presentation-brief.md](docs/presentation-brief.md)
- 開發流程使用的 skill（組長自己製作）：[project-pilot-kit](https://github.com/dou7011/project-pilot-kit)
