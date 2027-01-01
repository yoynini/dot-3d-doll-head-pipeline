---
name: dot-3d-doll-head-pipeline
description: 從核准的彩色角色設計圖自動建立多角度彩色與無髮灰模參考、以 Blender MCP + bpy 從零建置可編輯 3D Doll 公仔頭模、做眼唇動態與獨立髮型驗收並歸檔交付。用於 Q版、公仔、可愛3D人物頭部及 turnarounds；不適用真人攝影測量、只要2D插畫或直接圖生影片。
---

# 3D Doll Head Pipeline v1.0.1

[安裝與可重現試跑教學](docs/dot-install-and-use.zh-TW.md)

目標：同一個角色從彩色造型錨點到可旋轉、可編輯、有拓樸、雙眼與眼皮、眉毛、睫毛、鼻唇耳、獨立頭髮及基礎頭部控制的 Blender 白／灰模。白模指不使用正式彩色貼圖的中性造型；實際驗收優先採**中灰黏土**以顯示曲面細節。彩色是造型、色彩與髮型參考，不是實體幾何證據。不是自動生成一張看似3D的圖。

## 啟動及自主執行

1. 先確認角色最新方向、唯一彩色主圖與素材權限、目標用途、可用生成工具、Blender 本機 GUI、MCP 實際回應、bpy API、算力費用及共用存檔規則；禁止混入已暫停方向的原始資料。
2. 啟動流程控制腳本：
   `python3 scripts/dot-headflow.py init --run /path/to/lightweight-run --anchor /path/to/approved-color-anchor.png --character "角色名" --provider dot --language zh-TW`
   會建立 manifest、提示詞包和狀態；各代理替換 --provider。不呼叫外部服務或下載模型。若已有經核准多角度圖，只做查驗、可從相同關卡匯入，不重複生圖。
3. 讀取 [references/dot-image-prompts.md](references/dot-image-prompts.md) 按 manifest 中對應角色及角度調用使用者核准的生圖工具；逐圖獨立生成、不做拼貼作為測量輸入。若有指定影像模型，先確認工具、版本與能力；實際調用才紀錄真實模型、輸入、輸出與額度。
4. 讀取 [references/dot-blender-gates.md](references/dot-blender-gates.md)，以 Blender Lab MCP GUI 操作及 bpy 計算雙軌完成 G0–G6。先用 MCP 在 GUI 查場景/物件並做可見效果驗證；再寫可重跑參數化 bpy/bmesh 腳本，必要時於 GUI 經 MCP 執行或獨立 CLI 計算，不能把 CLI 稱為 MCP。
5. 以 `python3 scripts/dot-headflow.py next --run RUN` 查下一關，`record --run RUN --stage STAGE --qa EVIDENCE.json` 填寫檢查及成果。見 [references/dot-evidence-contract.md](references/dot-evidence-contract.md)。每次 PASS 後自動執行 next 所回傳的關卡，不需手動選單或逐關詢問，直到 G6 完成；關卡未過時重試、修正、留樣、重測，不進下游。確認版本、每次交接、基礎指標與視覺證據。最多每關 3 次實質迭代；無改善則停止並列出疑點、補素材或更換構形方法。只有缺必要資料、不可逆、外傳、付費或授權邊界才中斷詢問。使用者保留人工終驗時不能代為批准。
6. 完成 G6 才可稱完整公仔頭部白／灰模：一份可重開、可編輯 .blend、逐關 QA、8 視角真實3D渲染、頭髮拆分、眨眼/視線及睫毛、色彩造型索引；口型、全身、衣服、完整動捕及影片不在本技能完成範圍。需要說話角色，另作口腔、音素與骨架工作流，不得虛報。
7. 輕量腳本、規格與交接留在專案工作區。媒體、blend、貼圖歸檔至使用者指定儲存位置；先寫入及核對雲端檔數/大小/SHA-256，再清本次暫存，保留可回滾的已驗收母檔，最終發布僅唯一最高畫質版本。多代理不覆寫其他人檔案，以各自前綴及版本。雲端 GPU 重運算僅在授權／額度內，完成驗證下載後關機、清除本次儲存庫/volume 並驗證停止計費。

## 閘門順序

R0 彩色錨點 → R1 多角度彩色 → R2 無髮灰模及獨立髮型造型參考 → G0 相機及地標 → G1 頭顱/頸部 → G2 眉眼 → G3 鼻唇耳 → G4 無髮頭模終驗 → G5 髮型與跟隨眼皮的睫毛 → G6 完整頭模組合、重開驗證/歸檔。

初版已測試關卡控制與實際 Blender 眼瞼 QA 報告格式相容性；完整成品流程仍需在不同角色獨立實測。案例門檻僅為起始值，不能宣稱端到端模型已驗證。
