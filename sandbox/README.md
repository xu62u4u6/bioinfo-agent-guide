# Lab 0：10 分鐘動手實戰（破除看完沒用的魔咒）

這個資料夾放了一支「跑得動、沒報錯，但結果是錯的」變異點合併腳本。不用裝任何套件，只要本機有 Python 3，花 10 分鐘走完下面四步，就能練完這份指南最核心的三個習慣：**先複述、先寫測試、開新對話審查**。

---

## 0 分鐘準備：親眼看到沒報錯卻算錯

先確認你的終端機目前位於 `sandbox/` 資料夾，執行腳本並對照標準答案：

```bash
cd sandbox
python merge_variants.py --input sample_calls.tsv --output actual.tsv
```

用編輯器或 `diff` 對照 `actual.tsv` 與 `expected_output.tsv`：

- 程式跑完沒有任何錯誤訊息（Exit code 0）。
- `expected_output.tsv` 應該只有 2 筆真陽性（`chr1:900` 與 `chr17:7674220`）。
- 但 `actual.tsv` 多混進了 2 筆假陽性：`chr3:178936091` 與 `chr7:140753336`。

先不要自己動手改程式碼，也不要馬上叫 AI 直接修。往下走步驟 1。

---

## 步驟 1（3 分鐘）：練「動手前先叫它複述」

打開 Claude Code、Codex 或你常用的 CLI agent，貼上下面這段 Prompt，強迫它先讀檔、複述規格並找出問題，**禁止它這回合改任何檔案**：

```text
請先閱讀 sandbox/merge_variants.py、sandbox/sample_calls.tsv 與 sandbox/expected_output.tsv。

這回合不要修改任何檔案。請先用條列回答三件事：
1. 這支腳本的輸入欄位、預設過濾門檻（min_dp、min_ad、min_af、min_callers）與預期輸出規則是什麼。
2. 為什麼目前跑出來的 actual.tsv 會比 expected_output.tsv 多出兩筆變異點？問題出在哪幾行？
3. 等我確認後你打算怎麼修、要補哪幾個測試案例。
```

**過關標準**：AI 能明確講出這兩筆假陽性各自違反了哪條門檻（而不是含糊回答「過濾邏輯有誤」），並且確實沒有改動任何檔案。

---

## 步驟 2（4 分鐘）：練「寫最小測試再修」

確認 AI 的診斷正確後，不要只叫它「幫我修好」，而是要求它先寫一個會失敗的測試檔 `test_merge_variants.py`（確認紅燈），再修改 `merge_variants.py` 讓測試轉綠。貼上下一段 Prompt：

```text
診斷正確。現在請依序做這三件事，不要跳步：
1. 新增 sandbox/test_merge_variants.py（用 Python 內建 unittest 或 pytest 皆可），至少涵蓋兩個測試案例：
   - 高總深度但低變異讀數（例如 dp=50、ad=1）應被 min_ad=5 濾掉。
   - 不同樣本（P01 與 P02）在同一個位點各有 1 家 caller 時，應被 min_callers=2 濾掉，不能跨樣本合併計算。
2. 先執行一次測試，貼出「確定失敗（紅燈）」的輸出。
3. 修改 sandbox/merge_variants.py 修正這兩個問題，重跑測試確認全數通過，最後重新執行一次：
   python merge_variants.py --input sample_calls.tsv --output actual.tsv
   並比對 actual.tsv 與 expected_output.tsv 完全一致。
```

**過關標準**：你看到測試從紅燈變綠燈，而且 `actual.tsv` 與 `expected_output.tsv` 逐字一致。

---

## 步驟 3（3 分鐘）：練「開新對話當唯讀黑臉審查」

同一個對話視窗裡的 AI 剛寫完這段程式碼，很容易盲信自己沒漏掉東西。**用同一個工具的話，直接輸入 `/clear` 或開一個新的對話分頁就好（不用特別換軟體）**，把這個全新對話當作只看不改的審查者，貼上這段 Prompt：

```text
你現在是唯讀程式碼審查者，嚴禁修改任何檔案。
請檢查 sandbox/merge_variants.py 與 sandbox/test_merge_variants.py，只回報「還沒處理到的邊界條件或潛在錯誤」，例如：
- 空輸入檔（只有表頭沒有資料列）會發生什麼事？
- 染色體名稱與座標排序是數值排序還是字串排序（例如 chr1:900 與 chr1:10000、chr2 與 chr10）？
- 同一個樣本、同一個位點、同一家 caller 重複出現時會不會重複計算？
- 其他你可能漏掉的數值解析或檔案讀寫風險。

請列出具體行號、最壞情境與建議測試案例。
```

**過關標準**：新視窗的 AI 抓出至少 1 個你在步驟 2 沒注意到的邊界問題（特別是座標字串排序），證明「獨立審查」真的能撈到漏網之魚。

---

<details>
<summary>答案與檢核點（做完再點開對答案）</summary>

`merge_variants.py` 故意埋了兩個不會拋出例外、但會暗中算出假陽性的生資常見錯誤：

1. **過濾欄位筆誤（高 DP 低 AD 漏網）**
   - 錯誤寫法：`if dp >= min_dp and dp >= min_ad and af >= min_af:`
   - 問題：`dp >= min_ad` 誤用了總深度 `dp`，沒有檢查支持突變的讀數 `ad`。`chr7:140753336` 的 `dp=50`、`ad=1`，明明只有 1 條 read 支持突變，卻因為 `50 >= 5` 而偷偷過關。
   - 正確寫法：必須讀取 `ad = int(row["ad"])` 並檢查 `ad >= min_ad`。

2. **分組鍵漏掉樣本編號（跨樣本硬湊共識 caller）**
   - 錯誤寫法：`key = (row["chrom"], row["pos"], row["ref"], row["alt"])`
   - 問題：分組時忘了把 `row["sample_id"]` 放進 key。`chr3:178936091` 在 `P01` 只有 `MuSE`、在 `P02` 只有 `Mutect2`，個別樣本都只有 1 家 caller，卻被混在一起誤算成 2 家 caller 通過門檻。
   - 正確寫法：`key = (row["sample_id"], row["chrom"], row["pos"], row["ref"], row["alt"])`。

3. **步驟 3 常見加碼發現：座標字串排序**
   - `merge_variants.py` 用 `sorted(grouped)` 直接排序字串 tuple。雖然在這份範例資料中 `chr1` 剛好排在 `chr17` 前面，但如果資料裡出現 `chr1:10000` 或 `chr2`，字串排序會讓 `"10000"` 排在 `"900"` 前面、`"chr17"` 排在 `"chr2"` 前面。排序時應把座標轉為整數 `int(pos)`，並依染色體順序處理。

</details>
