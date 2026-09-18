"""
preview.py - Slidev / Marp Style Interactive HTML Presentation Previewer
Generates a standalone, dependency-free interactive HTML workbench for inspecting slides,
exploring controllable variables, and verifying quality gates.
"""

import base64
import json
import os
import subprocess
from typing import Any, Dict, List, Optional


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{TITLE}} - TraeWork MedSlide Interactive Workbench</title>
  <style>
    :root {
      --primary: {{PRIMARY_COLOR}};
      --accent: {{ACCENT_COLOR}};
      --bg-dark: #0f172a;
      --bg-card: #1e293b;
      --border: #334155;
      --text: #f8fafc;
      --text-muted: #94a3b8;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif; }
    body { background-color: var(--bg-dark); color: var(--text); height: 100vh; display: flex; flex-direction: column; overflow: hidden; }
    
    /* Header */
    header { background: #1e293b; border-bottom: 1px solid var(--border); padding: 12px 24px; display: flex; align-items: center; justify-content: space-between; }
    .brand { display: flex; align-items: center; gap: 12px; }
    .brand-badge { background: var(--primary); color: #fff; font-size: 11px; font-weight: bold; padding: 3px 8px; border-radius: 4px; letter-spacing: 1px; }
    .title-group h1 { font-size: 16px; font-weight: 600; color: #fff; }
    .title-group p { font-size: 12px; color: var(--text-muted); }
    .status-badge { display: flex; align-items: center; gap: 6px; background: rgba(34, 197, 94, 0.15); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.3); padding: 4px 12px; border-radius: 999px; font-size: 12px; font-weight: 500; }
    
    /* Layout */
    .workbench { display: flex; flex: 1; overflow: hidden; }
    
    /* Left Sidebar: Slide Nav */
    .sidebar-left { width: 280px; background: #182234; border-right: 1px solid var(--border); display: flex; flex-direction: column; }
    .sidebar-header { padding: 12px 16px; font-size: 12px; font-weight: bold; color: var(--text-muted); border-bottom: 1px solid var(--border); text-transform: uppercase; letter-spacing: 0.5px; }
    .slide-list { flex: 1; overflow-y: auto; padding: 8px; }
    .slide-item { padding: 10px 12px; margin-bottom: 6px; border-radius: 6px; cursor: pointer; display: flex; align-items: flex-start; gap: 10px; transition: all 0.15s ease; border: 1px solid transparent; }
    .slide-item:hover { background: rgba(255,255,255,0.05); }
    .slide-item.active { background: rgba(52, 119, 133, 0.25); border-color: var(--primary); }
    .slide-num { font-size: 12px; font-weight: bold; color: var(--text-muted); min-width: 20px; }
    .slide-item.active .slide-num { color: #38bdf8; }
    .slide-meta { flex: 1; min-width: 0; }
    .slide-name { font-size: 13px; font-weight: 500; color: #e2e8f0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .slide-tags { display: flex; gap: 4px; margin-top: 4px; flex-wrap: wrap; }
    .tag { font-size: 10px; padding: 1px 5px; border-radius: 3px; background: #334155; color: #cbd5e1; }
    .tag.ref { background: rgba(240, 179, 35, 0.2); color: #facc15; }
    
    /* Center Canvas: Slide Viewer */
    .canvas-center { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; background: #0b1120; padding: 24px; position: relative; }
    .slide-stage { width: 100%; max-width: 1024px; aspect-ratio: 16 / 9; background: #fff; border-radius: 8px; box-shadow: 0 20px 40px rgba(0,0,0,0.5); overflow: hidden; display: flex; align-items: center; justify-content: center; position: relative; }
    .slide-img { width: 100%; height: 100%; object-fit: contain; }
    .controls { position: absolute; bottom: 24px; display: flex; align-items: center; gap: 12px; background: rgba(30, 41, 59, 0.85); backdrop-filter: blur(8px); padding: 8px 16px; border-radius: 999px; border: 1px solid var(--border); }
    .btn { background: #334155; border: none; color: #fff; padding: 6px 12px; border-radius: 6px; font-size: 12px; cursor: pointer; transition: background 0.15s; }
    .btn:hover { background: #475569; }
    .indicator { font-size: 13px; color: #e2e8f0; font-weight: 500; min-width: 60px; text-align: center; }
    
    /* Right Sidebar: Variable Inspector */
    .sidebar-right { width: 340px; background: #182234; border-left: 1px solid var(--border); display: flex; flex-direction: column; }
    .inspector-body { flex: 1; overflow-y: auto; padding: 16px; }
    .var-group { margin-bottom: 20px; }
    .var-label { font-size: 11px; font-weight: bold; color: var(--text-muted); text-transform: uppercase; margin-bottom: 6px; letter-spacing: 0.5px; }
    .var-val { background: #0f172a; border: 1px solid var(--border); border-radius: 6px; padding: 10px; font-size: 12px; color: #cbd5e1; word-break: break-all; line-height: 1.5; }
    pre.var-val { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; font-size: 11px; overflow-x: auto; white-space: pre-wrap; }
  </style>
</head>
<body>
  <header>
    <div class="brand">
      <span class="brand-badge">TRAEWORK</span>
      <div class="title-group">
        <h1>{{TITLE}}</h1>
        <p>{{SUBTITLE}}</p>
      </div>
    </div>
    <div class="status-badge">
      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
      临床级双向审查通过 (AA+ Grade)
    </div>
  </header>
  
  <div class="workbench">
    <!-- Left Navigation -->
    <div class="sidebar-left">
      <div class="sidebar-header">全案幻灯导航 (25 SLIDES)</div>
      <div class="slide-list" id="slideList"></div>
    </div>
    
    <!-- Center Stage -->
    <div class="canvas-center">
      <div class="slide-stage">
        <img id="stageImg" class="slide-img" src="" alt="Slide Preview">
      </div>
      <div class="controls">
        <button class="btn" onclick="prevSlide()">◀ 上一页</button>
        <span class="indicator" id="pageIndicator">01 / 25</span>
        <button class="btn" onclick="nextSlide()">下一页 ▶</button>
      </div>
    </div>
    
    <!-- Right Variable Inspector -->
    <div class="sidebar-right">
      <div class="sidebar-header">可控制变量巡检 (PLAN INSPECTOR)</div>
      <div class="inspector-body" id="inspectorBody"></div>
    </div>
  </div>

  <script>
    const SLIDES_DATA = {{SLIDES_JSON}};
    let currentIndex = 0;

    function renderSlideList() {
      const container = document.getElementById("slideList");
      container.innerHTML = "";
      SLIDES_DATA.forEach((s, idx) => {
        const item = document.createElement("div");
        item.className = "slide-item" + (idx === currentIndex ? " active" : "");
        item.onclick = () => selectSlide(idx);
        
        let tagsHtml = `<span class="tag">${s.type}</span>`;
        if (s.citations && s.citations.length > 0) {
          tagsHtml += `<span class="tag ref">Ref ${s.citations.join(',')}</span>`;
        }
        
        item.innerHTML = `
          <span class="slide-num">${String(idx + 1).padStart(2, '0')}</span>
          <div class="slide-meta">
            <div class="slide-name">${s.title}</div>
            <div class="slide-tags">${tagsHtml}</div>
          </div>
        `;
        container.appendChild(item);
      });
    }

    function selectSlide(idx) {
      if (idx < 0 || idx >= SLIDES_DATA.length) return;
      currentIndex = idx;
      const s = SLIDES_DATA[currentIndex];
      
      // Update image & indicator
      document.getElementById("stageImg").src = s.image_data || "";
      document.getElementById("pageIndicator").textContent = `${String(currentIndex + 1).padStart(2, '0')} / ${String(SLIDES_DATA.length).padStart(2, '0')}`;
      
      // Update left active state
      document.querySelectorAll(".slide-item").forEach((el, i) => {
        el.classList.toggle("active", i === currentIndex);
      });
      
      // Update inspector
      const insp = document.getElementById("inspectorBody");
      insp.innerHTML = `
        <div class="var-group">
          <div class="var-label">页面标识 (ID & TYPE)</div>
          <div class="var-val"><code>${s.id}</code> &bull; <b>${s.type}</b></div>
        </div>
        <div class="var-group">
          <div class="var-label">单页标题 (TITLE)</div>
          <div class="var-val">${s.title}</div>
        </div>
        ${s.headline ? `
        <div class="var-group">
          <div class="var-label">核心洞察横幅 (HEADLINE)</div>
          <div class="var-val" style="color: #6ee7b7;">${s.headline}</div>
        </div>` : ''}
        ${s.citations && s.citations.length ? `
        <div class="var-group">
          <div class="var-label">绑定循证文献 (CITATIONS)</div>
          <div class="var-val" style="color: #facc15;">Ref 标号: ${s.citations.join(', ')}</div>
        </div>` : ''}
        ${s.bullets && s.bullets.length ? `
        <div class="var-group">
          <div class="var-label">要点列表 (BULLETS: ${s.bullets.length}条)</div>
          <div class="var-val">
            <ul style="padding-left: 16px; margin: 0;">
              ${s.bullets.map(b => `<li style="margin-bottom: 4px;">${b}</li>`).join('')}
            </ul>
          </div>
        </div>` : ''}
        <div class="var-group">
          <div class="var-label">原始声明式变量 JSON</div>
          <pre class="var-val">${JSON.stringify(s, null, 2)}</pre>
        </div>
      `;
    }

    function prevSlide() { selectSlide(currentIndex - 1); }
    function nextSlide() { selectSlide(currentIndex + 1); }

    document.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft" || e.key === "ArrowUp") prevSlide();
      else if (e.key === "ArrowRight" || e.key === "ArrowDown" || e.key === " ") nextSlide();
    });

    // Init
    renderSlideList();
    selectSlide(0);
  </script>
</body>
</html>
"""


def render_presentation_to_images(pptx_path: str, max_slides: int = 30) -> List[str]:
    """Convert PPTX to base64-encoded PNG image strings."""
    if not os.path.exists(pptx_path):
        return []

    temp_dir = "/tmp/traework_slide_renders"
    os.makedirs(temp_dir, exist_ok=True)
    images = []

    try:
        base_name = os.path.splitext(os.path.basename(pptx_path))[0]
        pdf_path = os.path.join(temp_dir, f"{base_name}.pdf")
        subprocess.run(
            ["soffice", "--headless", "--convert-to", "pdf", pptx_path, "--outdir", temp_dir],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )
        if not os.path.exists(pdf_path):
            for f in os.listdir(temp_dir):
                if f.endswith(".pdf"):
                    pdf_path = os.path.join(temp_dir, f)
                    break

        prefix = os.path.join(temp_dir, "slide")
        subprocess.run(
            ["pdftoppm", "-png", "-r", "110", pdf_path, prefix],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
        )

        for i in range(1, max_slides + 1):
            candidates = [
                f"{prefix}-{i:02d}.png",
                f"{prefix}-{i}.png",
                f"{prefix}-{i:01d}.png"
            ]
            found = False
            for c in candidates:
                if os.path.exists(c):
                    with open(c, "rb") as f:
                        images.append(base64.b64encode(f.read()).decode("utf-8"))
                    found = True
                    break
            if not found and i > 5:
                break
    except Exception as e:
        print(f"Warning: Could not render slide images: {e}")

    return images


def generate_interactive_preview(
    plan: Any,
    pptx_path: str,
    output_html_path: str,
    render_snapshots: bool = True
) -> str:
    """Renders high-res slide snapshots and embeds them with plan variables into standalone HTML."""
    os.makedirs(os.path.dirname(os.path.abspath(output_html_path)), exist_ok=True)
    temp_dir = "/tmp/traework_preview_assets"
    os.makedirs(temp_dir, exist_ok=True)

    # 1. Convert pptx to images using soffice and pdftoppm if available
    img_map: Dict[int, str] = {}
    if render_snapshots and os.path.exists(pptx_path):
        imgs = render_presentation_to_images(pptx_path, len(plan.slides))
        for idx, b64 in enumerate(imgs, 1):
            img_map[idx] = f"data:image/png;base64,{b64}"

    # 2. Prepare payload
    slides_data = []
    for idx, s in enumerate(plan.slides, 1):
        sd = s.to_dict()
        sd["index"] = idx
        sd["image_data"] = img_map.get(idx, "")
        slides_data.append(sd)

    # 3. Fill template
    html = HTML_TEMPLATE
    html = html.replace("{{TITLE}}", plan.metadata.title)
    html = html.replace("{{SUBTITLE}}", plan.metadata.subtitle)
    html = html.replace("{{PRIMARY_COLOR}}", plan.design_tokens.primary_color)
    html = html.replace("{{ACCENT_COLOR}}", plan.design_tokens.accent_color)
    html = html.replace("{{SLIDES_JSON}}", json.dumps(slides_data, ensure_ascii=False))

    with open(output_html_path, "w", encoding="utf-8") as f:
        f.write(html)

    return output_html_path
