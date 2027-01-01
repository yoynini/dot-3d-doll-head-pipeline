# Agent 執行契約與回滾

`dot-headflow.py` 是本機 Python 3 標準函式庫的提示詞組裝 + 檔案證據/門檻控制，**不是一鍵生圖或Blender建模引擎**。AI 代理執行真實生成、MCP、bpy 與目視驗證，腳本提供可續跑關卡、提示詞、具體證據要求和防止錯誤推進的控制。不要偽造布林值或用測試 fixture 作正式輸出。使用工作樹中一份 SHA 版本鎖定的輕量狀態資料夾；媒體先寫到永久雲端歸檔位置（或已核對的同步路徑）再 record，避免 checkpoints 引用已刪暫存。已核對母檔改修需另存版本與新的 run/revision，不能偷偷改先前證據。若需要回到先前關卡：新 run 可重新記錄前面已通過的 immutable 檔案，便於繼承查驗而不必重生素材。

範例：
```sh
python3 scripts/dot-headflow.py init --run /path/lightweight-run --anchor /path/color-reference.png --character "Example Doll"
python3 scripts/dot-headflow.py next --run /path/lightweight-run
python3 scripts/dot-headflow.py template --stage G4 > /path/lightweight-run/dot-g4-evidence.json
# 代理依實際 QA 修改 status、checks、notes、artifacts；不要直接把所有檢查設 true
python3 scripts/dot-headflow.py record --run /path/lightweight-run --stage G4 --qa /path/lightweight-run/dot-g4-evidence.json
```
每關模板含 minimum_counts、檢核欄及 evidence roles。所有路徑為實際檔案（使用同步路徑或 symlink），影像集合必須各自不同內容；腳本記錄 size/SHA-256，下一關核對歷史證據。R1/R2 如已有圖可直接匯入達標素材；模板之8色、8灰、5髮是標準完整方案，少量圖先當待驗不可偽裝補齊。灰色參考圖和正式 Blender 渲染分開。
PASS 必須附真實觀察 notes、檔案、檢查項；FAIL 附原因與證據，保留重試計數；三次實質失敗停止，先改設計/素材/工具。單一操作者維護 run，不多代理共寫同一 JSON。避免覆寫；新版本另開 run。G4/G5/G6 眼部報告必須隨母檔雜湊，格式：
- `blend_sha256`：本關實際母檔 hash；
- `audit.tolerances_bu.actual_penetration_lt`：H=1 BU，預設 -0.0005；如其他比例先正規化；若採嚴格0亦可；
- `audit.eyeball_clearance_summary.states_tested >= 25`、`eval_subsurf_level >= 1`；
- `audit.eyeball_clearance_matrix`：neutral、look_left、look_right、look_up、look_down；各包含 blink_0.00、blink_0.25、blink_0.50、blink_0.75、blink_1.00；每組有 lid_margin_L/R、orbital_all_L/R 4 分區，各 `total_verts`、`min_clearance_bu`、`penetration_verts`。腳本驗證樣本非空、無超出容差、此報告與目前母檔相符。另附獨立留樣、視覺與面相交驗收（不能只看頂點值）。
- archive_manifest 應列雲端路徑／檔案 ID、獨立伺服器核對 size/SHA、成功與否、釋放本機容量、用途、未碰憑證與 GPU 清理結果。本腳本只確認檔案存在與 hash，並不證明 Drive 伺服器已上傳或 GPU 停止計費，代理需自行核驗。

實際 Blender QA 程式可輸出相容 JSON 格式供 eye_report 驗證，眼部測試通過不代表整體頭部終驗。若使用自身新版驗收 JSON，做 adapter 到上述 schema 並同時保留原始詳細報告。不覆寫其他代理既有檔案。
