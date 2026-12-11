# HANDOFF.md（跨 Session 交接模板）

> 當對話出現失憶、切語言、重複漏改條件或即將撞到額度上限時，要求目前 Agent 依此格式輸出交接檔，再 `/clear` 或開新 session 接手。

## 1. 目前狀態
- 任務目標：<一句話說明最終要達成什麼>
- 目前分支：<例如 `fix/vcf-ad-dp-filter`>
- 目前進度：<例如 Phase 2/3 完成，正在處理邊界測試>

## 2. 已完成與實測證據
- 已修改檔案：
  - `<path/to/file_a>`：<改了什麼>
  - `<path/to/file_b>`：<改了什麼>
- 最後一次實測指令與結果：<例如 `pytest tests/test_merge.py` -> `12 passed, 1 failed (test_empty_vcf)`>

## 3. 未完成與踩坑紀錄
- 待辦項目：
  - [ ] <項目 1>
  - [ ] <項目 2>
- 已確認的坑／根因：<例如 VarScan 輸出固定使用 `NORMAL/TUMOR` 欄名，不可硬編碼樣本前綴>

## 4. 明確禁止修改範圍
- 禁止修改：<例如 `paper/`、`data/raw/`、`core/legacy_parser.py`>
- 禁止動作：<例如本次接手全程不要 `git commit` / 不要更動既有基準測試輸出>

## 5. 新 Session 下一步最小動作
1. 依序讀取 `AGENTS.md`、`<計畫檔路徑>` 與本 `HANDOFF.md`。
2. 直接針對 `<具體檔案或測試案例>` 執行下一步修復，完成後重跑 `<驗證指令>`。
