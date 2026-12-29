<!-- via54-gh-hero:start -->
# via54MedSlide

> 生产级全自动循证医学 PPTX 生成与排版引擎——医学演示里字不打架、角标不错位、36 篇文献引文一条不漏。

**核心能力**

- 零重叠排版：视网膜几何防遮挡校验，文字块与角标不会互相覆盖
- 引文全覆盖：36 篇文献 100% 覆盖，角标与文献条目可逐条复核
- 一键自愈部署：`setup.sh` / `setup.bat` 自动扫依赖、静默补齐、配字体、绑宿主 Agent、跑高可用冒烟测试
- 双入口：Web GUI 工作台（`gui`）、端到端批量生成（`generate`）、几何与文献审查（`audit`）

**快速开始**

```bash
chmod +x setup.sh && ./setup.sh                  # Windows 双击 setup.bat
python3 -m via54medslide.cli doctor --heal       # 环境自检与依赖一键修复
```

文档索引：[llms.txt](./llms.txt) · 完整说明见下方原有章节。
<!-- via54-gh-hero:end -->

<!-- via54Lab-brand-header:start -->
<div align="center">
  <img src="./assets/via54-icon-128.png?v=70" alt="via54MedSlide" width="64" height="64" />
  <br/>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/via54lab-mark-dark.svg?v=71" />
    <img src="./assets/via54lab-mark.svg?v=71" alt="54" height="36" />
  </picture>
  <p><strong>via54MedSlide</strong></p>
</div>
<!-- via54Lab-brand-header:end -->

<!-- via54Lab-growth-cta:start -->
<p align="center">
  <a href="https://via54.net/medslide/"><strong>🚀 Live Demo 排版引擎</strong></a> · 
  <a href="https://via54.net/index/blog/medslide-design-vs-gamma-tome-canva.html"><strong>📖 架构横评</strong></a> · 
  <a href="https://via54.net/mcp"><strong>🔌 MCP Index</strong></a> · 
  <a href="https://via54.net/index/services.html?utm_source=github&utm_medium=readme&utm_campaign=via54MedSlide"><strong>🛠️ 私有化部署 / 定制开发评估（30秒测算）</strong></a>
</p>
<p align="center"><sub>Want this running behind your firewall in 2–4 weeks? — <a href="https://via54.net/index/services.html?utm_source=github&utm_medium=readme&utm_campaign=via54MedSlide">get a 30s estimate &amp; full source code delivery on via54.net</a>.</sub></p>
<!-- via54Lab-growth-cta:end -->

<!-- via54Lab-tagline:start -->
> **字不打架，角标不错位，医学 PPT 这回真省心。**
>
> *Medical decks where nothing collides—and every citation lands.*
<!-- via54Lab-tagline:end -->

<div align="center">


