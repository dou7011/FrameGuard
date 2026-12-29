# 生成式 AI 使用說明

本文說明 FrameGuard 開發時怎麼使用生成式 AI、用在哪裡，以及如何檢查 AI 的產出。

- **開發**：程式碼、測試與文件全部由 AI 工具撰寫，依據是組員核准的規格。組員負責決定需求、核准開工、準備影片與驗收。
- **執行**：FrameGuard 執行時不使用生成式 AI，也不會把影片傳到外部服務。偵測使用光流、SSIM 與自訂的判定規則；其中 RAFT Small 是預訓練的光流模型，不是生成式 AI。

## 使用的工具

| 工具 | 用途 |
| --- | --- |
| [Claude Code](https://claude.com/claude-code) | 主要的開發工具：程式、測試、審查、修正、執行評估與撰寫文件，並協助檢查與修改簡報。提交紀錄標示的模型為 Claude Opus 5.6 |
| [GitHub Copilot](https://github.com/features/copilot) | 專案規劃、P01 與 P02 的實作、API 回應格式的規劃，以及 P08 評估器的初版 |
| [project-pilot-kit](https://github.com/dou7011/project-pilot-kit) | 安裝在上述 AI 工具裡的開發流程技能，規定 AI 怎麼規劃、記錄與送驗 |
| OpenAI Codex | 製作簡報；簡報檔不在本專案內 |

計畫書的規格審查與方案整理，以及 [2026-12-23 的專案檢查報告](project-review-2026-12-23.md)使用 Claude 協助。

## project-pilot-kit 的用途

project-pilot-kit 是組長自己製作的 skill，也就是給 AI 工具使用的一套指示。它提供 AI 要遵守的流程、規則與文件範本，本身不是 AI 模型。FrameGuard 在 2026-12-21 採用 V1，之後以專案內的副本為準。

開新專案時，它依下列順序進行，這個過程不寫程式：

1. 讀取計畫書，逐題詢問組員目標、流程、範圍與限制。
2. 列出適合的開發規則與例外，由組員選擇。
3. 整理成確認摘要，包含範圍、規則、階段與將建立的檔案，由組員核准。
4. 核准後建立整套文件：規格、開發規範、9 個階段的計畫與任務、每個階段的驗收條件，以及進度與工作紀錄。全案健檢後另外增加 P10，總共 10 個階段。
5. 組員另外核准後，才從第一階段開始寫程式。

各時機的用途與留下的檔案如下：

| 時機 | 怎麼使用 | 留下的檔案 |
| --- | --- | --- |
| 規劃 | 逐題訪談並經組員確認後，建立規格、9 個階段的計畫與驗收條件 | [SPEC.md](ai/SPEC.md)、[phases](ai/phases)、[decisions](ai/decisions) |
| 訂規則 | 從規則庫挑選適合本專案的規則，再加上專案自己的規則，由組員確認 | [RULES.md](ai/RULES.md)、[AGENTS.md](../AGENTS.md) |
| 開發 | 開工前取得核准，每次改動後記錄做了什麼、怎麼驗證 | [WORKLOG.md](ai/WORKLOG.md) |
| 需求變更 | 先列出影響與替代方案，組員同意後才修改 | [changes](ai/changes) |
| 檢查 | 核對文件是否一致，並一次執行全部必要檢查 | [sync.py](ai/sync.py)、[quality.py](ai/quality.py) |
| 驗收與結案 | 逐條列出證據，由組員決定通過或退回 | [STATUS.md](ai/STATUS.md)、[HEALTH.md](ai/HEALTH.md) |

`sync.py` 與 `quality.py` 由 project-pilot-kit 複製而來，P08 期間曾在本專案內修改。執行 FrameGuard 不需要 project-pilot-kit。

## 各階段的使用範圍

| 階段 | 內容 | 使用的 AI 工具 |
| --- | --- | --- |
| 規劃 | 規格、階段與規則 | Copilot |
| P01 | 開發環境與專案骨架 | Copilot |
| P02 | Farneback 與 RAFT Small 光流 | Copilot |
| P03 | 影片讀取與時間軸 | Claude Code |
| P04 | 刪幀與凍結測試影片產生器 | Claude Code |
| P05 | 特徵、刪幀與凍結的判定規則 | Claude Code |
| P06 | 本機 API、取消與清理 | Copilot 規劃回應格式，Claude Code 實作 |
| P07 | 網頁、曲線與播放器 | Claude Code |
| P08 | 評估、調參與比較報表 | Copilot 寫初版，Claude Code 完成評估器與兩輪評估 |
| P09 | 跨平台實測、文件與展示素材 | Claude Code |
| P10 | 全專案健檢後的修正與重新測試 | Claude Code |

## 組員負責的部分

- 提出題目與計畫書，決定需求、範圍與取捨，例如評估規模、結果頁的排法與展示案例。
- 回答訪談問題，確認規格、階段計畫與驗收條件。
- 核准每個階段開工，並決定是否採用 AI 提出的變更與修正。
- 尋找、下載評估影片，決定保留哪些影片。
- 逐階段驗收，決定通過或退回，並在展示用的 Mac 上試跑。
- 決定何時提交、推送與合併程式。

## 如何檢查 AI 的產出

- **自動測試**：Python 562 項、JavaScript 283 項，另有格式檢查與前後端契約測試。合併到 `main` 前必須全部通過。
- **程式審查**：P03～P08 都另外做過 AI 程式審查，組員看過報告後決定修正範圍。
- **獨立測試影片**：門檻只用調參影片選出，再用沒有參與調參的影片測試，結果與限制見[測試結果](evaluation-results.md)。
- **人工驗收**：每個階段都由組員確認後才算完成。

正式版 Chrome 與 Edge 的操作檢查由 AI 以程式執行，不是人工逐步操作，組員看過結果後同意採用（W0106、W0107）。

## 如何查證

- [WORKLOG.md](ai/WORKLOG.md) 每筆紀錄的「時間與工作者」寫明使用的 AI 工具，「人工決定」寫明組員的決定。
- Git 提交紀錄多數以 `Co-Authored-By` 標示協助的 AI；少數早期提交沒有標示，以工作紀錄為準。

自行實作、修改與整合的部分見 [README](../README.md#自行實作修改與整合)，第三方元件與論文見 [THIRD_PARTY_NOTICES](../THIRD_PARTY_NOTICES)。
