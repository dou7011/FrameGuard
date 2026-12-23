# P08 實測與驗收清單（組長操作）

對應 P08-T02、P08-T03、P08-AC03。目的是用實際影片選出偵測門檻，再產生比較報表。照順序做，做完一項勾一項。

全程使用同一台 Windows 電腦（預定為 RTX 5060 Ti 16 GB）。MacBook 只能用 CPU 跑，會慢很多。中途換電腦時，套件版本不同會全部重算；版本相同則沿用特徵，但報表會把兩台的耗時分開統計。

## 1. 先決定三件事

| 項目 | 期限 | 你的決定 |
| --- | --- | --- |
| 評估影片從哪裡來（自己拍或已授權） | 12/26 | |
| 展示當天用哪台電腦（CPU、有無 NVIDIA） | 12/23 | |
| 組員名單與分工（影響 LICENSE 著作權人與簡報） | 12/22，已過期 | |

## 2. 準備影片

- [ ] 準備 10～15 部不同的影片，每部 15～30 秒。會自動分成 5 部選門檻、其餘測試。
- [ ] 鏡頭固定，內容盡量分散：行人、車輛、物品移動、幾乎靜止、燈光明暗切換、輕微晃動、快速移動。
- [ ] 每部都是自己拍的，或有授權可用；記下來源，簡報與交付文件會用到。
- [ ] 格式為 H.264、MP4、固定幀率，寬高都是偶數。

同一段影片只放一個檔案，也不要把同一段剪成兩部，否則選門檻與測試會用到相同畫面。

手機影片常是可變幀率或 HEVC，會被拒絕。可以用下面的指令轉檔，但轉檔可能補幀或丟幀，讓正常影片看起來像有凍結或刪幀，所以能直接錄固定幀率 H.264 最好：

```powershell
ffmpeg -i 原始檔.mov -an -vf "fps=30,scale=1280:-2" -c:v libx264 -crf 18 -pix_fmt yuv420p 輸出檔.mp4
```

## 3. 在 PC 上安裝

需要 Git、Python 3.11、FFmpeg。已有舊的專案資料夾時，先切到 `main` 並更新，否則可能是計分錯誤的舊版。

- [ ] 取得程式：

```powershell
git clone https://github.com/dou7011/FrameGuard.git
cd FrameGuard
```

- [ ] 確認版本正確，下面的指令應顯示 `True`：

```powershell
Test-Path experiments\environment.py
```

- [ ] 安裝套件、CUDA 版 PyTorch 與 RAFT 權重：

```powershell
py -3.11 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt -r requirements-dev.txt
.venv\Scripts\python -m pip install torch==2.7.1+cu128 torchvision==0.22.1+cu128 --index-url https://download.pytorch.org/whl/cu128
.venv\Scripts\python -m scripts.prepare_model
```

- [ ] 檢查環境，必須看到 `CUDA 可用: 是`，且 FFmpeg、ffprobe 都有版本：

```powershell
.venv\Scripts\python -m scripts.check_env
```

顯示「否」時先停下，不要直接開始跑，否則會改用 CPU。

RTX 50 系列必須使用上面的 `cu128` 版，較舊的 CUDA 版不支援。

- [ ] 先用一部 10 秒左右的短片試跑：

```powershell
.venv\Scripts\python -m detectors.analyzer 短片.mp4 | Select-String '"device": "cuda"' -Quiet
```

- [ ] 最後顯示 `True`，而且畫面沒有出現「已改用 CPU」。
- [ ] 執行一次真實模型測試，應顯示 `1 passed`：

```powershell
.venv\Scripts\python -m pytest tests/experiments/test_evaluate.py -k real_analysis
```

## 4. 產生資料集

- [ ] 把影片放進 `datasets\original`，執行：

```powershell
.venv\Scripts\python -m experiments.generate_test --input datasets\original --output datasets\generated --seed 42
```

- [ ] 最後的摘要應為調參組 5 個來源、測試組 5～10 個來源，且「驗證失敗 0 部」。
- [ ] 有「未採用來源」時，依顯示的原因換片或轉檔，刪掉 `datasets\generated` 後重跑。
- [ ] 有「請人工確認」的版本時，記下檔名，交給 AI 一起檢查。

## 5. 選門檻

- [ ] 執行調參組：

```powershell
.venv\Scripts\python -m experiments.evaluate --dataset datasets\generated --split tune --output experiments\output\tune
```

- [ ] 前幾部跑完後，用「累計秒數 ÷ 已完成部數 × 總部數」推算總時間。
- [ ] 可以中斷；用同一條指令重跑會接續，不會從頭開始。
- [ ] 影片都分析完後會顯示「開始調參」與進度，影片多時需要幾分鐘，不要關閉。
- [ ] 出現「注意：」開頭的訊息時，把內容一起告訴 AI，先不要跑測試組。
- [ ] 跑完後告訴 AI「調參跑完了」，由 AI 依 `experiments\output\tune\tuning.json` 把門檻寫入設定並記錄理由。

**門檻寫入設定前，不要跑測試組，也不要依測試結果回頭改門檻**，否則測試結果就不客觀。

## 6. 跑測試組

- [ ] AI 確認門檻已寫入後，執行：

```powershell
.venv\Scripts\python -m experiments.evaluate --dataset datasets\generated --split test --output experiments\output\test
```

- [ ] 告訴 AI「測試組跑完了」，由 AI 整理比較表、檢查失敗清單，並重跑完整品質關卡。

跑的時候不要同時執行其他吃效能的程式，耗時數據才準。

## 7. 你要驗收的內容

報表都在 `experiments\output\test`：

| 檔案 | 看什麼 | 結果 |
| --- | --- | --- |
| `metrics.csv` | 四個刪幀單特徵基準、兩組主規則，以及凍結的三組（`freeze_diff`、`freeze_ssim`、`freeze`）都有各自的 TP、FP、FN、Precision、Recall、F1 | |
| `cases.csv` | 挑幾筆誤報與漏判，打開影片對照影格，確認紀錄屬實 | |
| `timing.json` | `groups` 只有一組，`gpu` 是你的顯示卡型號，`device` 為 `cuda`，`is_cpu_fallback` 為 `false`；有兩種光流的耗時與處理 FPS；`analysis_size` 是實際分析的小尺寸 | |
| `metrics.json` | `failures` 是空的，或每一筆都有合理原因；`settings` 與調參選定的門檻一致 | |

準確率不高不等於不通過。驗收的是報表完整、數字可信、門檻只來自調參組。

- [ ] 沒問題就回覆「P08 驗收通過」；有問題就說是哪一項。

## 8. P09 可以先準備的東西

P09 要等 P08 驗收通過、再由你授權才能開工。以下只是備料，不影響順序：

- [ ] 留一台沒裝過本專案的 Windows 電腦，或可用的乾淨環境，供安裝實測。
- [ ] MacBook Pro 可用來實測 macOS（CPU），先確認能安裝 Python 3.11 與 FFmpeg。
- [ ] 確認有沒有 Linux 環境；沒有也可以，README 會標示「未實測」。
- [ ] 想好展示要用的四類影片：正常、刪幀、凍結、空景或燈光變化。
