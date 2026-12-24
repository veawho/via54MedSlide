<!-- via54Lab-brand-header:start -->
<div align="center">
  <img src="./assets/via54-icon-128.png?v=62" alt="via54MedSlide" width="64" height="64" />
  <br/>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/via54lab-mark-dark.svg?v=71" />
    <img src="./assets/via54lab-mark.svg?v=71" alt="54" height="36" />
  </picture>
  <p><strong>via54MedSlide</strong></p>
</div>
<!-- via54Lab-brand-header:end -->

<div align="center">

# via54MedSlide

> **🌐 Language**: [🇨🇳 简体中文](./README.md) | [🇺🇸 English](#) (Current)

**Production-Grade Universal Evidence-Based Medical Presentation & Layout Engine**
*Multi-Agent Compatible · Zero-Collision Physical Guarantee · 100% Citation Coverage · Web GUI Studio*

</div>

---

## Overview

`via54MedSlide` is an evidence-based clinical presentation compiler and layout system designed for medical congresses, clinical training, and academic reviews. It features:

- **5 Algorithmic Subsystems**: Pure Python Flexbox tree engine, Knuth-Plass DP typesetter with hanging punctuation, layout constraint solver with $\ge 0.12"$ safety margins, AABB bounding-box collision linter, and SlideIR hot-patch engine.
- **Medical Quality Gates**: Full 25-slide canonical deck structure, 100% verified citation coverage across 36 landmark papers, native PowerPoint XML superscripts (`baseline="30000"`), and zero duplicate figures.
- **Interactive Web GUI Studio**: Port 9050 studio supporting global screenshot pasting (`Cmd+V` / `Ctrl+V`), image drag-and-drop, aspect ratio analysis, and automatic archetype layout matching.

---

## Dual Release Strategy

1. **Version 1 (`release/traework-native`, Tag `v1.0.0-traework`)**:
   - Tailored specifically for the Trae / TraeWork IDE ecosystem.
2. **Version 2 (`master` / `release/agent-agnostic`, Tag `v2.0.0-universal`)**:
   - Universal, decoupled multi-agent edition. Dynamically binds to whatever agent is hosting it (Google Antigravity, Claude-Code, OpenAI Codex, WorkBuddy, CodeBuddy, Hermes-Agent, OpenClaw, etc.).

---

## One-Click Auto-Healing Setup

Self-scanning, dependency auto-installation, typography fontconfig mapping, agent binding, and smoke test:

```bash
git clone https://github.com/veawho/via54MedSlide.git
cd via54MedSlide
chmod +x setup.sh
./setup.sh
```

On Windows, double-click `setup.bat`.

---

## CLI Usage

- Launch Web GUI: `python3 -m via54medslide.cli gui --port 9050`
- Generate canonical deck: `python3 -m via54medslide.cli generate`
- Run AABB collision audit: `python3 -m via54medslide.cli audit <pptx_file>`
- Interactive wizard: `python3 -m via54medslide.cli wizard`
- System doctor & auto-healing: `python3 -m via54medslide.cli doctor --heal`
- Auto-bind agent: `python3 -m via54medslide.cli bind`

---

## License

MIT License.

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
