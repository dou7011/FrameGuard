# 開發與測試

供開發、除錯與重跑評估使用，一般操作只需要看 [README](../README.md)。以下指令都在專案根目錄、已啟用虛擬環境時執行。

## 以命令列分析一部影片

```sh
python -m detectors.analyzer 影片.mp4
```

- 結果以 JSON 輸出到標準輸出，進度與錯誤輸出到標準錯誤；失敗時結束碼為 1，且不輸出結果。
- `methods` 分別列出兩種光流的疑似刪幀，`shared.freeze_events` 是共用的疑似凍結，`shared.undetermined_intervals` 是無法判定區間（前後活動不足，分不出自然靜止與凍結）。
- `boundary_candidates` 是落在凍結起點到恢復點之間的刪幀候選，只供參考，不算刪幀。
- 判定參數集中在 `config.py`，刪幀與凍結門檻由第二輪的 43 部實拍影片選出，數值見[參數表](tuning-parameters.md)。兩輪的正式成績與限制見[測試結果](evaluation-results.md)。

## 測試方式

需先準備 RAFT 權重；完整測試在開發機約需數分鐘。

```sh
python -m pip install -r requirements-dev.txt
python -m pytest
python -m pytest tests/api tests/contracts
ruff check .
ruff format --check .
npx --yes @biomejs/biome@2.3.10 check static/js tests/js
node --test "tests/js/*.test.js"
python docs/ai/quality.py
```

最後一行是品質關卡，會依序執行上面的檢查與文件核對。

RAFT 權重的雜湊只在執行 `python -m scripts.prepare_model` 時核對，分析時不重複核對。懷疑權重檔損壞時，重新執行這個指令。

2026-12-24 以前在 Windows 取得的專案，更新後若 Biome 回報格式錯誤，是前端檔案還保留 CRLF 換行。重新 `git clone` 到另一個資料夾即可，舊資料夾的影片與未提交的變更不會受影響。

檢查依賴的已知漏洞（需連網；PyTorch 不在 `requirements.txt`，要另外檢查）：

```sh
pip-audit -r requirements.txt
pip-audit -r requirements-torch.txt
pip-audit -r requirements-dev.txt
```

`requirements-torch.txt` 只供檢查，安裝 PyTorch 請用前面的指令。已知且不影響本專案的項目見 [SPEC.md 的 N08](ai/SPEC.md)。

網頁操作依[前端人工驗收清單](../tests/manual/frontend_checklist.md)在桌面版 Chrome 與 Edge 驗收。

## 產生評估用的測試資料

只想試用時，請看[測試影片說明](../datasets/README.md)。這裡是正式評估使用的指令，可以控制分組與種子。

把自有或已授權的 MP4 放進 `datasets/original`（不進版本控制），同一段原始影片只放一個檔案，再執行：

```sh
python -m experiments.generate_test --input datasets/original --output datasets/generated --seed 42
python -m experiments.frame_clips --output datasets/frame_clips
```

- 每個來源產生正常、刪 5／15／30 幀、凍結 15／30／60 幀共 7 版，統一移除音訊並以相同參數重新編碼。
- `annotations.json` 是答案，只供評估使用，並記錄每部影片的 SHA-256；評估前內容不符的影片會列為失敗，不計分；`manifest.json` 記錄種子、來源、分組、影格數，以及未產生或驗證失敗的原因。
- 輸出資料夾必須是新的或空的；`.gitkeep` 這類 `.` 開頭的檔案不算內容。`--tune-sources` 指定調參組來源數，預設 5，最多為可用來源的一半；實際數量記在 `manifest.json` 的 `splits`。
- 要自行決定分組時，以 `--tune-input` 與 `--test-input` 取代 `--input`，分別指定調參與測試的來源資料夾；同一個檔案同時出現在兩組會停止並列出檔名。
- `--workers` 指定同時處理的來源數，預設 1；數量不影響產生的內容，只影響時間、處理器與記憶體用量。
- 來源至少要有「修改長度＋32」幀才能產生該版本，例如凍結 60 幀需要 92 幀。
- 選位優先採用前後都有活動且看得出變化的位置，其次是看得出變化的位置；所有位置都看不出變化時才標 `is_low_discernibility`，例如全靜止的影片。未採用最佳位置的原因記在 `manifest.json` 的 `placement_issue`。
- `manifest.json` 的 `is_position_confirmed` 為 `false` 時，表示畫面變化太小，無法從畫面核對答案是否差一幀，請人工確認。
- 磁碟空間不足等讀寫錯誤會中止執行並移除未完成的輸出，排除原因後可用相同指令重跑。
- 非 MP4 或無法使用的檔案不會中斷執行，會列在 `manifest.json` 並顯示原因。
- `frame_clips` 產生帶可見幀號（從 0 起）的 25、30、29.97 FPS 影片，只供播放器驗收。
- 每個版本只改一處，位置由程式挑選；加上 `--seed 7` 之類的數字可以換位置。

`annotations.json` 的 `events` 欄位（沒有修改的影片是空的）：

| 類型 | 欄位 | 意義 |
| --- | --- | --- |
| 刪幀 | `frame` | 刪除後接上的第一個影格。`frame` 為 75 時，網頁會顯示「第 74、75 幀之間」 |
| 凍結 | `start_frame` | 凍結的第一個影格 |
| 凍結 | `end_frame_exclusive` | 恢復正常的第一個影格 |
| 兩者 | `start_s`、`end_s` | 對應的秒數 |

## 批次評估

批次評估先跑調參組選門檻，確定寫入設定後才跑測試組（兩輪都已完成，P08 已驗收）：

```sh
python -m experiments.evaluate --dataset datasets/generated --split tune --output experiments/output/tune
python -m experiments.evaluate --dataset datasets/generated --split test --output experiments/output/test --tuning experiments/output/tune/tuning.json
```

CPU 上每部影片可能需要數分鐘，畫面會顯示進度；中斷後用同一個輸出資料夾重跑，會從未完成的影片接續。

實際影片的完整操作步驟見 [P08 實測與驗收清單](../tests/manual/evaluation_checklist.md)。
