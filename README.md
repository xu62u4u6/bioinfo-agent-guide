# 生醫資訊研究人員的 AI Agent 進階工作流指南

> **適用對象**：已經會用 Claude Code / Codex 寫程式與除錯，想從「單線對話寫碼」升級為「低回滾、防科學錯、可並行交付」的生醫資訊研究人員。

---

<a id="pain-matrix"></a>
## 你現在卡在哪？（1 頁痛點速查表）

| 你現在遇到的狀況 | 立刻採取的解法 | 深入章節 |
|---|---|---|
| 腦袋跑太快、指令太短，AI 常猜錯環境（Windows vs WSL）或改錯檔案 | 碎片想法照常丟，尾端加 **Restate 複述門檻**；跑偏立刻中斷糾偏 | [Playbook 1](playbooks.md#playbook-1) / [案例 4](case-studies-and-qa.md#case-4) |
| CI 全綠、圖也畫得出來，卻擔心統計校正或欄位語意暗中算錯 | 另開乾淨視窗派**唯讀對抗式審稿員**＋跑 **6 個幾 KB 合成陷阱** | [Playbook 2](playbooks.md#playbook-2) / [Playbook 3](playbooks.md#playbook-3) / [案例 1](case-studies-and-qa.md#case-1) |
| 對話太長 AI 開始失憶、切語言，或做到一半撞到額度限制 | 停下手邊修改，依模板輸出 `HANDOFF.md` 後 `/clear` 開新對話接力 | [Playbook 4](playbooks.md#playbook-4) / [交接模板](templates/HANDOFF.md) / [Q4](case-studies-and-qa.md#qa-4) |
| 多開終端機改到同一份檔案撞車，或目錄長滿廢棄 worktree | 核心耦合檔鎖單線；獨立任務進 `.worktrees/`，PR 合併立刻移除 | [Playbook 5](playbooks.md#playbook-5) / [案例 3](case-studies-and-qa.md#case-3) / [Q3](case-studies-and-qa.md#qa-3) |
| 叫 AI 檢查幾 GB 的 VCF／大表格／大量 log 導致 Token 爆炸又很慢 | 先 `head -n 20` 看表頭，改寫 Python/Bash 腳本掃全檔只回傳摘要 | [Playbook 6](playbooks.md#playbook-6) / [Q6](case-studies-and-qa.md#qa-6) |
| `AGENTS.md` / `CLAUDE.md` 越寫越長，AI 反而常漏看關鍵規定 | 刪掉 AI 讀 code 就知道的廢話壓進 200 行內，硬紅線改交給 hook / CI | [規則模板](templates/AGENTS.bioinfo.md) / [Q7](case-studies-and-qa.md#qa-7) |
| 模型只敢做保守微調，不敢把效能或維護複雜度推進一個量級 | 下高野心「妄想式提示詞」並綁定**不可破壞的數值不變量**與基準測試 | [Playbook 7](playbooks.md#playbook-7) |

---

<a id="mindset"></a>
## 三個觀念升級：從「寫好 Prompt」到「設計確定性環境」

1. **造「確定性花園」，別只靠文字祈禱（Trust Pyramid）**：AI 寫出劣質程式碼往往是因為缺乏硬護欄。防錯優先順序永遠是：**資料結構與型別防呆 > Lint / CI / pytest 自動攔截 > 合成資料實跑驗證 > `AGENTS.md` 文字規則**。
2. **「能執行、會過測試」不等於「科學上正確」**：生醫分析最大的風險是靜默錯（`AD` 筆誤成 `DP`、FDR 校正分母改變、跨樣本假合併）。程式跑得過、圖畫得出來，不代表科學推論正確。
3. **你是 Tech Lead，不是打字員**：把時間花在開工前對齊邊界、拆成窄 PR、設計惡毒的驗收陷阱、跨模型查核與把踩坑沉澱成團隊腳本資產。

---

<a id="roadmap"></a>
## 分級升級路線圖

### Tier 1：明天零成本必改
- **開工前加 Restate Gate**：簡短下完需求後要求 AI 先用 5 行內複述目標、預計動用的環境與檔案、未確認假設，確認後再動手（[Playbook 1](playbooks.md#playbook-1)）。
- **發現跑偏立刻中斷**：看到讀錯環境或路徑當場按 `Escape` / `Ctrl+C`，單句糾偏，不等它跑完數分鐘才重來（[Q1](case-studies-and-qa.md#qa-1)）。
- **大檔一律腳本化**：禁止讓 AI 全文讀取大表格或大批 log，先看表頭再寫腳本輸出統計摘要（[Playbook 6](playbooks.md#playbook-6)）。
- **瘦身專案規則檔**：將 `AGENTS.md` / `CLAUDE.md` 壓進 200 行內，只留工具抓不到、讀 code 也猜不到的邊界（[模板](templates/AGENTS.bioinfo.md)）。

### Tier 2：發 PR 與正式分析前必做
- **跑 6 大微型合成陷阱測試**：用幾 KB 專門打穿邊界的假資料實跑生資腳本，取代肉眼 review（[Playbook 3](playbooks.md#playbook-3) / [案例 2](case-studies-and-qa.md#case-2)）。
- **派「唯讀對抗式審稿員」**：重要分析或 PR 合併前，另開乾淨 session（或換另一家模型）專抓 CI 全綠背後的統計與語意錯（[Playbook 2](playbooks.md#playbook-2) / [案例 1](case-studies-and-qa.md#case-1)）。
- **嚴守「1 目標 = 1 窄 PR」**：避免在同一個分支順手重構無關模組（[Q5](case-studies-and-qa.md#qa-5)）。
- **跨模型事實查核**：拿 A 產出的稽核或診斷報告，請 B 逐條對照程式行號與實測查真假（[Playbook 5](playbooks.md#playbook-5)）。

### Tier 3：高產並行與團隊複利
- **隔離並行與合併即清**：高耦合核心檔鎖單線；獨立任務一律建在 `.worktrees/`，PR 合併立刻 `git worktree remove`（[Playbook 5](playbooks.md#playbook-5) / [案例 3](case-studies-and-qa.md#case-3)）。
- **Spec 檔與 `HANDOFF.md` 接力**：多階段長任務拆進 `PLAN.md`，出現 Context Rot 或額度將盡時立刻產出 `HANDOFF.md` 並 `/clear` 接手（[Playbook 4](playbooks.md#playbook-4)）。
- **高野心重構＋不變量護欄**：在有完整基準資料與逐欄數值比對測試的前提下，驅動 10x 效能重構或削減冗餘（[Playbook 7](playbooks.md#playbook-7)）。
- **踩坑沉澱成資產**：解完耗時超過 30 分鐘的生資／環境坑，收尾花 1 分鐘濃縮 5 行 `Common Pitfalls` 寫回 `SKILL.md` 或 `README.md`（[Playbook 6](playbooks.md#playbook-6)）。

---

<a id="quickstart"></a>
## 30 秒套用步驟

1. **複製專案規則模板**：將 [`templates/AGENTS.bioinfo.md`](templates/AGENTS.bioinfo.md) 複製到你的生資專案根目錄並命名為 `AGENTS.md`（若使用 Claude Code，可在 `CLAUDE.md` 直接引入該檔）。
2. **補上 3 個專案事實**：填入你的執行環境（如 WSL / conda / Docker）、最小驗證指令（如 `pytest`）、以及不可觸碰目錄（如 `data/raw/`、`paper/`）。
3. **預備交接模板**：將 [`templates/HANDOFF.md`](templates/HANDOFF.md) 放進專案參考目錄，遇到長對話開始失憶或額度不足時，直接叫 Agent 按格式寫出交接檔後開新視窗續跑。

---

<a id="repo-map"></a>
## 倉庫結構導覽

- [`README.md`](README.md)：痛點速查表、觀念升級、分級路線圖與 30 秒套用入口
- [`playbooks.md`](playbooks.md)：7 套可直接複製貼上的進階 Prompt 與工作流模板，以及文末獨立的 Claude Code / Codex 工具操作速查
- [`case-studies-and-qa.md`](case-studies-and-qa.md)：4 個真實去敏 Before / After 實戰案例，與 10 題實驗室踩坑救火 Q&A
- [`templates/AGENTS.bioinfo.md`](templates/AGENTS.bioinfo.md)：60 行以內的生醫資訊專案規則檔精簡模板
- [`templates/HANDOFF.md`](templates/HANDOFF.md)：40 行以內的跨 Session 交接模板
- [`CONTRIBUTING.md`](CONTRIBUTING.md)：活文件貢獻指引與發 PR 前去敏自檢清單
- [`LICENSE`](LICENSE)：MIT License

---

<a id="credits"></a>
## 方法論致謝與參考來源

本指南綜合生醫資訊實戰經驗與以下公開工程方法論整理而成：

- **Lauren Tan（`@poteto`）**：`pstack` 開源工作流、*Delusional Prompting*、*Trust Pyramid*（確定性護欄優先於文字規則）、*Restate Before Acting* 與 *Evidence Before Confidence*。
- **Anthropic Claude Code 官方文件與 Boris Cherny 工作流**：`--worktree` 隔離並行、Plan Mode 先規劃後動手、`CLAUDE.md` 精簡原則（`<200` 行）、以可執行驗證（Verification-first）驅動代理程式迭代。
