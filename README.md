# 生醫資訊研究人員的 AI Agent 實戰指南

給生醫資訊研究人員與研究生看的實用指南。零程式背景也能看懂，從「什麼是文字接龍」與「像指導教授一樣驗收 AI」開始，一路帶到 `AGENTS.md`、Skill／MCP 資安、互動參數圖解、高產實戰工作流、生資 5 道防線與 24/7 背景巡邏 Bot。

> **推薦起點 — Lab 0：10 分鐘動手熱身（[`sandbox/`](sandbox/README.md)）**
> 還沒準備好改自己手邊的研究資料？先到 [`sandbox/`](sandbox/README.md) 花 10 分鐘，直接拿裡面的微型假資料練習叫 AI 寫分析、做防呆檢查與跑測試，安全踩完第一遍再回頭讀章節更快上手。

- **線上圖文互動版**：[https://dionic.xyz/bioinfo-agent-guide/](https://dionic.xyz/bioinfo-agent-guide/)
- **主站**：[https://dionic.xyz/](https://dionic.xyz/)
- **本地互動網頁**：[`docs/index.html`](docs/index.html)
- **名詞白話小辭典**：[`glossary.md`](glossary.md)（不熟 [API](glossary.md#api)、[CLI](glossary.md#cli)、[Git](glossary.md#git-branch)、[Conda/Docker](glossary.md#docker-conda)、[SLURM](glossary.md#slurm-hpc)、[CI/CD](glossary.md#ci-cd) 等縮寫先點這裡）

---

## 你現在卡在哪？（1 頁痛點速查表）

| 你現在遇到的狀況 | 立刻採取的解法 | 對應章節 |
|---|---|---|
| 剛接觸終端機 AI，分不清 LLM、Agent 跟該選哪套工具（2026/12） | 看懂「大腦＋手腳＋記憶」、指導教授驗收法，並對照五大主流 Agent 選型 | [第 1 章：從文字接龍到 AI Agent](chapters/01-what-is-agent.md#agent-tools) |
| 規則寫得越長 AI 越常漏看，該怎麼控管才有效 | 把 `AGENTS.md` 壓進 200 行立好開機接龍，能用型別、測試與 Hook 擋的不用文字拜託 | [第 2 章：`AGENTS.md` 與 Hook 硬護欄](chapters/02-agents-md-and-hooks.md) |
| 想裝社群 Skill 或接外部 MCP，怕偷跑惡意腳本或外洩金鑰 | 分清 Skill 漸進載入與 MCP 插座，安裝前必過 4 條資安檢查清單 | [第 3 章：Skill、MCP 與資安紅線](chapters/03-skills-and-mcp.md#security-checklist) |
| 生資工具參數幾十個看不懂，直接叫 AI 寫腳本怕參數用錯 | 先叫 AI 生一份單頁互動圖解 HTML，自己看懂參數陷阱再寫程式 | [第 4 章：怎麼挖不熟的技術與參數](chapters/04-dig-unfamiliar-tech.md) |
| 腦袋跑太快、指令太短，AI 常猜錯環境（Windows vs WSL）或改錯檔 | 照常丟短指令，尾端加上「動手前先叫它複述」；跑偏立刻按中斷 | [第 5 章：工作流 1](chapters/05-advanced-workflows.md#workflow-1) / [案例 4](chapters/08-cases-and-qa.md#case-4) |
| 測試全綠、圖也畫得出來，卻怕統計校正或欄位語意暗中算錯 | 開新對話叫 AI 當唯讀黑臉審查，再拿幾 KB 合成陷阱資料實跑 | [第 5 章：工作流 2](chapters/05-advanced-workflows.md#workflow-2) & [3](chapters/05-advanced-workflows.md#workflow-3) / [案例 1](chapters/08-cases-and-qa.md#case-1) |
| 對話太長 AI 開始失憶、切回英文，或做到一半撞到額度限制 | 立刻停手，照模板寫出 `HANDOFF.md` 後清空對話再開新視窗接手 | [第 5 章：工作流 4](chapters/05-advanced-workflows.md#workflow-4) / [交接模板](templates/HANDOFF.md) |
| 多開終端機改到同一份檔案撞車，或電腦長滿廢棄 worktree | 核心檔鎖單線；獨立任務集中放 `.worktrees/`，合併完立刻刪 | [第 5 章：工作流 5](chapters/05-advanced-workflows.md#workflow-5) / [案例 3](chapters/08-cases-and-qa.md#case-3) |
| 叫 AI 讀幾 GB 的 VCF 或大量 log 檔，Token 噴光又跑超慢 | 先 `head -n 20` 看表頭，改寫 Python 或 Bash 腳本掃全檔只印摘要 | [第 5 章：工作流 6](chapters/05-advanced-workflows.md#workflow-6) / [Q6](chapters/08-cases-and-qa.md#qa-6) |
| 模型只敢微調舊程式，不敢大改效能或砍掉一半冗餘 | 先量化「普通（[Baseline](glossary.md#baseline)）」，綁死不能算錯的數值測試再設大目標 | [第 5 章：工作流 7](chapters/05-advanced-workflows.md#workflow-7) |
| 怕弄爆國網中心／不知道 Docker 跟 Conda 怎麼選 | 本機用 Conda / `uv` / Docker，國網改用 Apptainer；進駐 HPC 嚴禁在登入節點跑大計算 | [第 6 章：環境](chapters/06-bioinfo-guardrails.md#env-and-git) & [國網 HPC](chapters/06-bioinfo-guardrails.md#slurm-hpc) |
| 怕 AI 亂掰論文引用或畫出爛圖 | 查文獻強制附 PubMed / DOI 並鎖定 Zotero / EndNote 清單；圖表先啟用圖像檢查再過人眼 | [第 6 章：文獻與個資](chapters/06-bioinfo-guardrails.md#literature-privacy) & [圖表檢核](chapters/06-bioinfo-guardrails.md#figure-review) |
| 想幫 Python 分析加上自動測試 CI/CD | 用幾 KB 合成資料寫 `pytest`，直接套用現成 GitHub Actions 範本讓雲端每次自動把關 | [第 6 章：pytest 與 CI](chapters/06-bioinfo-guardrails.md#pytest-ci) / [CI 範本](templates/ci-python.yml) |
| 想讓 AI 定時巡邏伺服器、追新論文或盯背景測試任務 | 挑對 24/7 Bot 工具（OpenClaw／Orca／`/loop` 等），從唯讀早報開始分三階段導入 | [第 7 章：從 Agent 到 24/7 Bot](chapters/07-agents-to-bots.md) |

---

## 8 章＋Lab 0＋名詞小辭典＋CI 模板導覽與建議閱讀順序

0. [**名詞白話小辭典（`glossary.md`）**](glossary.md)
   用兩三句白話與生醫例子講懂 15 個常見縮寫（API、CLI、LLM、Token/Context、Git/Branch、Worktree、AGENTS.md、Skill、MCP、Hook、CI/pytest、Baseline、Conda/uv/Docker/Apptainer、SLURM/HPC、CI/CD）。
- [**Lab 0：10 分鐘動手熱身（`sandbox/`）**](sandbox/README.md)
  用內附的微型假資料先跑過一輪「叫 AI 寫腳本＋抓陷阱＋跑測試」，零風險體驗 Agent 工作節奏。
1. [**第 1 章：從文字接龍到 AI Agent**](chapters/01-what-is-agent.md)
   講清楚 LLM 文字接龍原理（附台大李宏毅老師課程資源）、2026/12 五大主流 Coding Agents 比較表、用「指導教授審學生」視角驗收 AI，以及 Git 救命課。
2. [**第 2 章：讓 AI 從你的規矩開始接龍：`AGENTS.md` 與 Hook 硬護欄**](chapters/02-agents-md-and-hooks.md)
   接續文字接龍原理說明為什麼開機第一頁要壓在 200 行內，以及為什麼「乾淨的程式碼基礎建設與測試」比長篇規則文件更能引導 Agent。
3. [**第 3 章：Skill 與 MCP：擴充領域知識、接上外部工具與資安紅線**](chapters/03-skills-and-mcp.md)
   對照 Skill 漸進載入與 MCP 工具插座的差別、介紹 `skills.sh` 搜尋與安裝指令，以及安裝前必過的 Prompt Injection 與惡意 `scripts/` 檢查清單。
4. [**第 4 章：遇到不熟的技術與參數怎麼挖**](chapters/04-dig-unfamiliar-tech.md)
   用 AI 產出單頁互動圖解 HTML，先看懂生資工具參數陷阱再寫腳本（附 VCF 過濾與合併圖解實例）。
5. [**第 5 章：7 套高產實戰工作流與 CLI 速查**](chapters/05-advanced-workflows.md)
   收錄複述對齊、唯讀黑臉審查、幾 KB 合成陷阱實測、交接接力、worktree 隔離、防爆 Token、先量化普通（Baseline）再大改的重構流程、多模型省額度分工，以及 Claude Code / Codex 操作速查表。
6. [**第 6 章：生資研究必備的 5 道防線（環境、測試 CI/CD、國網 HPC、文獻與圖表）**](chapters/06-bioinfo-guardrails.md)
   帶你一次立好 Conda/`uv`/Docker/Apptainer 與大檔不上 Git 規則、接上 [`templates/ci-python.yml`](templates/ci-python.yml) 自動測試、守住國網中心（NCHC）登入節點紅線、用 Zotero/EndNote 鎖定真實書目並做臨床個資去識別化，以及論文圖表的圖像檢查＋人眼複檢流程。
7. [**第 7 章：從 Agent 到 24/7 Bot：背景排程與自動巡邏**](chapters/07-agents-to-bots.md)
   比較互動式 Agent 與定時 Bot 的差異、2026/12 主流 Bot 生態對照（OpenClaw、Orca、Grok Bot、Claude Code `/loop` & `/schedule`、Codex 背景任務）、實驗室安全導入 3 階段與 Bot 資安紅線。
8. [**第 8 章：實戰案例與實驗室救火 Q&A**](chapters/08-cases-and-qa.md)
   4 個去敏真實 Before/After 案例，加上 10 題實驗室最常碰到的踩坑解法。
- [**Python CI/CD 模板（`templates/ci-python.yml`）**](templates/ci-python.yml)
  可直接複製進專案 `.github/workflows/ci.yml` 的 `ruff` + `pytest` 自動把關設定。

**建議讀法**：零終端機經驗的同學，先翻 [`glossary.md`](glossary.md) 並跑完 [**Lab 0（`sandbox/`）**](sandbox/README.md)，再順著讀第 1 到第 6 章；已經在用 Claude Code 或 Codex 寫程式的人，可以直接看痛點速查表跳進第 3、第 5、第 6、第 7 或第 8 章。

---

## 30 秒套用步驟

1. **複製專案規則模板**：把 [`templates/AGENTS.bioinfo.md`](templates/AGENTS.bioinfo.md) 複製到你的專案根目錄，改名為 `AGENTS.md`（用 Claude Code 的話可在 `CLAUDE.md` 引入它）。
2. **補上 3 個專案事實**：填入執行環境（WSL / conda / Docker）、最小測試指令（例如 `pytest`）與絕對不能動的目錄（例如 `data/raw/`、`paper/`）。
3. **預備交接模板**：把 [`templates/HANDOFF.md`](templates/HANDOFF.md) 留在參考目錄裡，遇到對話變笨或快撞額度時，叫它照格式寫出交接檔再開新對話。

---

## 專案結構

- [`glossary.md`](glossary.md)：15 個生醫新手常卡住的名詞白話小辭典
- [`sandbox/`](sandbox/README.md)：10 分鐘動手熱身練習區（Lab 0）
- [`chapters/`](chapters/01-what-is-agent.md)：8 章完整教學、生資 5 道防線、實戰工作流與案例問答
- [`docs/`](docs/index.html)：線上圖文互動版與參數圖解範例頁面
- [`templates/AGENTS.bioinfo.md`](templates/AGENTS.bioinfo.md)：60 行以內的生資專案規則模板
- [`templates/HANDOFF.md`](templates/HANDOFF.md)：40 行以內的跨對話交接模板
- [`templates/ci-python.yml`](templates/ci-python.yml)：Python 分析專案可直接複製的 GitHub Actions CI 模板
- [`CONTRIBUTING.md`](CONTRIBUTING.md)：貢獻流程與去敏自檢清單
- [`LICENSE`](LICENSE)：MIT License

---

## 方法論致謝與參考來源

本指南結合生醫資訊研究實戰經驗與以下公開教學及工程方法論整理而成：

- **國立臺灣大學李宏毅老師《生成式 AI 導論》**：用白話講透大型語言模型文字接龍原理的台灣公開中文課程（[課程網頁](https://speech.ee.ntu.edu.tw/~hylee/genai/2024-spring.php)／[YouTube](https://www.youtube.com/@HungyiLeeNTU)）。
- **Lauren Tan（`@poteto`）**：*Codebase is better guidance than docs*（程式碼基礎建設比長篇文件更能引導 Agent）、*Trust Pyramid*（程式硬護欄優先於文字規則）、*Restate Before Acting*（動手前先複述）、*Evidence Before Confidence*（先拿實測證據再下結論），以及先量化「普通（Baseline）」再設定高野心重構目標。
- **Anthropic Claude Code 官方文件與 Boris Cherny 工作流**：`--worktree` 隔離開發、Plan Mode 先規劃後修改、`CLAUDE.md` 控制在 200 行以內，以及以可執行驗證（Verification-first）驅動修改。
