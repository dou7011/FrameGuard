# P08 實測與驗收清單（組長操作）

第 1～6 節是第一輪，對應 P08-T02、P08-T03、P08-AC03；第二輪見第 6 節末的說明，對應 P08-T16、P08-AC22、P08-AC24。目的是用實際影片選出偵測門檻，再產生比較報表。照順序做，做完一項勾一項。

全程使用同一台 Windows 電腦（預定為 RTX 5060 Ti 16 GB）。MacBook 只能用 CPU 跑，會慢很多。中途換電腦時，套件版本不同會全部重算；版本相同則沿用特徵，但報表會把兩台的耗時分開統計。

## 1. 先決定三件事

| 項目 | 期限 | 你的決定 |
| --- | --- | --- |
| 評估影片從哪裡來（自己拍或已授權） | 12/26 | 12/23～12/24 從 Pexels、Pixabay、Coverr、Mixkit 手動下載，不公開 |
| 展示當天用哪台電腦（CPU、有無 NVIDIA） | 12/23 | MacBook Pro M3 Pro，沒有 NVIDIA，只用 CPU |
| 組員名單與分工（影響 LICENSE 著作權人與簡報） | 12/22，已過期 | 名單已定；分工內容待填，姓名與學號只寫在簡報 |

## 2. 準備影片

- [ ] 準備約 30 部不同的影片，每部 15～30 秒，超過的先剪短。第 4 節的指令會分成 10 部選門檻、其餘測試；不足 20 部時，選門檻的部數自動降為一半。
- [ ] 鏡頭固定，內容盡量分散：行人、車輛、物品移動、幾乎靜止、燈光明暗切換、輕微晃動、快速移動。
- [ ] 下面兩種場景各準備 6 部，用來回答凍結誤報的研究問題：
  - 自然靜止：走動 → 停住幾秒 → 再走動。整段靜止的影片不算，會被列為無法判定。
  - 緩慢移動：前後有明顯活動，中間緩慢移動。
- [ ] 選 1080p，不要選 4K。分析時都會縮到長邊 320 像素，4K 只會讓產生資料集變慢。
- [ ] 從 Pexels、Pixabay、Coverr、Mixkit 手動下載，不用程式批次抓。Mixkit 只選標示 Free License 的影片。
- [ ] 原檔與產生的刪幀、凍結版本都只留在本機，不放上 GitHub 或雲端；條款禁止單獨散布影片。速度比較影片是例外，見 `docs/speed-comparison.md`（W0110）。
- [ ] 每部的網站、作者與網址記在 `docs/video-sources.md`，簡報列出來源。
- [ ] 自錄的展示影片不要放進來，見第 8 節。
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

- [ ] 確認版本正確，下面的指令應顯示 `True`；顯示 `False` 代表是舊版，先執行 `git pull`：

```powershell
Test-Path experiments\tuning.py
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
.venv\Scripts\python -m experiments.generate_test --input datasets\original --output datasets\generated --seed 42 --tune-sources 10
```

- [ ] 最後的摘要應為調參組 10 個來源、測試組約 20 個來源，且「驗證失敗 0 部」。顯示調參組 5 個來源，代表漏了 `--tune-sources 10`；刪掉 `datasets\generated` 後重跑。
- [ ] 有「未採用來源」時，依顯示的原因換片或轉檔，刪掉 `datasets\generated` 後重跑。
- [ ] 有「請人工確認」的版本時，記下檔名，交給 AI 一起檢查。
- [ ] 打開 `datasets\generated\manifest.json`，依 `sources` 裡的 `file_name` 與 `split`（`tune` 是調參組，`test` 是測試組），確認兩組都有自然靜止與緩慢移動。分組不看影片內容，同類影片可能全部落在同一組。缺少時先補片，刪掉 `datasets\generated` 後重新產生，並記下原因；開始調參後就不能再換分組。
- [ ] 產生後不要改名、互換或重新轉檔；內容與答案不符的影片會列為失敗，要重新產生資料集。

## 5. 選門檻

- [ ] 執行調參組：

```powershell
.venv\Scripts\python -m experiments.evaluate --dataset datasets\generated --split tune --output experiments\output\tune
```

