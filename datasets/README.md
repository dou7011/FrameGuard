# 用測試影片試試看

這裡教你做出「已知答案」的影片，用來確認 FrameGuard 找得準不準。只有 3 個步驟：下載影片、執行一行指令、比對答案。

開始前，請先照[專案 README](../README.md#安裝與設定) 裝好 FrameGuard。

## 步驟 1：下載影片

下載這 3 部影片（有尺寸可選時選 1920×1080），放進 `datasets/cases/download` 資料夾。不用改檔名。

| 影片 | 下載網址 |
| --- | --- |
| 水岸步道的行人 | https://pixabay.com/videos/promenade-pedestrian-crowd-62217/ |
| 吊橋上的行人 | https://pixabay.com/videos/pedestrian-bridge-bridge-pedestrian-84974/ |
| 觸控夜燈 | https://coverr.co/videos/touch-lamp-tlxcxdbmcx |

## 步驟 2：執行程式

在專案根目錄開啟終端機，先啟用虛擬環境（Windows：`.venv\Scripts\activate`；macOS：`source .venv/bin/activate`），再執行：

```sh
python -m experiments.prepare_cases
```

Windows 不允許執行啟用指令時，可以不啟用，把這頁指令的 `python` 都換成 `.venv\Scripts\python`。

程式會先從每部影片取 10 秒（第 2～12 秒）、縮成 720p，再各做出 7 個版本。答案的秒數是從測試影片開頭算起，不是原始影片的時間。

約 1～2 分鐘後，`datasets/cases/output` 會出現：

- `videos` 資料夾：21 部測試影片。
- `answers.csv`：**答案**，用 Excel 開啟，寫明每部影片改了什麼、改在哪裡。

另外兩個 `.json` 檔是程式自己用的，不用打開。

## 步驟 3：分析並比對答案

1. 執行 `python app.py`，用瀏覽器開啟 `http://127.0.0.1:8765`。
2. 從 `videos` 資料夾選一部影片拖進網頁，按「開始分析」。只用 CPU 約等 30～50 秒。
3. 在 `answers.csv` 找到同檔名的那一列，和網頁顯示的位置比對。

檔名例如 `54df9ca82a1c_deletion_30.mp4`：

- 前半是影片代碼。想知道是哪部影片，看 `answers.csv` 的「原始影片」欄，裡面是你下載的檔名。
- 後半是改了什麼。建議先試粗體的 3 種：

| 檔名結尾 | 改了什麼 | 網頁應該找到 |
| --- | --- | --- |
| **`normal`** | 沒有修改 | 未發現明顯異常 |
| `deletion_5`、`deletion_15`、**`deletion_30`** | 刪掉 5、15、30 幀 | 疑似刪幀 |
| `freeze_15`、**`freeze_30`**、`freeze_60` | 畫面停住 15、30、60 幀 | 疑似凍結 |

位置差幾幀沒關係：刪幀相差 3 幀以內，或凍結區間「重疊的部分」至少是「兩段合起來」的一半，就算找到。

## 常見問題

**有些影片沒找到，是程式壞了嗎？**
不一定。刪掉的幀數越少越難找，系統本來就會漏掉一些。我們用先前轉檔過的同一批影片，在有 NVIDIA 顯示卡的電腦試了 9 部，8 部正確，吊橋的 `deletion_30` 沒找到。你的電腦結果可能不同，正式成績見[測試結果](../docs/evaluation-results.md)。

**想重做一次？**
先清空 `datasets/cases/output` 裡的檔案，再執行步驟 2。

**想用自己的影片？**
一樣放進 `datasets/cases/download`。影片要在 120 秒以內、鏡頭固定、一直有東西在動；程式只會用其中 10 秒。手機影片通常要先轉檔，把 `影片.MOV` 換成自己的檔案：

```sh
ffmpeg -i "影片.MOV" -t 20 -an -vf "fps=30,format=yuv420p" -c:v libx264 -crf 18 datasets/cases/download/my_video.mp4
```

**其他資料夾為什麼是空的？**
`cpu_vs_cuda` 和 `recordings` 是我們上台報告與製作簡報使用，所以不提供影片。

**為什麼不直接附上影片？**
影片來自免費素材網站，授權條款不允許我們直接提供。作者與來源見[影片來源](../docs/video-sources.md)。
