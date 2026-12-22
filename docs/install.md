# 安装与使用

## 1. 装进一个研究项目

```bash
git clone <this repo> ~/bigauto            # 或任意稳定路径；skill 以软链接方式引用这里
bash ~/bigauto/tools/install.sh ~/research/my-project --init
```

- 所有 skill 以软链接装到 `<project>/.claude/skills/`。ARIS 通过项目内 manifest 和 `<project>/.aris/tools` 定位仓库。
- ARIS 的 30 个 skill（加自动带上的依赖）经 ARIS 自己的安装器安装，清单在 `<project>/.aris/installed-skills.txt`；卸载 ARIS 部分需在交互终端执行：`bash ~/bigauto/third_party/aris/tools/install_aris.sh <project> --uninstall`（会提示确认）。
- `--init` 从 `templates/project/` 建好 Research / Experiment / Writing 和 `bigauto.yaml`，已有文件不覆盖（单次实验模板 `PILOT.md` / `EXP_CARD.md` 由对应环节按实验子目录创建）。
- 先看计划时加 `--dry-run`。目标目录尚不存在时，使用空的临时目录计算 ARIS 安装计划。
- 安装清单在 `profiles/default.sh`，想多装或少装就改这个文件（或复制一份用 `--profile` 指定）；在已有项目里减少 skill 需先删掉对应软链接或卸载 ARIS 后再重装。
- 在 Windows 上请直接在 Git Bash 中运行 `tools/install.sh`（不要从 PowerShell/CMD 调用可能指向 WSL 的 `bash.exe`）。安装器会自动启用 `MSYS=winsymlinks:nativestrict` 并在写入前探测原生符号链接权限，`.bigauto/root` 会写成 PowerShell、Python 与 Git Bash 通用的路径格式。

装完在项目目录启动 Claude Code，说"用 bigauto 从选题开始"或直接 `/bigauto`。

## 2. Reviewer（跨模型评审，一次性）

ARIS 的评审类 skill（idea-creator、research-review、novelty-check、result-to-claim、kill-argument、各审计）默认通过 `codex` MCP 调用另一个模型。BigAuto 的"执行者不给自己打分"依赖这一步。

```bash
codex --version                      # 需要已登录的 Codex CLI
claude mcp add codex -s user -- python3 "$HOME/bigauto/third_party/aris/mcp-servers/codex-exec/server.py"
```

这条命令会写入用户级 Claude Code 配置，需要你自己执行。其他评审后端（Claude、Gemini、Grok、手动）见 `third_party/aris/AGENT_GUIDE.md` 的 reviewer 一节和 `third_party/aris/mcp-servers/`。

## 3. 生图

- 非数据图可以由 Claude、Codex 或 Gemini 来画，有一个能用就行。Claude 直接写 SVG / HTML，不需要额外配置。
- Codex 用本机 image gen：`aris:paper-illustration-image2`（需要 `third_party/aris/mcp-servers/codex-image2`，配置见其 README），或 `handoff-skills/paperbanana`（直接调用 `codex exec`）。
- Gemini 用 Antigravity CLI：装好并登录 `agy`，运行 `bash tools/imagegen_batch.sh --backend gemini ...`。脚本只为这次会话放行 `ls`、`cp`、`sips` 等保存图片要用的命令。
- 后台调用 `codex exec` 必须 `< /dev/null`，否则会卡在读 stdin；生成的图在 `~/.codex/generated_images/`（v1 经验）。
- PaperBanana 上游的独立运行入口需要 OpenRouter 或 Google API key，BigAuto 默认不用它。

## 4. 仓库自带工具

| 命令 | 用途 |
|---|---|
| `python tools/paper_pool.py stats "<query>"` / `search ...` | 三大会论文池：范围、等级、评分 |
| `python tools/paper_pool.py fetch && python tools/paper_pool.py build` | 重新下载 Paper Copilot 数据并重建池子 |
| `python tools/gallery.py search "<query>" --pattern pipeline` / `fetch <id>` | 顶会 Figure 1 风格参考 |
| `python tools/fig_qa.py <paper.pdf> --out <dir>` | 图内最小字号、图幅、裁切、逐页拼版 |
| `python tools/prose_compare.py fetch <arXiv ID>... --out <目录>` / `compare <目录> --ours <稿子>` | 取同类摘要，对比词数、句长、数字、括号和首句 |
| `python tools/prose_scan.py <main.tex>` | 禁用词、防御句式、段末 limitation |
| `bash tools/imagegen_batch.sh [--backend codex\|gemini] [--reference <图片>] <图目录> [<图目录> ...]` / `python tools/crop.py` | 从各图目录的 `prompt.txt` 批量生成候选，可附风格参考；裁边并按栏宽标 dpi |
| `python tools/vendor.py [--only name]` | 从上游刷新 `third_party/` 快照（规则在 `third_party/SOURCES.json`） |
| `python tools/check_refs.py` | 检查 skill 和文档里引用的路径都存在 |

批量生图用 PATH 上的 Codex CLI 或 Antigravity CLI（`agy`），路径可通过 `CODEX_BIN`、`AGY_BIN` 指定，默认后端可用 `IMAGEGEN_BACKEND` 指定。图形工具依赖 `PyMuPDF`、`Pillow` 或 `matplotlib`，论文池工具使用标准库。

## 5. Codex

ARIS 有 Codex 镜像（`third_party/aris/skills/skills-codex/`），CCFA、HERO、FigMirror 也都支持 Codex。`tools/install.sh` 目前只装 Claude Code 的项目目录；Codex 用户可以按各上游的 Codex 安装说明装，再把 `skills/` 下的 ba-* 链到 Codex 的 skill 目录。