- [ ] 前幾部跑完後，用「累計秒數 ÷ 已完成部數 × 總部數」推算總時間。中斷後重跑時，已完成的影片幾乎不花時間，要改用這次新分析的部數計算。
- [ ] 出現「顯示卡失敗，已改用 CPU」時，先關閉其他使用顯示卡的程式，再用同一條指令重跑；只有那些影片會重新量測。
- [ ] 可以中斷；用同一條指令重跑會接續，不會從頭開始。
- [ ] 影片都分析完後會顯示「開始調參」與進度，通常幾秒到幾分鐘，不要關閉。
- [ ] 出現「注意：」開頭的訊息時，把內容一起告訴 AI，先不要跑測試組。
- [ ] 訊息提到「搜尋範圍邊緣」時，代表更好的門檻可能在範圍外；由 AI 擴大範圍後，用同一條指令重跑，影片不必重新分析。
- [ ] 跑完後告訴 AI「調參跑完了」，由 AI 依 `experiments\output\tune\tuning.json` 把門檻寫入 `config.py` 並記錄理由。AI 不在這台電腦時，把 `tuning.json` 傳給 AI；門檻提交後，在這台電腦執行 `git pull`。
- [ ] 門檻寫入後可以重跑調參確認，選出的門檻應該相同。

**門檻寫入設定前，不要跑測試組，也不要依測試結果回頭改門檻**，否則測試結果就不客觀。

## 6. 跑測試組

- [ ] AI 確認門檻已寫入後，執行：

```powershell
.venv\Scripts\python -m experiments.evaluate --dataset datasets\generated --split test --output experiments\output\test --tuning experiments\output\tune\tuning.json
```

- [ ] 顯示「目前的門檻與調參結果不一致」、「不同的資料集」或「判定規則或計分程式已變更」時先停下，把訊息告訴 AI；程式會在分析影片前就停止，不會浪費時間。
- [ ] 告訴 AI「測試組跑完了」，由 AI 整理比較表、檢查失敗清單，並重跑完整品質關卡。

跑的時候不要同時執行其他吃效能的程式，耗時數據才準。

### 第二輪調參與測試（CR-009）

分組工具已改好（P08-T15）。資料集由 AI 以下列指令產生，存在 `datasets\generated_round2`，不覆寫第一輪：

```powershell
.venv\Scripts\python -m experiments.generate_test --tune-input datasets\original --test-input datasets\original_test_ready --output datasets\generated_round2 --seed 42 --workers 6
```

第二輪調參以下列指令完成，門檻已寫入設定（W0089）：

```powershell
.venv\Scripts\python -m experiments.evaluate --dataset datasets\generated_round2 --split tune --output experiments\output\tune-round2
```

第二輪測試以下列指令完成，280 個版本沒有失敗（W0090）：

```powershell
.venv\Scripts\python -m experiments.evaluate --dataset datasets\generated_round2 --split test --output experiments\output\test-round2 --tuning experiments\output\tune-round2\tuning.json
```

**看過測試結果後，不得回頭改門檻。**

| 用途 | 影片 | 資料夾 |
| --- | --- | --- |
| 第二輪調參 | 現有 43 部 | `datasets\original` |
| 第二輪測試集 | 新的 40 部，8 類各 5 部 | `datasets\original_test_ready` |

- [x] 第二輪測試集已下載、剪輯並核對，來源記在 `docs/video-sources.md`。
- [x] 第一輪完成後，確認開始修改工具並產生資料集。
- [x] 第二輪資料集已產生並核對：調參 301 個、測試 280 個版本，沒有失敗（W0088）。
- [x] 第二輪門檻寫入設定前，不要用這 40 部影片跑偵測，也不要放進網頁分析看結果。
- [x] 第二輪測試已完成，成績與第一輪並列在 `docs/evaluation-results.md`（W0090）。
- [x] 用第二輪測試的同一份特徵分別套用新舊凍結規則，把成績、切斷次數與錯誤合併次數填入 `docs/evaluation-results.md`，並寫明是否改善（CR-010、P08-AC24）；變差也照實記錄。結果為有改善（W0091）。
- [ ] 不要把這 40 部放進 `datasets\original`，也不要改名、重新轉檔或依成績換片。
- [ ] 第一輪的資料集與報表不要刪除，兩輪結果都要保留。

