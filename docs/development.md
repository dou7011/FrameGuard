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

## 批次評估

批次評估先跑調參組選門檻，確定寫入設定後才跑測試組（兩輪都已完成，P08 已驗收）：

```sh
python -m experiments.evaluate --dataset datasets/generated --split tune --output experiments/output/tune
python -m experiments.evaluate --dataset datasets/generated --split test --output experiments/output/test --tuning experiments/output/tune/tuning.json
```

CPU 上每部影片可能需要數分鐘，畫面會顯示進度；中斷後用同一個輸出資料夾重跑，會從未完成的影片接續。

實際影片的完整操作步驟見 [P08 實測與驗收清單](../tests/manual/evaluation_checklist.md)。
