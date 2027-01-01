# 3D Doll Head Pipeline｜3D 公仔頭模自動化流程

[English](README.md) · [中文 Skill](SKILL.zh-TW.md) · [English agent skill](SKILL.md)

**一張核准的彩色角色圖 → 一致的多角度參考 → 可編輯 Blender 公仔頭部模型。**

專為 Q 版人物、公仔、動漫角色與吉祥物頭部設計的 AI 代理製作技能。結合參考圖生圖提示詞、Blender MCP 即時操作、原生 Python/bpy 建模與逐關證據驗收，不把 AI 生成的 2D 圖片誤認為精準的 3D 量測。

## 功能

- **21 組參考圖提示詞**：8 張彩色多角度、8 張無髮灰模、5 張髮型參考，可選英文或台灣繁體中文。
- **10 道製作關卡**：R0–R2、G0–G6，包含幾何與目視檢查、獨立髮型、眼瞼動態與成品核對。
- **離線流程控制**：Python 3 標準函式庫，產生提示詞、關卡模板、檔案 SHA-256、失敗重驗與停損。
- **品質防呆**：雙眼使用實際評估後網格，至少 25 組眨眼與視線基本組合，另有獨立留樣及視覺檢查。控制器只核對報告，不能取代實際幾何驗收。
- **中英雙語**技術說明、可重複執行的自動測試。

```mermaid
flowchart TD
  R0[彩色角色錨點] --> R1[8張彩色多角度]
  R1 --> R2[8張無髮灰模＋5張髮型]
  R2 --> G0[相機及特徵量測]
  G0 --> G1[頭型及頸部]
  G1 --> G2[眉毛與雙眼]
  G2 --> G3[鼻唇耳精修]
  G3 --> G4[無髮頭模終驗]
  G4 -->|通過| G5[獨立髮型與睫毛綁定]
  G5 --> G6[完整可編輯頭模交付]
  G4 -->|未過| G2
```

## 開始使用

**[Codex、Antigravity、OpenCode 安裝方式與可重現試跑](docs/dot-install-and-use.zh-TW.md)**

流程控制工具需要 Python 3.9+；正式製作需要可操作核准影像生成器、Blender GUI 及相容 Blender MCP 的 AI 代理。原生 bpy 可用於可重複的數值建模與查驗。控制工具本身不需外部 API 金鑰或安裝第三方套件。

1. Clone 或下載此儲存庫，將整個目錄放進代理支援的 Skills 路徑，或讓代理直接讀取 [SKILL.zh-TW.md](SKILL.zh-TW.md)。
2. 提供自己的核准彩色角色設計圖。本儲存庫不附原始角色圖片或模型。
3. 建立離線工作流程：

```bash
python3 scripts/dot-headflow.py init \
  --run ./runs/example \
  --anchor /path/to/approved-color-anchor.png \
  --character "範例公仔" --language zh-TW
python3 scripts/dot-headflow.py next --run ./runs/example
python3 scripts/dot-headflow.py template --stage R0
```

由代理根據 Skill 實際生成參考圖及操控 Blender，真實檢查後填寫 QA 並記錄：

```bash
python3 scripts/dot-headflow.py record --run ./runs/example --stage R0 --qa /path/to/r0-evidence.json
```

**可交給 AI 的指令：**
> 請閱讀 SKILL.zh-TW.md，以我提供且核准的彩色角色圖為唯一設計錨點，從 R0 到 G6 自主執行，使用 Blender MCP＋原生 bpy 完成可編輯真實3D頭模。每個關卡實際驗收，未通過自動修正重驗，不得覆寫原始資料或未授權外傳素材。

## 自動測試

```bash
PYTHONDONTWRITEBYTECODE=1 python3 scripts/dot-test-headflow.py
```

## 版本與限制

V1.0.1 已通過離線流程、錯誤防呆與提示詞測試，也用真實 Blender 眼部報告確認資料格式相容性。這是 AI 代理自動化工作流程規格及控制工具，**不是一鍵直接2D轉3D的重建模型**。影像生成、Blender 與幾何/目視驗收需要代理實際執行；不同角色完整端到端建模、髮型及頭部終驗仍待獨立實作驗證。不包含完整半身、骨架或口播影片，也不承諾100%相似度。AI生成參考圖是造型參考，不是真實3D掃描。