> **🌐 语言选择 (Language)**: [🇨🇳 简体中文](#) (当前) | [🇺🇸 English](./README_EN.md)

**生产级全自动循证医学演示文稿 (PPTX) 生成与排版算法引擎**
*Multi-Agent 兼容 · 零重叠物理防遮挡保证 · 36篇文献 100% 覆盖 · Web GUI 交互工作台*

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/license-via54Lab_No--Claude--Code-crimson.svg)](https://opensource.org/licenses/MIT)
[![Multi-Agent](https://img.shields.io/badge/Multi--Agent-Antigravity%20%7C%20Claude%20%7C%20Codex%20%7C%20WorkBuddy%20%7C%20Hermes-success.svg)](#)
[![Zero-Collision](https://img.shields.io/badge/Retina%20Layout-Zero%20Collision%20100.0-emerald.svg)](#)

</div>

---

## 🌟 核心特性与架构升级

### Comparison: `via54MedSlide` vs Gamma, Canva AI, Marp & EvidenceMD

| Capability | **via54MedSlide** (Open-Source) | Gamma / Canva AI | Marp / Quarto | EvidenceMD / MACg |
|---|---|---|---|---|
| **Deterministic 0px Layout Engine** | Yes (Flexbox + Knuth-Plass + AABB solver) | Stochastic AI layouts | Strict CSS/Markdown | Cloud templates |
| **Native OOXML Citations & Superscripts** | Yes (`baseline="30000"`, 1:1 footnote table) | Manual / flat text | Manual Markdown | Literature-linked |
| **Local-First Editable `.pptx` Output** | Yes (pure Python, institutional templates) | Web-first export | CLI export | Cloud web app |
| **Automated Collision Linting** | Yes (`VisualLinter` AABB gate) | No | No | No |

> **Full English Engineering Benchmark**: [via54MedSlide vs Gamma, Tome & Canva AI (EN)](https://via54.net/index/en/blog/medslide-design-vs-gamma-tome-canva.html) · [English Product Page](https://via54.net/index/en/project-via54medslide.html)

`via54MedSlide` 专为临床学术交流、国家级课题答辩、指南宣讲等高规格演示场景设计，集成了现代编译级排版算法体系与跨 Agent 自愈部署架构：

1. **5 大生产级排版算法内核**：
   - **Flexbox 弹性盒树模型 (`algo/flexbox_engine.py`)**：纯 Python 规范实现 CSS 弹性布局，卡片与图文动态自适应，告别生硬固定坐标；
   - **Knuth-Plass TeX 级动态规划折行 (`algo/knuth_plass.py`)**：依据 W3C clreq 中文排版需求，最小化换行惩罚（Demerits），标点悬挂与避头尾规范，根绝断行孤字；
   - **LayoutSolver 约束松弛求解器 (`algo/layout_solver.py`)**：严格保障正文卡片与页底学术脚注之间的物理呼吸安全带（$\ge 0.12"$）；
   - **VisualLinter AABB 几何质检 (`algo/visual_linter.py`)**：2D 物理包围盒碰撞检测，自动化拦截文字溢出与元素遮挡；
   - **SlideIR 增量热修补 (`algo/patch_engine.py`)**：声明式 AST 数据契约，单页快速微调与 50 步无损时光机。
2. **严苛医学质量门禁 (AA+ 级)**：
   - 全案 25 页黄金临床结构（疾病现状 ➔ 诱发机制 ➔ 诊疗突破 ➔ 全程管理）；
   - 36 篇中外重磅指南/文献 100% 覆盖引用；
   - 真实 DrawingML XML 上标属性 (`baseline="30000"`) 与正文/脚注 1:1 双向映射；
   - 附录自动收录双联 01-36 全景大表；
   - 单图唯一哈希去重（0 重复配图）。
3. **交互式 Web GUI Studio (Port 9050)**：
   - **排版参考图功能**：支持按下 `Cmd+V` / `Ctrl+V` 粘贴任意截图，或直接拖拽图片素材进工作台；
   - **多画幅智能分析**：自动解析参考图长宽比，智能推荐双栏对比 (`SPLIT_COMPARE`)、时间轴 (`TIMELINE_PROCESS`) 或三卡网格 (`CARD_GRID_3`)；
   - **一键套用版式**：点击一键自动将参考图版式架构应用至当前幻灯；
   - 纯 Python 零外部框架依赖，双击即用。

---

## 📦 双版本选择与发布说明

本项目提供两个版本，以适应不同的团队协作与工具生态需求：

### 版本 1：`release/traework-native` (Tag: `v1.0.0-traework`)
- **适用场景**：深度依赖 TraeWork 工具生态或 Trae IDE 的团队；
- **特点**：保留完整的 `traework` 命令行主命名空间，与原有的交互向导及工作流完全对齐。

### 版本 2：`master` / `release/agent-agnostic` (Tag: `v2.0.0-universal`，默认推荐)
- **适用场景**：任何开发者、跨平台 CI/CD 流程或使用不同 AI 编程工具的用户；
- **特点**：**不强绑定任何特定工具**，部署时使用什么 Agent，就自动感知并自适应绑定什么 Agent：
  - 接入 **Google Antigravity** 时：自动挂载至 `~/.gemini/antigravity/skills/via54medslide` 全局技能；
  - 接入 **OpenAI Codex / Copilot** 时：自动注入 `AGENTS.md` 任务执行策略；
  - 接入 **WorkBuddy / CodeBuddy** 时：自动注册 `.vscode/tasks.json` 一键图形化任务；
  - 接入 **Hermes-Agent / OpenClaw** 时：自动生成 OpenAPI / JSON-RPC 工具描述 `via54medslide_tools.json`；
  - 接入 **Trae / TraeWork** 时：自动启用原生双向兼容通道。

---

## 🚀 极速一键自愈部署 (One-Click Auto-Heal Setup)

本工程具备**全自动依赖扫描、静默补齐、字体配置、Agent 绑定与高可用冒烟测试**能力。无论在任何新机器或容器中，只需运行一行命令：

### Linux / macOS 系统
```bash
git clone https://github.com/veawho/via54MedSlide.git
cd via54MedSlide
chmod +x setup.sh
./setup.sh
```

### Windows 系统
双击运行根目录下的 **`setup.bat`** 即可。

---

## 💻 命令行与操作使用指南

部署完成后，可以直接通过 `via54medslide`、`medslide` 或 `traework` 命令执行操作：

| 任务需求 | 执行指令 |
| :--- | :--- |
| **启动 Web GUI 交互工作台** | `python3 -m via54medslide.cli gui --port 9050` |
| **极速端到端批量生成全案文稿** | `python3 -m via54medslide.cli generate` |
| **视网膜几何防遮挡与文献审查** | `python3 -m via54medslide.cli audit <pptx_file>` |
| **交互式新手引导向导** | `python3 -m via54medslide.cli wizard` |
| **环境自检与依赖一键自愈修复** | `python3 -m via54medslide.cli doctor --heal` |
| **重新绑定当前宿主 Agent** | `python3 -m via54medslide.cli bind` |

---

## 🌐 Architecture & Technical Comparison | via54Lab Portal

- **Canonical Blog Comparison / 深度对比与架构解析**：[via54MedSlide & via54Design vs Gamma, Tome & Canva AI: Compile-Grade 0px Typography & Pure Go Speed](https://via54.net/index/blog/medslide-design-vs-gamma-tome-canva.html)
- **English Overview / Deterministic Medical PPTX Compiler**：[via54MedSlide (EN) — Evidence-Grounded Slide Engine](https://via54.net/index/en/project-via54medslide.html)
- **Live Medical Slide Studio / 在线演示工作台**：[via54.net/medslide/](https://via54.net/medslide/)
- **via54Lab Studio Portal & Enterprise Solutions / 实验室总入口与企业级方案**：[via54.net/index/en/](https://via54.net/index/en/) · [中文总入口](https://via54.net/index/) · [Enterprise Solutions](https://via54.net/index/en/services.html)

---

## 📄 开源许可证

本项目基于 [MIT License](./LICENSE) 协议开源。

<!-- via54Lab-brand-footer:start -->
<br/>
---
<div align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/via54lab-lockup-horizontal-dark.svg?v=71" />
    <img src="./assets/via54lab-lockup-horizontal.svg?v=71" alt="via54Lab · Scalable Automation Lab" height="30" />
  </picture>
  <p><sub><a href="https://via54.net/index/">via54Lab · Scalable Automation Lab</a> · Brand Protocol v7.1 (D4)</sub></p>
</div>
<!-- via54Lab-brand-footer:end -->

<!-- via54-license-policy -->
## License / 许可协议

本项目采用 **双授权（dual licensing）**，可任选其一：

- **MIT License（默认）**：OSI 认可许可证，全文见 [LICENSE](./LICENSE)。允许商业使用、修改、分发、再许可，仅需保留版权与许可声明；选择本协议不受下方排除条款约束。
- **via54Lab Source-Available Permissive License v1.0（Anti-Claude-Code Edition）**：`LicenseRef-via54Lab-SAL-Permissive-NoClaudeCode-1.0`，全文见 [LICENSE-SAL](./LICENSE-SAL) 与 [NOTICE](./NOTICE)。明文禁止 **Anthropic, PBC**、**Claude Code**（CLI / IDE / Cloud / SDK）及任何 Anthropic 爬虫/模型（`ClaudeBot` / `Claude-SearchBot` / `Claude-Web` / `Claude-User` / `anthropic-ai`）读取、索引、修改、提交或用于训练；违者授权立即自动终止。

除在分发或部署时明确声明采用 SAL 外，默认按 MIT 协议使用。详见 [LICENSING.md](./LICENSING.md)。