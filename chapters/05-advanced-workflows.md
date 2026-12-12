# 第 5 章：7 套高產實戰工作流與 CLI 速查

這章收錄 7 套可直接複製使用的生醫資訊 AI Agent 工作流，以及文末的終端機工具操作速查表。每一套都對應一個實驗室常見難題：指令太短常猜錯、測試全綠卻偷偷算錯、對話太長開始失憶、多視窗撞車、面對幾 GB 大檔 [Token](../glossary.md#token-context) 噴光，或是沒有基準線就盲目重構。

目錄：
- [工作流 1：腦袋跑太快專用的「動手前先叫它複述」](#workflow-1)
- [工作流 2：唯讀黑臉審查（專抓測試全綠背後的統計錯）](#workflow-2)
- [工作流 3：幾 KB 合成陷阱測試（附終端機實作示範）](#workflow-3)
- [工作流 4：用計畫檔與 `HANDOFF.md` 接力（防對話太長失憶）](#workflow-4)
- [工作流 5：跨模型互查真假、多模型對照表與隔離 worktree](#workflow-5)
- [工作流 6：大檔先寫腳本掃摘要＋收尾 1 分鐘寫踩坑筆記](#workflow-6)
- [工作流 7：先量化「普通」，才知道什麼是「好」——設大目標並綁死數值底線](#workflow-7)
- [多模型省額度分工（不要把貴額度燒在瑣事上）](#model-tiering)
- [Claude Code / Codex 常用操作速查表](#cli-cheatsheet)

---

<a id="workflow-1"></a>
## 工作流 1：腦袋跑太快專用的「動手前先叫它複述」（`@poteto`）

- **什麼時候用**：腦袋想得比打字快，常常只丟一句十幾個字的短指令，沒寫清楚要在 Windows 還是 WSL 跑、要改哪個檔案，或要沿用哪種輸出格式。
- **核心做法**（源自 Lauren Tan `@poteto` 的 *Restate Before Acting*）：不用逼自己每次都寫長篇規格。碎片想法照樣丟給 AI，但在最後固定加一句「動手前先複述」。

### 可直接複製的 Prompt 模板

```text
先不要改任何檔案。
用你自己的話（5 行內）複述：
1. 你覺得我要解決的核心問題是什麼
2. 你打算動哪幾個檔案、用哪個執行環境（例如 WSL / conda / Docker / SLURM）
3. 有哪些你還沒確認的假設
等我回 OK 後再動手。
```

### 跑偏時一句話拉回

看到 AI 開始讀錯資料夾或跑錯環境，**馬上按中斷鍵**，不要等它跑完幾分鐘才補救。用一句短話拉回正軌：

```text
停。我是指 <A 目標或環境>，不是 <B>；先看 <@參考檔案路徑>，用 3 行重新確認後再繼續。
```

---

<a id="workflow-2"></a>
## 工作流 2：唯讀黑臉審查（專抓測試全綠背後的統計錯）

- **什麼時候用**：重要分析腳本要拿去畫論文圖表了，或是 PR 已經通過所有自動化測試準備合併。
- **核心做法**：原本的單元測試只檢查「寫程式的人已經想到的條件」。要防範程式能跑、圖也畫得出來，但科學結論卻算錯，必須**另開一個全新乾淨的對話**（或換另一家模型），叫它當一個只讀不改的黑臉審查員。

### 可直接複製的 Prompt 模板

```text
你是這次 PR / 分析腳本的「唯讀黑臉審查員」。
嚴格規定：只能讀取與跑驗證，禁止修改、新增或刪除任何專案檔案，也禁止執行 git commit / push / merge。

請專門找「程式能跑、測試全綠、圖也畫得出來，但科學或統計上算錯」的問題：
1. 統計檢定的分母、多重檢定校正（FDR）範圍、或過濾先後順序有沒有被悄悄改變？
2. 樣本 ID 對齊、空表、重複基因、缺值或型別轉換，會不會沒報錯但偷偷算錯？
3. 請用隔離資料夾（例如 git archive 或獨立暫存測試）實際跑一遍驗證。
4. 指出的每個問題都必須附上檔案路徑、行號與實測輸出，不能用猜的。
```

---

<a id="workflow-3"></a>
## 工作流 3：幾 KB 合成陷阱測試（附終端機實作示範）

- **什麼時候用**：檢查 VCF / MAF 合併腳本、RNA-seq 過濾邏輯、跨工具表格串接，或 Nextflow 分析流程。
- **核心做法**：叫 AI 肉眼讀程式碼檢查，很容易放過沒報錯但偷偷算錯的細節。改叫它在暫存資料夾裡建一組只有幾 KB 的合成陷阱資料實際跑過，常常一跑就抓出好幾個隱藏問題。

### 生資必測 6 大合成陷阱

1. **總深度 `DP` 跟等位基因深度 `AD` 寫反**：放一筆 `DP=200` 但 `AD=1` 的變異，專抓把 `AD` 筆誤成 `DP` 的過濾條件。
2. **跨樣本誤判共識**：樣本 A 只有 Caller 1 檢出、樣本 B 只有 Caller 2 檢出，檢查會不會誤合併成「2 個 caller 共識」。
3. **零筆變異的空輸入**：讓其中一個 caller 只有 VCF 表頭、0 筆變異列，檢查串接會不會崩潰或漏掉表頭。
4. **樣本欄名混用**：同時放進固定叫 `NORMAL/TUMOR` 跟帶樣本前綴的欄位（例如 `CASE1_N/CASE1_T`），測欄位有沒有錯位。
5. **染色體座標字串排序**：放進 `chr1:900` 與 `chr1:10000`、`chr10` 與 `chr2`，測是否把數字當文字排錯順序。
6. **混合輸出欄數不一致**：Paired 與 Tumor-only 樣本一起輸出時，檢查表頭欄數跟資料列欄數一不一樣。

### 具體終端機實作示範

不要只看文字描述，實際照這三步在終端機跑一次，就能親眼看到 [pytest](../glossary.md#ci-pytest) 有沒有擋住錯誤：

**步驟 1：建一個獨立暫存資料夾，把幾 KB 的假資料寫進去**

```bash
mkdir -p /tmp/vcf_trap_test
cat << 'EOF' > /tmp/vcf_trap_test/trap_caller1.vcf
##fileformat=VCFv4.2
#CHROM	POS	ID	REF	ALT	QUAL	FILTER	INFO	FORMAT	CASE1_N	CASE1_T
chr1	900	.	A	G	.	PASS	.	GT:DP:AD	0/0:80:80,0	0/1:200:199,1
chr1	10000	.	C	T	.	PASS	.	GT:DP:AD	0/0:60:60,0	0/1:100:80,20
EOF
```

**步驟 2：寫一支專門抓錯的測試腳本 `/tmp/vcf_trap_test/test_traps.py`**

```python
from pathlib import Path
from your_pipeline import filter_variants  # 換成你的合併或過濾函式

def test_trap_ad_vs_dp():
    vcf_path = Path("/tmp/vcf_trap_test/trap_caller1.vcf")
    kept = filter_variants(vcf_path, min_ad=5, min_dp=20)
    positions = [v.pos for v in kept]
    assert 900 not in positions, "錯把 DP=200 當成 AD，放過 AD=1 的假陽性"
    assert 10000 in positions, "正常變異 (AD=20) 不該被濾掉"

def test_trap_coord_sort():
    assert sorted([900, 10000]) == [900, 10000]
```

**步驟 3：用 `pytest` 實際跑，一眼看過沒過**

```bash
pytest -v /tmp/vcf_trap_test/test_traps.py
```

- **看到綠色 `PASSED`**：代表這組陷阱沒打穿你的程式。
- **看到紅色 `FAILED`＋提示字樣**（例如 `AssertionError: 錯把 DP=200 當成 AD`）：立刻知道哪一行條件寫反了，修完再重跑一次這行指令就好。

### 可直接複製的 Prompt 模板

```text
不要只用肉眼檢查 <目標腳本路徑>。
請先在 /tmp/ 建立一個獨立的暫存測試資料夾，做出總計幾 KB 的「微型合成陷阱資料」，必須包含：
1. DP=200 但 AD=1 的過濾陷阱
2. 樣本 A 僅 Caller 1 檢出、樣本 B 僅 Caller 2 檢出（防跨樣本假合併）
3. 只有 header、0 筆變異的空 VCF
4. NORMAL/TUMOR 與樣本前綴欄名混用
5. chr1:900 與 chr1:10000 的座標排序邊界
6. 混合輸出時表頭與資料列欄數對齊

寫一支 pytest 測試腳本實際對目標程式跑過這 6 項，把指令與每項通過／失敗的實際輸出貼給我。
```

---

<a id="workflow-4"></a>
## 工作流 4：用計畫檔與 `HANDOFF.md` 接力（防對話太長失憶）

- **什麼時候用**：跨多個模組的重構、多階段開發，或是單一對話聊超過十幾輪後，AI 開始漏看剛交代的條件、突然切回英文，或快撞到額度限制。
- **核心做法**：對話太長時 AI 會開始失憶，塞滿試錯紀錄的視窗繼續硬聊只會越改越亂。把目前狀態寫進計畫檔（例如 `notes/<topic>/PLAN.md`）與交接檔（參考 [`HANDOFF.md`](../templates/HANDOFF.md)），然後清空對話開新視窗接手。

### 步驟 1：叫快爆掉的對話整理交接檔

```text
停止改程式，不要再動任何檔案。
請照 templates/HANDOFF.md 的格式，整理一份交接檔：
1. 目前分支與做完的項目（附上實測通過或失敗的指令與結果）
2. 我提過但還沒改完的要求，加上已經踩過的坑與原因
3. 絕對不能動的目錄與禁止動作
4. 下一個新對話開工後第一個要讀的檔案與下一步動作
```

### 步驟 2：在全新對話精準接手

```text
請在目前分支 <branch-name> 接手 Phase <N>（任務 <T-x>）。
動手改程式前，先依序讀取：
1. AGENTS.md
2. <計畫檔路徑，例如 notes/topic/PLAN.md>
3. <交接檔路徑，例如 HANDOFF.md>

邊界限制：
- 全程不要執行 git commit 或 git push。
- 不要修改 <禁止目錄，例如 paper/ 或 data/raw/> 內的任何檔案。

改完後跑 <測試指令，例如 pytest -q>，回報測試結果與還缺什麼。
```

---

<a id="workflow-5"></a>
## 工作流 5：跨模型互查真假、多模型對照表與隔離 worktree

- **什麼時候用**：要做重大架構選擇、確認某份 AI 檢查報告有沒有亂編，或同時開兩三個終端機視窗趕進度。

### 5A：跨模型事實查核（抓幻覺）

Agent A 交出一份除錯或審查報告後，開另一個模型或新對話的 Agent B 交叉比對：

```text
請讀這份分析報告：<報告路徑>。
逐條查核裡面的結論是真是假：你必須對照實際程式碼行號或跑一次最小重現測試，清楚分成「已實測確認」、「推測還沒測」跟「誤報」。
```

### 5B：多模型討論後整理純事實對照表

重要的研究設計或架構問題，可以讓兩三個不同模型各自回答，再指定一個 Agent 整理成表格：

```text
把以上幾份建議整理成一份 Markdown 對照表，不要擅自改寫或腦補原本沒寫的意思：
1. 列出大家的共同交集
2. 列出明確分歧的地方與各自前提
3. 若採用主要方案，會影響到哪些現有模組或分析圖表
4. 拆出「這輪優先收尾」與「留到下一輪再試」的項目
```

### 5C：隔離 [worktree](../glossary.md#worktree) 並行三鐵律

多開視窗同時改程式，最常發生互相覆蓋同一份檔案，或是最後滿電腦都是廢棄資料夾。守住這三條規則就能根治：

1. **高耦合檔案鎖單線**：共用的主樣式表、核心解析器或同一支大腳本，同一時間只讓一個 Agent 修改。
2. **集中放在 `.worktrees/`**：獨立任務統一建在專案底下的 `.worktrees/`（記得先把 `.worktrees/` 加進 `.gitignore`），不要在專案外層散落一堆複製出來的工作目錄。
3. **合併完立刻刪**：開工前先檢查狀態；PR 一合併，當場刪掉 worktree 跟已合併的分支。

```bash
# 開工前先確認現在有哪些分支與分身目錄
git status
git worktree list

# 在專案內集中建一個隔離工作區（範例）
git worktree add .worktrees/feat-vcf-filter -b feat/vcf-filter

# PR 合併後立刻清乾淨
git worktree remove .worktrees/feat-vcf-filter
git branch -d feat/vcf-filter
```

---

<a id="workflow-6"></a>
## 工作流 6：大檔先寫腳本掃摘要＋收尾 1 分鐘寫踩坑筆記

- **什麼時候用**：要檢查幾 GB 的 VCF、基因表現矩陣或幾十份 log 檔，或是剛花超過半小時才解掉一個環境與格式地雷。

### 6A：讓程式掃資料，不讓 AI 硬讀全文（防爆 Token）

幾 MB 以上的表格或 log 檔，不要讓 AI 直接整份讀進對話，不只 [Token](../glossary.md#token-context) 會瞬間燒乾，模型還會看漏後半段。

```text
不要直接全文讀取這個資料夾或大表格，避免對話空間與 Token 爆炸。
先用 head -n 20 看表頭與欄位格式，再檢查專案裡有沒有現成腳本；沒有的話，寫一支可重跑的 Python 或 Bash 腳本掃過全檔，把筆數、缺值、異常值與摘要印出來給我看。
```

### 6B：收尾 1 分鐘把教訓存下來

每次花時間解完一個生資格式坑、容器相依性或排程環境地雷，結束前多補這一句：

```text
把剛才踩到的坑、根本原因，以及我們實測通過的解決指令，濃縮成 5 行以內的「Common Pitfalls」，補進對應的 SKILL.md 或專案 README.md（只寫實際驗證過的事實）。
```

---

<a id="workflow-7"></a>
## 工作流 7：先量化「普通」，才知道什麼是「好」——設大目標並綁死數值底線

- **核心原則**：**你必須先知道什麼叫做「普通（[Baseline](../glossary.md#baseline)）」，才知道什麼是「好」；因此動手優化前，一定要先能量化普通（耗時、記憶體、基準輸出數值）。**
- **為什麼這點決定成敗**：很多人常對 AI 下指令「幫我把這段程式改快一點」，卻連原本跑幾秒、吃多少記憶體、輸出了幾列都沒量過。沒有量化基準，你根本分不清改完是變快 5 倍還是慢 2 倍，更不知道統計數值有沒有在重寫過程中被改歪。
- **把目標開大，但先綁死安全網**：源自 Lauren Tan（`@poteto`）的經驗——如果你只叫 AI「稍微順一下這段程式」，它多半只在舊寫法上微調；反過來先量好普通成績、用測試綁死**絕對不能算錯的數值底線**，再給一個高野心目標（例如執行時間從 45 秒縮到 5 秒內），AI 才會大膽換成向量化或更省記憶體的寫法。
- **絕對前置條件**：**還沒量出基準成績並寫好數值比對測試前，千萬不要下大改或加速指令。**

### 具體 3 步驟實作示範

**步驟 1：先用舊版程式量出「普通」是多少，存下一份對照輸出**

```bash
/usr/bin/time -v python run_analysis.py --input test_10k.tsv --out /tmp/baseline_out.tsv
```

（若只要看耗時，直接用 `time python run_analysis.py ...` 也可；重點是把目前耗時、尖峰記憶體與基準輸出先記下來。）

**步驟 2：寫死數值比對測試，先確認舊版自己跑得過**

> 範例使用 `pandas` 與 `numpy`；若你的專案沒有這兩個套件，改用 Python 內建的 `csv` 與 `math.isclose` 也能做到同樣檢查。

```python
# tests/test_baseline.py
import pandas as pd
from numpy.testing import assert_allclose

def test_numerical_baseline(tmp_path):
    baseline = pd.read_csv("/tmp/baseline_out.tsv", sep="\t")
    new_out = pd.read_csv(tmp_path / "new_out.tsv", sep="\t")

    assert list(baseline.columns) == list(new_out.columns)
    assert len(baseline) == len(new_out)
    assert_allclose(new_out["pvalue"].to_numpy(), baseline["pvalue"].to_numpy(), rtol=1e-7, atol=1e-12)
    assert_allclose(new_out["fdr"].to_numpy(), baseline["fdr"].to_numpy(), rtol=1e-7, atol=1e-12)
```

先跑一次 `pytest -v tests/test_baseline.py`（把 `new_out` 先指向舊版輸出確認測試框架正常）。

**步驟 3：拿著量化後的普通基準去下高野心重構指令**

```text
目前基準線（Baseline）：run_analysis.py 處理 test_10k.tsv 耗時 45 秒、記憶體 4.2 GB，基準輸出存於 /tmp/baseline_out.tsv。
目標：在不改變任何輸出數值的前提下，把執行時間縮短到 5 秒內，或把尖峰記憶體壓到 1 GB 以下。
不能算錯的數值底線：所有欄位、列數與數值必須逐欄通過 tests/test_baseline.py 裡的 assert_allclose 檢查。
步驟：先說明你打算怎麼用向量化或串流處理改寫，等我確認後再動手。改完後執行 time python run_analysis.py 與 pytest -v tests/test_baseline.py，把前後耗時、記憶體與測試結果貼給我。
```

### 另外三個常用模板

1. **把歷史 bug 全轉成回歸測試**
   ```text
   查一下這個專案過去 git log 裡修過的每一個科學計算或格式解析 bug，全部轉寫成極小的合成回歸測試，確保以後不管怎麼重構都不會再犯。先列出你從 git log 整理的 bug 清單跟預計寫的測試，我確認後再動手。
   ```
2. **砍掉一半維護複雜度而不弄壞測試**
   ```text
   目標：在現有測試全過的前提下，找出 <目標資料夾> 裡可以安全刪掉的死程式、重複邏輯或過度包裝，目標是把複雜度砍掉一半。
   規則：每次只拆一組無用結構，刪完立刻跑完整測試，附上刪除前後的行數跟測試結果。
   ```
3. **跳脫細節檢查研究設計與對照組**
   ```text
   先跳開目前的程式碼細節，從這個生醫研究問題出發，給我更嚴謹的負對照實驗設計或驗證基準建議。
   請分成兩部分回答：
   1. 目前這一版如何用最小修改紮實收尾（不擴大這輪範圍）
   2. 留待下一輪驗證的延伸方向與前提條件
   ```

---

<a id="model-tiering"></a>
## 多模型省額度分工（不要把貴額度燒在瑣事上）

不論用的是實驗室共用預算還是個人月費方案，最強模型的推理額度永遠有限。把最貴的模型拿去做「改 50 個檔案標題」或「幫文字潤稿」，幾輪下來就把今天的高階額度燒光了。建議用簡單的分級習慣省額度：

- **主力強模型（留給高風險、高難度決定）**：任務一開始的架構規劃、卡關很久的複雜除錯、統計邏輯設計，以及 [工作流 2](#workflow-2) 的唯讀黑臉審查。
- **輕量／快模型（留給規格清楚的例行勞力）**：照現有範例補寫 `pytest` 測試、批次整理檔案或改欄位名稱、把 log 濃縮成幾行摘要、翻譯或潤飾文件。
- **動手大改前先問 ROI 划不划算**：每次準備花大量 Token 叫 AI 做大工程前，先停三秒想一下回報率（ROI）——改 50 個結構相同的設定檔，自己寫（或請快模型寫）一支 10 行 Python 腳本 1 秒跑完就好，別讓主力模型一筆一筆改到額度見底；一次性腳本能跑出結果就好，也不用過度包裝成大型架構。

---

<a id="cli-cheatsheet"></a>
## Claude Code / Codex 常用操作速查表

> 提醒：上面的工作流觀念通用各版本；下表列出的快捷鍵與參數可能隨工具改版調整，使用時請以該版本 `--help` 或官方說明為準。需要定期背景巡邏的指令（例如 `/loop`、`/schedule`）則統一在 [第 7 章](07-agents-to-bots.md) 說明。

| 操作需求 | Claude Code 常用方式 | Codex 常用方式 |
|---|---|---|
| 先規劃、唯讀不改檔 | 按 `Shift + Tab` 切換到 Plan Mode | 切到唯讀或需要逐次確認的執行模式 |
| 發現跑偏立刻打斷 | 按 `Escape`（或 `Ctrl+C`），再補一句拉回 | 按 `Ctrl+C` 中斷目前的生成與指令執行 |
| 對話太長清空重來 | 輸入 `/clear`（完全重置）或 `/compact`（壓縮摘要） | 先輸出 `HANDOFF.md`，再開新對話或壓縮上下文 |
| 接回上一次沒聊完的對話 | 執行 `claude --resume` 選擇之前的對話 | 執行 `codex resume`（或對應歷史恢復指令） |
| 隔離分支並行開發 | 啟動時帶 `--worktree <name>`（或先手動建 `.worktrees/`） | 手動執行 `git worktree add .worktrees/<name>` 後進該目錄開工 |
| 防撞與收尾清理 | 開工前 `git worktree list`；合併後 `git worktree remove` | 同左（Git 原生指令兩邊通用） |

---

- 上一章：[第 4 章：遇到不熟的技術與參數怎麼挖](04-dig-unfamiliar-tech.md)
- 下一章：[第 6 章：生資研究必備的 5 道防線（環境、測試 CI/CD、國網 HPC、文獻與圖表）](06-bioinfo-guardrails.md)
- 實戰案例與救火：[第 8 章：實戰案例與實驗室救火 Q&A](08-cases-and-qa.md)
