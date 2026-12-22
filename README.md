# FrameGuard｜監視器影片刪幀與凍結偵測系統

> 狀態：規劃完成，尚未實作。下列指令與功能標示「待確認」者在對應階段完成前不可使用。

## 專案簡介

FrameGuard 是在本機執行的網頁工具，協助檢視者在固定鏡頭影片中找出**疑似影格刪除的接點**與**疑似畫面凍結的區間**，並提供影像、曲線、時間與判斷依據供回看。每次分析同時執行 Farneback 與 RAFT Small 兩種光流（各搭配 SSIM）並列比較；凍結以 SSIM 與影格差異共用判定。結果只描述觀測到的跡象，不判定人為意圖，也不輸出「造假機率」。電腦視覺期末專題。

## 技術與環境需求

- 作業系統：Windows、macOS、Linux（各平台實測狀態：待確認，P09 記錄）
- Python 3.11、FFmpeg 與 ffprobe（需在 PATH）
- 最低以 CPU 執行；有 NVIDIA CUDA 時 RAFT 自動使用 GPU。Apple Silicon 第一版使用 CPU。
- 瀏覽器：桌面版 Chrome、Edge（驗收對象）
- 開發另需 Node.js LTS（Biome 與契約測試），使用者執行不需要
- 硬體需求：待確認（P02 實測後填入）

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

待確認（P06 完成後可用）：

```sh
python app.py
```

啟動後於瀏覽器開啟 `http://127.0.0.1:<埠號>`（埠號待確認）。

## 測試方式

待確認（P01 起逐步可用）：

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
ruff check .
ruff format --check .
node --test tests/js/
python3 docs/ai/quality.py
python -m experiments.generate_test --input datasets/original --output datasets/generated --seed 42
python -m experiments.evaluate --dataset datasets/generated --split test --output experiments/output
```

## 資料生命週期

不保存影片與分析結果。上傳的影片只暫存在作業系統暫存區中本程式專屬的任務目錄，分析完成、取消、失敗或斷線即刪除；結果只存在目前網頁，重新整理後無法復原。不使用資料庫或瀏覽器持久儲存。實驗資料只存在操作者指定的資料夾，且不進版本控制。

## 模型來源與授權

RAFT Small 使用 TorchVision 官方 `Raft_Small_Weights.DEFAULT`，安裝階段由 `scripts/prepare_model.py` 準備，執行時不連網。本專案採 MIT 授權（`LICENSE`，待建立）；第三方元件與權重授權列於 `THIRD_PARTY_NOTICES`（待建立）。

## 已知限制

- 第一版只支援 MP4／H.264、固定幀率、長度 ≤ 120 秒、≤ 200 MiB。
- 分段式 MP4 若沒有結尾索引（`mfra`），無法確認是否完整，會被拒絕；確認檔案完整後可用 `ffmpeg -i 輸入.mp4 -c copy 輸出.mp4` 轉成一般 MP4。
- 掉幀、正常剪輯、光線改變、鏡頭晃動、自然靜止與重新壓縮都可能影響結果，事件須人工回看確認。
- 瀏覽器無法精確逐幀定位時會明示限制。
- 所有參數待驗證，沒有實測前不提供準確率或處理時間。

## 相關文件

- 規劃與進度：[docs/ai/STATUS.md](docs/ai/STATUS.md)、[docs/ai/SPEC.md](docs/ai/SPEC.md)
- AI 工作約定：[AGENTS.md](AGENTS.md)
- 原始計畫書：`整合後 計畫書.md`