## 7. 你要驗收的內容

兩輪的比較表、案例與限制已整理在 `docs/evaluation-results.md`，可先看這份，再抽查下列原始報表。第一輪在 `experiments\output\test`，第二輪在 `experiments\output\test-round2`：

| 檔案 | 看什麼 | 結果 |
| --- | --- | --- |
| `metrics.csv` | `condition` 為 `main` 的列是主結果：四個刪幀單特徵基準（`diff`、`ssim`、`farneback`、`raft_small`）、兩組主規則（`farneback_ssim`、`raft_small_ssim`，就是網頁顯示的兩種方法），以及凍結的三組（`freeze_diff`、`freeze_ssim`、`freeze`）都有各自的 TP、FP、FN、Precision、Recall、F1 | |
| `metrics.csv` 的補充結果 | `unsuppressed_boundaries` 是刪幀六組未排除凍結邊界的結果，誤報通常較多；`min_half_second` 是凍結三組只計至少 0.5 秒的結果。兩者用來對照，不取代主結果。60 FPS 影片的 15 幀凍結只有 0.25 秒，在 `min_half_second` 一定算漏判，Recall 會因此偏低，不代表偵測變差 | |
| `cases.csv` | 先篩選 `condition` 為 `main`，挑幾筆誤報與漏判，打開影片對照影格，確認紀錄屬實 | |
| `timing.json` | `groups` 只有一組，`gpu` 是你的顯示卡型號，`device` 為 `cuda`，`is_cpu_fallback` 為 `false`；有兩種光流的耗時與處理 FPS；`analysis_size` 是實際分析的小尺寸 | |
| `metrics.json` | `failures` 是空的，或每一筆都有合理原因；`is_tuning_verified` 為 `true`，表示門檻與調參結果一致 | |

### 建議抽查的案例

執行 `python app.py` 後，把下列影片放進網頁分析，用跳轉和上一幀、下一幀查看。影片在 `datasets\generated_round2\videos`，網頁使用的門檻與第二輪測試相同。

| 檔案 | 位置 | 應該看到 | 結果 |
| --- | --- | --- | --- |
| `f2859e616050_normal.mp4`（舞台鼓手） | 第 8 幀，0.27 秒 | Farneback 誤報刪幀；實際是舞台燈突然變暗 | |
| `b93fa6100bd2_normal.mp4`（機場航廈） | 第 71 幀，2.84 秒 | Farneback 誤報刪幀；行人的位置跳了一下 | |
| `505ff881eabd_normal.mp4`（按下掃地機按鈕） | 第 89 幀，3.71 秒 | 兩種方法都誤報刪幀；實際是靜止的腳突然移動 | |
| `034787e1c3de_deletion_30.mp4`（沙灘幽靈蟹） | 第 101 幀，2.02 秒 | 這裡刪了 30 幀，但兩種方法都沒有列出 | |

準確率不高不等於不通過。驗收的是報表完整、數字可信、門檻只來自調參組。

- [ ] 沒問題就回覆「P08 驗收通過」；有問題就說是哪一項。

## 8. P09 可以先準備的東西

P09 要等 P08 驗收通過、再由你授權才能開工。以下只是備料，不影響順序：

- [ ] 留一台沒裝過本專案的 Windows 電腦，或可用的乾淨環境，供安裝實測。
- [ ] 在 MacBook Pro M3 Pro（展示機，只用 CPU）先確認能安裝 Python 3.11 與 FFmpeg，並用一部短片量出分析要等多久。
- [x] Linux 不實測，README 會標示「未實測」。
- [ ] 自己錄 2 部展示影片，每部 15～30 秒、固定鏡頭、H.264、MP4、固定 30 FPS：一部有人或物品移動，一部是空景或燈光變化。影片會公開，避免拍到路人的臉或車牌。
- [ ] 放進 `datasets\demo_original`，不要和評估影片混在一起，再產生各版本：

```powershell
.venv\Scripts\python -m experiments.generate_test --input datasets\demo_original --output datasets\demo --seed 42
```

- [ ] 公開的 Google 雲端資料夾放 `datasets\demo\videos` 裡的正常、刪幀、凍結版本，以及 `annotations.json`（答案）。正常版用產生的檔案，不用手機原檔，各版本的編碼才一致。
