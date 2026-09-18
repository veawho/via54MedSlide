---
name: via54medslide
description: 生产级循证医学/学术幻灯片生成引擎 (via54MedSlide)。支持大纲自动重构、文献角标 100% 覆盖、Knuth-Plass 微折行避头尾、Flexbox 弹性盒排版与 AABB 视网膜几何防遮挡质检。
---

# via54MedSlide 智能体技能调用指南

当用户提出以下需求时，应自动激活此技能：
1. 制作、生成、修改医学、学术或科研幻灯片 (PPTX)；
2. 依据临床大纲、文献资料进行演示文稿全案排版；
3. 对生成的 PPTX 执行视网膜级几何重叠与物理越界质检 (algo-lint)；
4. 启动本地交互式 Web GUI 工作台进行逐页微调或参考图排版匹配。

## 常用指令
- 启动图形化工作台: `python3 -m via54medslide.cli gui --port 9050`
- 极速端到端生成演示文稿: `python3 -m via54medslide.cli generate`
- 视网膜几何质检与文献合规审查: `python3 -m via54medslide.cli audit <pptx_file>`
- 交互式分步生成向导: `python3 -m via54medslide.cli wizard`
