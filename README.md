# 生醫資訊研究人員的 AI Agent 實戰指南

給生醫資訊研究人員與研究生看的實用指南。從看懂 Agent 怎麼運作、怎麼設規則跟硬護欄，一路帶到多模型查核與防科學算錯的進階工作流。

- **線上圖文互動版**：[https://xu62u4u6.github.io/bioinfo-agent-guide/](https://xu62u4u6.github.io/bioinfo-agent-guide/)
- **本地互動網頁**：[`docs/index.html`](docs/index.html)

---

## 你現在卡在哪？（1 頁痛點速查表）

| 你現在遇到的狀況 | 立刻採取的解法 | 對應章節 |
|---|---|---|
| 剛開始用 AI 寫分析，還搞不懂 Agent 跟網頁聊天哪裡不同 | 先理解「大腦＋工具＋記憶」架構，並用 Git 守住檔案版本 | [第一章：從零講懂 Agent](chapters/01-what-is-agent.md) |
| 規則寫得越長 AI 越常漏看，該怎麼控管才有效 | 把 `AGENTS.md` 壓進 200 行，能用測試與 Hook 擋的不用文字拜託 | [第二章：規則、技能與硬護欄](chapters/02-rules-skills-hooks.md) |
| 生資工具參數幾十個看不懂，直接叫 AI 寫腳本怕參數用錯 | 先叫 AI 生一份單頁互動圖解 HTML，自己看懂參數再動手寫程式 | [第三章：怎麼挖不熟的技術與參數](chapters/03-dig-unfamiliar-tech.md) |
| 腦袋跑太快、指令太短，AI 常猜錯環境（Windows vs WSL）或改錯檔 | 照常丟短指令，尾端加上「動手前先叫它複述」；跑偏立刻按中斷 | [第四章：工作流 1](chapters/04-advanced-workflows.md#workflow-1) / [案例 4](chapters/05-cases-and-qa.md#case-4) |
| 測試全綠、圖也畫得出來，卻怕統計校正或欄位語意暗中算錯 | 開新對話叫 AI 當唯讀黑臉審查，再拿幾 KB 合成陷阱資料實跑 | [第四章：工作流 2](chapters/04-advanced-workflows.md#workflow-2) & [3](chapters/04-advanced-workflows.md#workflow-3) / [案例 1](chapters/05-cases-and-qa.md#case-1) |
| 對話太長 AI 開始失憶、切回英文，或做到一半撞到額度限制 | 立刻停手，照模板寫出 `HANDOFF.md` 後清空對話再開新視窗接手 | [第四章：工作流 4](chapters/04-advanced-workflows.md#workflow-4) / [交接模板](templates/HANDOFF.md) |
| 多開終端機改到同一份檔案撞車，或資料夾長滿廢棄 worktree | 共用核心檔一次只讓一個 AI 改；獨立任務集中放 `.worktrees/`，合併完立刻刪 | [第四章：工作流 5](chapters/04-advanced-workflows.md#workflow-5) / [案例 3](chapters/05-cases-and-qa.md#case-3) |
| 叫 AI 讀幾 GB 的 VCF 或大量 log 檔，Token 噴光又跑超慢 | 先 `head -n 20` 看表頭，改寫 Python 或 Bash 腳本掃全檔只印摘要 | [第四章：工作流 6](chapters/04-advanced-workflows.md#workflow-6) / [Q6](chapters/05-cases-and-qa.md#qa-6) |
| 模型只敢微調舊程式，不敢大改效能或砍掉一半冗餘 | 先綁定不能算錯的數值測試底線，再下高野心的重構目標 | [第四章：工作流 7](chapters/04-advanced-workflows.md#workflow-7) |

---

## 5 章導覽與建議閱讀順序

1. [**第 1 章：從零講懂 Agent**](chapters/01-what-is-agent.md)
   講清楚 LLM 跟 Agent 差在哪、為什麼不用自己寫 Agent，以及 Git 救命課。
2. [**第 2 章：規則、技能與硬護欄**](chapters/02-rules-skills-hooks.md)
   弄懂 `AGENTS.md` / `CLAUDE.md`、按需載入的 Skill，以及為什麼程式檢查比文字規定可靠。
3. [**第 3 章：遇到不熟的技術與參數怎麼挖**](chapters/03-dig-unfamiliar-tech.md)
   用 AI 產出單頁互動圖解 HTML，先看懂生資工具參數陷阱再寫腳本（附 VCF 圖解實例）。
4. [**第 4 章：7 套進階工作流與工具速查**](chapters/04-advanced-workflows.md)
   收錄複述對齊、唯讀黑臉審查、幾 KB 合成陷阱實測、交接接力、worktree 隔離、防爆 Token、數值底線重構，以及 Claude Code / Codex 速查表。
5. [**第 5 章：實戰案例與實驗室救火 Q&A**](chapters/05-cases-and-qa.md)
   4 個去敏真實 Before/After 案例，加上 10 題實驗室最常碰到的踩坑解法。

**建議讀法**：剛接觸終端機 AI 工具的同學，從第 1 章順著讀到第 3 章；已經在用 Claude Code 或 Codex 寫程式的人，可以直接看痛點速查表跳進第 4、第 5 章。

---

## 30 秒套用步驟

1. **複製專案規則模板**：把 [`templates/AGENTS.bioinfo.md`](templates/AGENTS.bioinfo.md) 複製到你的專案根目錄，改名為 `AGENTS.md`（用 Claude Code 的話可在 `CLAUDE.md` 引入它）。
2. **補上 3 個專案事實**：填入執行環境（WSL / conda / Docker）、最小測試指令（例如 `pytest`）與絕對不能動的目錄（例如 `data/raw/`、`paper/`）。
3. **預備交接模板**：把 [`templates/HANDOFF.md`](templates/HANDOFF.md) 留在參考目錄裡，遇到對話變笨或快撞額度時，叫它照格式寫出交接檔再開新對話。

---

## 專案結構

- [`chapters/`](chapters/01-what-is-agent.md)：5 章完整教學與進階工作流
- [`docs/`](docs/index.html)：線上圖文互動版與參數圖解範例頁面
- [`templates/AGENTS.bioinfo.md`](templates/AGENTS.bioinfo.md)：60 行以內的生資專案規則模板
- [`templates/HANDOFF.md`](templates/HANDOFF.md)：40 行以內的跨對話交接模板
- [`CONTRIBUTING.md`](CONTRIBUTING.md)：貢獻流程與去敏自檢清單
- [`LICENSE`](LICENSE)：MIT License

---

## 方法論致謝與參考來源

本指南結合生醫資訊研究實戰經驗與以下公開工程方法論整理而成：

- **Lauren Tan（`@poteto`）**：`pstack` 開源工作流、*Trust Pyramid*（程式硬護欄優先於文字規則）、*Restate Before Acting*（動手前先複述）、*Evidence Before Confidence*（先拿實測證據再下結論）與 *Delusional Prompting*（設大目標並綁死不可破壞的底線）。
- **Anthropic Claude Code 官方文件與 Boris Cherny 工作流**：`--worktree` 隔離開發、Plan Mode 先規劃後修改、`CLAUDE.md` 控制在 200 行以內，以及以可執行驗證（Verification-first）驅動修改。
