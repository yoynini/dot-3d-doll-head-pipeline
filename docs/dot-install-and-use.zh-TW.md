# Skill 安裝與使用教學

[English](dot-install-and-use.en.md) · [專案首頁](../README.zh-TW.md)

這是 Agent Skill（AI 代理可讀的技術規格與流程控制工具），不是 Blender 外掛安裝器，也不是按一下就完成 2D 轉 3D 的模型。安裝前先檢視來源與程式。離線控制工具只需 Python，不需 API 金鑰與額外套件。正式製作仍須具有核准影像生成、Blender GUI/MCP 與原生 bpy 操作能力。本專案不會自行安裝或設定 MCP。

## 1. 一次安裝：Codex、Antigravity、OpenCode 共用

macOS/Linux 可使用 `$HOME/.agents/skills` 個人共用路徑。資料夾名稱保持 `dot-3d-doll-head-pipeline`。固定已審核版本，避免覆寫現有技能。

```bash
SKILL_DIR="$HOME/.agents/skills/dot-3d-doll-head-pipeline"
if [ -e "$SKILL_DIR" ] || [ -L "$SKILL_DIR" ]; then
  printf '已存在，請先檢查再更新：%s\n' "$SKILL_DIR"
else
  mkdir -p "$(dirname "$SKILL_DIR")"
  git clone --depth 1 --branch v1.0.1 \
    https://github.com/yoynini/dot-3d-doll-head-pipeline.git "$SKILL_DIR"
fi
```

Windows PowerShell：

```powershell
$SkillDir = Join-Path $HOME ".agents/skills/dot-3d-doll-head-pipeline"
if (Test-Path $SkillDir) {
    Write-Output "已安裝，請先檢查再更新：$SkillDir"
} else {
    New-Item -ItemType Directory -Force (Split-Path $SkillDir) | Out-Null
    git clone --depth 1 --branch v1.0.1 https://github.com/yoynini/dot-3d-doll-head-pipeline.git $SkillDir
}
```

若只供單一專案使用，從該專案根目錄以相同防覆寫條件安裝至 `.agents/skills/dot-3d-doll-head-pipeline`。也可從 [Release 頁](https://github.com/yoynini/dot-3d-doll-head-pipeline/releases) 下載 ZIP，解壓縮整個資料夾、移除版本後綴並放到指定路徑。保留 `SKILL.md`、`scripts/`、`references/`、`docs/` 與 `examples/`，不要只複製一份 SKILL.md。已使用共用 Skills 路徑或軟連結者，依原有工作站管理方式安裝。

### 指定代理執行 Skill

| AI 代理 | 技能共用位置 | 呼叫方式 |
|---|---|---|
| Codex CLI／IDE | `~/.agents/skills` 或專案 `.agents/skills` | `$dot-3d-doll-head-pipeline`（或 `/skills` 選取） |
| Google Antigravity | 共用／專案路徑相同；個人也支援 `~/.gemini/config/skills` | `/dot-3d-doll-head-pipeline` |
| OpenCode | 共用／專案相容路徑相同 | `@dot-3d-doll-head-pipeline` |
| 其他代理 | 依實際技能載入規範，或指定檔案絕對路徑 | 讀取 `SKILL.md` 並遵循製作關卡 |

如未顯示技能，先確認正確目錄及入口檔，依工具支援方式重新載入／開新對話。遠端 AI 代理不能自動存取你的本機檔案或 Blender。要以繁體中文執行，可指定代理另讀 `SKILL.zh-TW.md`。

參考官方文件：[Codex/ChatGPT Skills](https://learn.chatgpt.com/docs/build-skills)、[Antigravity Skills](https://antigravity.google/docs/skills/)、[OpenCode Skills](https://opencode.ai/docs/skills/)。上表為官方支援的發現及呼叫方式，不代表這三個 AI 已各自完成一份實際頭模。

## 2. 不需生圖或 Blender，先完成離線試跑

```bash
cd "$HOME/.agents/skills/dot-3d-doll-head-pipeline"
python3 scripts/dot-headflow.py --help
PYTHONDONTWRITEBYTECODE=1 python3 scripts/dot-test-headflow.py
python3 examples/dot-first-run.py --run ./runs/offline-example-zh --language zh-TW
```

Windows 可將 python3 改為實際安裝的 python，並在對應技能資料夾執行。示範只產生小型合成色塊圖片（非正式角色），並組裝 21 組提示詞，停在待驗 R0，不把測試圖當公仔。完全不連生圖服務、不開 Blender、不上傳、不消耗 GPU 額度。
- 預期結果：`prompts: 21`、`next: "R0"`、`passed: []`。
- 檢查 `runs/offline-example-zh/dot-headflow-prompts.json`、`dot-r0-template.json`。
- 再跑一次用新 output 目錄，不會覆寫先前紀錄。
- 英文提示詞可用新目錄：`--language en`。

## 3. 正式使用範例：一個核准的風格化角色

提供核准彩色角色圖、風格方向、輸出位置與可用工具。在上方代理呼叫方式後貼上：

> 使用 3D Doll Head Pipeline Skill。我的核准彩色角色圖位於【絕對路徑】。目的是可編輯 Blender 公仔頭部模型，不是真人攝影測量。鎖定彩色角色造型，以已核准生圖工具補齊缺少的彩色／灰模角度；實測 Blender MCP GUI 連線，搭配原生 bpy 重複數值驗收。從 R0 到 G6 自動推進，任何一關未過便修正重驗，禁止覆寫原始資料。依我的存檔位置歸檔並記錄，需新授權、付費或工具不可用時停下，不外傳或發布原始圖。

正式建立 run（替換成核准素材實際路徑）：

```bash
python3 scripts/dot-headflow.py init \
  --run ./runs/my-doll \
  --anchor "/absolute/path/to/approved-character.png" \
  --character "我的公仔" --provider antigravity --language zh-TW
python3 scripts/dot-headflow.py next --run ./runs/my-doll
python3 scripts/dot-headflow.py template --stage R0 > ./runs/my-doll/dot-r0-qa.json
```

先目視核對彩色主錨點，另存來源索引（來源、授權、SHA、工具／成本前置檢查），再將真實驗收檔案路徑、觀察紀錄及檢查結果填入 R0 模板。未實際通過不可把 status 改成 PASS。

```bash
python3 scripts/dot-headflow.py record --run ./runs/my-doll --stage R0 --qa ./runs/my-doll/dot-r0-qa.json
python3 scripts/dot-headflow.py next --run ./runs/my-doll
```

通過 R0 後才進 R1。依提示詞包生成彩色／灰模、歸檔並重複 template → record → next。代理必須實際操作建模與目視查驗。完整規則見 [提示詞](../references/dot-image-prompts.md)、[Blender 驗收關卡](../references/dot-blender-gates.md)、[證據格式](../references/dot-evidence-contract.md)。失敗時記錄 FAIL 與具體原因、修正重測，同關累計三次失敗停損。歷史證據被改動就開新版本 run，不竄改舊紀錄。

## 4. 更新、安全及疑難排解

- 避免個人與專案範圍重複安裝同名技能；確認實際讀取的是正確版本。
- 更新前先看 release 與檔案差異，重新測試，保留上一版 run 紀錄；核准版本另存或使用安全更新方式，不執行未審查的 `curl | sh`。
- 缺少 Blender MCP、Blender 不相容、影像生成工具需授權：停下或使用另有核准的替代工具，誠實記錄實際路線。背景 bpy 不等同 MCP。
- 幾何量測報告不等於完成角色；示範檔不含正式模型／素材，也不會自動標示任何關卡 PASS。
