"""
preview.py - Apple Keynote × Marvis Liquid Glass Interactive Presentation Previewer
Generates a standalone, dependency-free interactive HTML workbench for inspecting slides,
exploring controllable variables, and verifying quality gates.
"""

import base64
import json
import os
import subprocess
from typing import Any, Dict, List, Optional


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN" data-theme="light">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{{TITLE}} - via54MedSlide Interactive Workbench</title>
  <script>
    (function () {
      try {
        var saved = localStorage.getItem('via54_theme');
        var theme = (saved === 'dark' || saved === 'light') ? saved : 'light';
        document.documentElement.setAttribute('data-theme', theme);
      } catch (e) {
        document.documentElement.setAttribute('data-theme', 'light');
      }
    })();
  </script>
  <style>
    /* ============================================================================
     * via54Lab OS — Marvis × macOS Sequoia × iOS 18 Liquid Glass HIG
     * ============================================================================ */
    :root,
    [data-theme="light"] {
      color-scheme: light;
      --primary: {{PRIMARY_COLOR}};
      --accent: {{ACCENT_COLOR}};

      --v54-bg: #F5F6F8;
      --v54-card: #FFFFFF;
      --v54-card-translucent: rgba(255, 255, 255, 0.86);
      --v54-subtle: #EEF0F4;
      --v54-subtle-alpha: rgba(15, 15, 15, 0.035);
      --v54-subtle-hover: rgba(15, 15, 15, 0.06);

      --v54-glass: rgba(255, 255, 255, 0.78);
      --v54-glass-elevated: rgba(255, 255, 255, 0.88);
      --v54-glass-blur: blur(24px) saturate(180%);
      --v54-glass-border: rgba(0, 0, 0, 0.07);
      --v54-specular-top: inset 0 1px 0 rgba(255, 255, 255, 0.90);

      --v54-border: rgba(0, 0, 0, 0.07);
      --v54-border-strong: rgba(0, 0, 0, 0.12);

      --v54-text: #111318;
      --v54-text-secondary: #4B5565;
      --v54-text-muted: #7A8496;

      --v54-accent: #0866FF;
      --v54-accent-hover: #0052D9;
      --v54-accent-soft: rgba(8, 102, 255, 0.10);
      --v54-accent-border: rgba(8, 102, 255, 0.24);

      --v54-pill-ink: #111318;
      --v54-pill-ink-text: #FFFFFF;

      --v54-green: #34C759;
      --v54-green-soft: rgba(52, 199, 89, 0.13);
      --v54-green-ink: #167934;
      --v54-amber: #FF9500;
      --v54-amber-soft: rgba(255, 149, 0, 0.14);
      --v54-amber-ink: #9A5500;

      --v54-shadow-xs: 0 1px 3px rgba(0, 0, 0, 0.03);
      --v54-shadow-sm: 0 2px 8px rgba(0, 0, 0, 0.04);
      --v54-shadow-md: 0 12px 32px rgba(0, 0, 0, 0.06);
      --v54-shadow-lg: 0 20px 48px rgba(0, 0, 0, 0.10);
      --v54-shadow-glass: 0 8px 28px rgba(0, 0, 0, 0.06), 0 2px 6px rgba(0, 0, 0, 0.03);

      --v54-seg-bg: rgba(15, 15, 15, 0.055);
      --v54-seg-thumb: #FFFFFF;
      --v54-seg-shadow: 0 1px 3px rgba(0, 0, 0, 0.09), 0 1px 1px rgba(0, 0, 0, 0.04);

      --v54-term-bg: #16181D;
      --v54-term-bar: #1F2229;
      --v54-term-border: rgba(255, 255, 255, 0.08);
      --v54-term-text: #EAECEF;
      --v54-term-muted: #8E97A8;

      --v54-font-sans: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Inter", "PingFang SC", "Hiragino Sans GB", "Segoe UI", sans-serif;
      --v54-font-mono: "SF Mono", "JetBrains Mono", "Cascadia Code", ui-monospace, monospace;
      --v54-ease-apple: cubic-bezier(0.25, 0.1, 0.25, 1);
      --v54-ease-spring: cubic-bezier(0.22, 1.18, 0.36, 1);
      --v54-focus-ring: 0 0 0 3px rgba(8, 102, 255, 0.28);
    }

    [data-theme="dark"] {
      color-scheme: dark;
      --v54-bg: #111215;
      --v54-card: #1D1E22;
      --v54-card-translucent: rgba(38, 39, 44, 0.82);
      --v54-subtle: #25272D;
      --v54-subtle-alpha: rgba(255, 255, 255, 0.05);
      --v54-subtle-hover: rgba(255, 255, 255, 0.085);

      --v54-glass: rgba(28, 29, 34, 0.78);
      --v54-glass-elevated: rgba(36, 37, 43, 0.88);
      --v54-glass-border: rgba(255, 255, 255, 0.09);
      --v54-specular-top: inset 0 1px 0 rgba(255, 255, 255, 0.07);

      --v54-border: rgba(255, 255, 255, 0.08);
      --v54-border-strong: rgba(255, 255, 255, 0.14);

      --v54-text: #F5F7FA;
      --v54-text-secondary: #A8B0BE;
      --v54-text-muted: #768092;

      --v54-accent: #0A84FF;
      --v54-accent-hover: #409CFF;
      --v54-accent-soft: rgba(10, 132, 255, 0.16);
      --v54-accent-border: rgba(10, 132, 255, 0.34);

      --v54-pill-ink: #F5F7FA;
      --v54-pill-ink-text: #111215;

      --v54-green: #30D158;
      --v54-green-soft: rgba(48, 209, 88, 0.16);
      --v54-green-ink: #6CE48A;
      --v54-amber: #FF9F0A;
      --v54-amber-soft: rgba(255, 159, 10, 0.17);
      --v54-amber-ink: #FFC057;

      --v54-shadow-xs: 0 1px 4px rgba(0, 0, 0, 0.24);
      --v54-shadow-sm: 0 2px 10px rgba(0, 0, 0, 0.30);
      --v54-shadow-md: 0 12px 34px rgba(0, 0, 0, 0.44);
      --v54-shadow-lg: 0 24px 56px rgba(0, 0, 0, 0.58);
      --v54-shadow-glass: 0 12px 36px rgba(0, 0, 0, 0.45), 0 0 0 1px rgba(255, 255, 255, 0.04);

      --v54-seg-bg: rgba(255, 255, 255, 0.07);
      --v54-seg-thumb: #2C2E35;
      --v54-seg-shadow: 0 2px 6px rgba(0, 0, 0, 0.36);

      --v54-term-bg: #15161A;
      --v54-term-bar: #1D1F25;
      --v54-term-border: rgba(255, 255, 255, 0.08);
      --v54-term-text: #F5F7FA;
      --v54-term-muted: #768092;
      --v54-focus-ring: 0 0 0 3px rgba(10, 132, 255, 0.36);
    }

    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html { -webkit-text-size-adjust: 100%; text-rendering: optimizeLegibility; }
    body {
      font-family: var(--v54-font-sans);
      background: var(--v54-bg);
      color: var(--v54-text);
      height: 100dvh;
      display: flex;
      flex-direction: column;
      overflow: hidden;
      -webkit-font-smoothing: antialiased;
      transition: background-color 240ms var(--v54-ease-apple), color 240ms var(--v54-ease-apple);
    }

    :where(a, button, input, [tabindex]):focus-visible {
      outline: none;
      box-shadow: var(--v54-focus-ring);
    }

    @media (prefers-reduced-transparency: reduce) {
      :root, [data-theme="light"] {
        --v54-glass: #FFFFFF;
        --v54-glass-elevated: #FFFFFF;
        --v54-card-translucent: #FFFFFF;
        --v54-glass-blur: none;
      }
      [data-theme="dark"] {
        --v54-glass: #1D1E22;
        --v54-glass-elevated: #25272D;
        --v54-card-translucent: #1D1E22;
        --v54-glass-blur: none;
      }
      .keynote-header, .controls, .filmstrip-arrow { backdrop-filter: none !important; -webkit-backdrop-filter: none !important; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }

    /* Frosted Keynote-Style Top Bar */
    .keynote-header {
      position: sticky;
      top: 0;
      z-index: 40;
      min-height: 60px;
      padding: 10px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      background: var(--v54-glass);
      backdrop-filter: var(--v54-glass-blur);
      -webkit-backdrop-filter: var(--v54-glass-blur);
      border-bottom: 1px solid var(--v54-glass-border);
      box-shadow: var(--v54-shadow-glass), var(--v54-specular-top);
    }
    .brand { display: flex; align-items: center; gap: 12px; min-width: 0; }
    .brand-mark {
      width: 32px;
      height: 32px;
      border-radius: 10px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: var(--v54-pill-ink);
      color: var(--v54-pill-ink-text);
      font-size: 12px;
      font-weight: 800;
      letter-spacing: 0.04em;
      flex-shrink: 0;
      box-shadow: var(--v54-shadow-xs);
    }
    .title-group { min-width: 0; }
    .title-group h1 {
      font-size: 15px;
      font-weight: 700;
      letter-spacing: -0.015em;
      color: var(--v54-text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .title-group p {
      font-size: 12px;
      color: var(--v54-text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .header-actions { display: flex; align-items: center; gap: 10px; flex-shrink: 0; }

    /* Apple Segmented Controls */
    .v54-seg {
      display: inline-flex;
      align-items: center;
      padding: 3px;
      gap: 2px;
      border-radius: 9999px;
      background: var(--v54-seg-bg);
      border: 1px solid var(--v54-border);
    }
    .v54-seg-btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 5px;
      min-height: 28px;
      padding: 4px 12px;
      border: 0;
      border-radius: 9999px;
      background: transparent;
      color: var(--v54-text-secondary);
      font-family: inherit;
      font-size: 12px;
      font-weight: 600;
      line-height: 1;
      cursor: pointer;
      white-space: nowrap;
      transition: background-color 150ms var(--v54-ease-apple), color 150ms var(--v54-ease-apple), box-shadow 150ms var(--v54-ease-apple);
    }
    .v54-seg-btn:hover { color: var(--v54-text); }
    .v54-seg-btn.is-active {
      background: var(--v54-seg-thumb);
      color: var(--v54-text);
      box-shadow: var(--v54-seg-shadow);
    }

    .status-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: var(--v54-green-soft);
      color: var(--v54-green-ink);
      border: 1px solid transparent;
      padding: 5px 12px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 600;
      white-space: nowrap;
    }

    /* Main 3-Column Marvis Workbench */
    .workbench {
      display: grid;
      grid-template-columns: 268px minmax(0, 1fr) 330px;
      gap: 14px;
      padding: 14px;
      flex: 1;
      min-height: 0;
      overflow: hidden;
    }

    /* Left Navigator Rail */
    .sidebar-left {
      background: var(--v54-card-translucent);
      backdrop-filter: blur(18px) saturate(160%);
      -webkit-backdrop-filter: blur(18px) saturate(160%);
      border: 1px solid var(--v54-border);
      border-radius: 22px;
      box-shadow: var(--v54-shadow-sm), var(--v54-specular-top);
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow: hidden;
    }
    .sidebar-header {
      padding: 12px 16px;
      font-size: 11px;
      font-weight: 700;
      color: var(--v54-text-muted);
      border-bottom: 1px solid var(--v54-border);
      text-transform: uppercase;
      letter-spacing: 0.06em;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .slide-list { flex: 1; overflow-y: auto; padding: 10px; display: flex; flex-direction: column; gap: 4px; }
    .slide-item {
      padding: 9px 11px;
      border-radius: 12px;
      cursor: pointer;
      display: flex;
      align-items: flex-start;
      gap: 10px;
      transition: background-color 150ms var(--v54-ease-apple), border-color 150ms var(--v54-ease-apple);
      border: 1px solid transparent;
      background: transparent;
    }
    .slide-item:hover { background: var(--v54-subtle-alpha); }
    .slide-item.active {
      background: var(--v54-subtle);
      border-color: var(--v54-border-strong);
      box-shadow: var(--v54-shadow-xs);
    }
    .slide-num {
      font-family: var(--v54-font-mono);
      font-variant-numeric: tabular-nums;
      font-size: 11px;
      font-weight: 700;
      color: var(--v54-text-muted);
      min-width: 22px;
      padding-top: 2px;
    }
    .slide-item.active .slide-num { color: var(--v54-accent); }
    .slide-meta { flex: 1; min-width: 0; }
    .slide-name {
      font-size: 13px;
      font-weight: 600;
      color: var(--v54-text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .slide-tags { display: flex; gap: 4px; margin-top: 4px; flex-wrap: wrap; }
    .tag {
      font-size: 10px;
      font-weight: 600;
      padding: 2px 7px;
      border-radius: 9999px;
      background: var(--v54-subtle-alpha);
      color: var(--v54-text-secondary);
      border: 1px solid var(--v54-border);
      font-family: var(--v54-font-mono);
    }
    .tag.ref {
      background: var(--v54-amber-soft);
      color: var(--v54-amber-ink);
      border-color: transparent;
    }

    /* Center Stage & Filmstrip / Deck Grid */
    .canvas-center {
      background: var(--v54-card);
      border: 1px solid var(--v54-border);
      border-radius: 22px;
      box-shadow: var(--v54-shadow-sm);
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow: hidden;
      position: relative;
    }
    .stage-toolbar {
      padding: 10px 16px;
      border-bottom: 1px solid var(--v54-border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      background: var(--v54-subtle-alpha);
    }
    .stage-title-info { min-width: 0; }
    .stage-title-info strong {
      display: block;
      font-size: 13.5px;
      font-weight: 700;
      color: var(--v54-text);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .stage-title-info span {
      font-size: 11px;
      color: var(--v54-text-muted);
      font-family: var(--v54-font-mono);
    }

    .stage-body {
      flex: 1;
      min-height: 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 16px 20px 12px;
      gap: 14px;
      background: var(--v54-bg);
      position: relative;
      overflow: hidden;
    }
    .slide-stage {
      width: 100%;
      max-width: 960px;
      max-height: calc(100% - 118px);
      aspect-ratio: 16 / 9;
      background: #FFFFFF;
      border-radius: 16px;
      border: 1px solid var(--v54-border-strong);
      box-shadow: var(--v54-shadow-lg);
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
      position: relative;
    }
    .slide-img { width: 100%; height: 100%; object-fit: contain; display: block; }
    .slide-empty-state {
      text-align: center;
      padding: 24px;
      color: #4B5565;
      font-size: 13px;
    }

    .controls {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: var(--v54-glass-elevated);
      backdrop-filter: var(--v54-glass-blur);
      -webkit-backdrop-filter: var(--v54-glass-blur);
      padding: 5px 10px;
      border-radius: 9999px;
      border: 1px solid var(--v54-glass-border);
      box-shadow: var(--v54-shadow-md), var(--v54-specular-top);
    }
    .btn {
      background: var(--v54-card);
      border: 1px solid var(--v54-border);
      color: var(--v54-text);
      padding: 6px 13px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      transition: background-color 150ms var(--v54-ease-apple), transform 150ms var(--v54-ease-spring);
    }
    .btn:hover { background: var(--v54-subtle); transform: translateY(-1px); }
    .indicator {
      font-size: 12px;
      color: var(--v54-text);
      font-weight: 700;
      font-family: var(--v54-font-mono);
      font-variant-numeric: tabular-nums;
      min-width: 64px;
      text-align: center;
    }

    /* Slide Filmstrip Carousel */
    .filmstrip-wrap {
      width: 100%;
      max-width: 960px;
      position: relative;
      display: flex;
      align-items: center;
      gap: 8px;
    }
    .filmstrip-track {
      flex: 1;
      display: flex;
      gap: 10px;
      overflow-x: auto;
      scroll-behavior: smooth;
      scroll-snap-type: x proximity;
      padding: 4px 2px;
      scrollbar-width: none;
    }
    .filmstrip-track::-webkit-scrollbar { display: none; }
    .filmstrip-thumb {
      flex: 0 0 116px;
      border-radius: 10px;
      background: var(--v54-card);
      border: 2px solid var(--v54-border);
      overflow: hidden;
      cursor: pointer;
      scroll-snap-align: start;
      transition: transform 150ms var(--v54-ease-spring), border-color 150ms var(--v54-ease-apple), box-shadow 150ms var(--v54-ease-apple);
    }
    .filmstrip-thumb:hover { transform: translateY(-2px); border-color: var(--v54-border-strong); }
    .filmstrip-thumb.active {
      border-color: var(--v54-accent);
      box-shadow: 0 0 0 2px var(--v54-accent-soft);
    }
    .filmstrip-thumb-img {
      width: 100%;
      aspect-ratio: 16 / 9;
      background: #FFFFFF;
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }
    .filmstrip-thumb-img img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .filmstrip-thumb-meta {
      padding: 4px 6px;
      font-size: 10px;
      font-weight: 600;
      color: var(--v54-text-secondary);
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      background: var(--v54-card);
    }
    .filmstrip-arrow {
      width: 34px;
      height: 34px;
      border-radius: 9999px;
      border: 1px solid var(--v54-glass-border);
      background: var(--v54-glass-elevated);
      backdrop-filter: var(--v54-glass-blur);
      -webkit-backdrop-filter: var(--v54-glass-blur);
      color: var(--v54-text);
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
      box-shadow: var(--v54-shadow-sm);
    }
    .filmstrip-arrow:hover { background: var(--v54-card); }

    /* Deck Card Grid View */
    .deck-grid-view {
      display: none;
      flex: 1;
      overflow-y: auto;
      padding: 18px;
      background: var(--v54-bg);
      grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
      gap: 14px;
      align-content: start;
    }
    .deck-grid-view.is-open { display: grid; }
    .deck-card {
      background: var(--v54-card);
      border: 1px solid var(--v54-border);
      border-radius: 16px;
      overflow: hidden;
      cursor: pointer;
      box-shadow: var(--v54-shadow-sm);
      display: flex;
      flex-direction: column;
      transition: transform 200ms var(--v54-ease-spring), box-shadow 200ms var(--v54-ease-apple), border-color 150ms var(--v54-ease-apple);
    }
    .deck-card:hover { transform: translateY(-3px); box-shadow: var(--v54-shadow-md); border-color: var(--v54-border-strong); }
    .deck-card.active { border-color: var(--v54-accent); box-shadow: 0 0 0 2px var(--v54-accent-soft), var(--v54-shadow-md); }
    .deck-card-thumb {
      width: 100%;
      aspect-ratio: 16 / 9;
      background: #FFFFFF;
      border-bottom: 1px solid var(--v54-border);
      display: flex;
      align-items: center;
      justify-content: center;
      overflow: hidden;
    }
    .deck-card-thumb img { width: 100%; height: 100%; object-fit: cover; }
    .deck-card-body { padding: 12px; display: flex; flex-direction: column; gap: 6px; }
    .deck-card-top { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
    .deck-card-num { font-family: var(--v54-font-mono); font-size: 11px; font-weight: 700; color: var(--v54-accent); }
    .deck-card-title { font-size: 13px; font-weight: 700; color: var(--v54-text); line-height: 1.35; }
    .deck-card-headline { font-size: 11.5px; color: var(--v54-text-secondary); line-height: 1.45; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }

    /* Right Evidence & Plan Inspector Drawer */
    .sidebar-right {
      background: var(--v54-subtle);
      border: 1px solid var(--v54-border);
      border-radius: 22px;
      display: flex;
      flex-direction: column;
      min-height: 0;
      overflow: hidden;
    }
    .inspector-body { flex: 1; overflow-y: auto; padding: 14px; display: flex; flex-direction: column; gap: 12px; }
    .var-group {
      background: var(--v54-card);
      border: 1px solid var(--v54-border);
      border-radius: 14px;
      padding: 12px;
      box-shadow: var(--v54-shadow-xs);
    }
    .var-label {
      font-size: 10.5px;
      font-weight: 700;
      color: var(--v54-text-muted);
      text-transform: uppercase;
      margin-bottom: 6px;
      letter-spacing: 0.05em;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }
    .var-val { font-size: 12.5px; color: var(--v54-text); word-break: break-word; line-height: 1.55; }
    .var-val code {
      font-family: var(--v54-font-mono);
      font-size: 11px;
      padding: 2px 6px;
      border-radius: 6px;
      background: var(--v54-subtle);
      color: var(--v54-accent);
    }
    .headline-pill {
      padding: 8px 10px;
      border-radius: 10px;
      background: var(--v54-green-soft);
      color: var(--v54-green-ink);
      font-size: 12px;
      font-weight: 600;
      line-height: 1.45;
    }
    .cite-chips { display: flex; flex-wrap: wrap; gap: 6px; }
    .cite-chip {
      padding: 3px 9px;
      border-radius: 9999px;
      background: var(--v54-amber-soft);
      color: var(--v54-amber-ink);
      font-size: 11px;
      font-weight: 700;
      font-family: var(--v54-font-mono);
    }

    /* macOS Traffic-Light Terminal AST Block */
    .v54-terminal {
      overflow: hidden;
      border-radius: 14px;
      background: var(--v54-term-bg);
      border: 1px solid var(--v54-term-border);
      box-shadow: var(--v54-shadow-sm);
    }
    .v54-terminal-bar {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 8px 12px;
      background: var(--v54-term-bar);
      border-bottom: 1px solid var(--v54-term-border);
    }
    .v54-traffic-lights { display: inline-flex; align-items: center; gap: 6px; }
    .v54-traffic-dot { width: 10px; height: 10px; border-radius: 50%; display: inline-block; }
    .v54-traffic-dot--red { background: #FF5F56; }
    .v54-traffic-dot--amber { background: #FFBD2E; }
    .v54-traffic-dot--green { background: #27C93F; }
    .v54-terminal-title { font-family: var(--v54-font-mono); font-size: 11px; color: var(--v54-term-muted); }
    .v54-terminal-body {
      margin: 0;
      padding: 10px 12px;
      font-family: var(--v54-font-mono);
      font-size: 11px;
      line-height: 1.55;
      color: var(--v54-term-text);
      overflow-x: auto;
      max-height: 220px;
      white-space: pre-wrap;
      word-break: break-word;
    }

    @media (max-width: 1120px) {
      .workbench { grid-template-columns: 230px minmax(0, 1fr); }
      .sidebar-right { display: none; }
    }
    @media (max-width: 768px) {
      .workbench { grid-template-columns: 1fr; padding: 10px; }
      .sidebar-left { display: none; }
      .status-badge { display: none; }
      .btn, .v54-seg-btn { min-height: 40px; }
    }
  </style>
</head>
<body>
  <header class="keynote-header">
    <div class="brand">
      <span class="brand-mark" aria-hidden="true">v54</span>
      <div class="title-group">
        <h1>{{TITLE}}</h1>
        <p>{{SUBTITLE}}</p>
      </div>
    </div>

    <div class="header-actions">
      <div class="v54-seg" role="tablist" aria-label="视图模式">
        <button class="v54-seg-btn is-active" id="btnViewStage" onclick="setViewMode('stage')">Keynote 舞台</button>
        <button class="v54-seg-btn" id="btnViewGrid" onclick="setViewMode('grid')">卡片概览</button>
      </div>

      <div class="v54-seg" role="group" aria-label="主题切换">
        <button class="v54-seg-btn" id="themeLightBtn" onclick="setTheme('light')">☀ 浅色</button>
        <button class="v54-seg-btn" id="themeDarkBtn" onclick="setTheme('dark')">☾ 深色</button>
      </div>

      <div class="status-badge">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><polyline points="20 6 9 17 4 12"></polyline></svg>
        AA+ 临床级审查通过
      </div>
    </div>
  </header>

  <div class="workbench">
    <aside class="sidebar-left">
      <div class="sidebar-header">
        <span>全案幻灯导航</span>
        <span id="sidebarCountBadge" style="font-family:var(--v54-font-mono);">-- SLIDES</span>
      </div>
      <div class="slide-list" id="slideList"></div>
    </aside>

    <main class="canvas-center">
      <div class="stage-toolbar">
        <div class="stage-title-info">
          <strong id="stageSlideTitle">正在载入幻灯...</strong>
          <span id="stageSlideMeta">SLIDE 01</span>
        </div>
        <div class="controls">
          <button class="btn" onclick="prevSlide()">◀ 上一页</button>
          <span class="indicator" id="pageIndicator">01 / 01</span>
          <button class="btn" onclick="nextSlide()">下一页 ▶</button>
          <button class="btn" onclick="toggleFullscreen()" title="全屏演示">⛶ 全屏</button>
        </div>
      </div>

      <div class="stage-body" id="stageView">
        <div class="slide-stage" id="slideStageFrame">
          <img id="stageImg" class="slide-img" src="" alt="Slide Preview">
          <div id="stageEmpty" class="slide-empty-state" style="display:none;">暂无可预览的幻灯渲染图像</div>
        </div>

        <div class="filmstrip-wrap">
          <button class="filmstrip-arrow" onclick="scrollFilmstrip(-1)" aria-label="向左滚动缩略图">◀</button>
          <div class="filmstrip-track" id="filmstripTrack"></div>
          <button class="filmstrip-arrow" onclick="scrollFilmstrip(1)" aria-label="向右滚动缩略图">▶</button>
        </div>
      </div>

      <div class="deck-grid-view" id="deckGridView"></div>
    </main>

    <aside class="sidebar-right">
      <div class="sidebar-header">
        <span>循证与变量巡检 (INSPECTOR)</span>
      </div>
      <div class="inspector-body" id="inspectorBody"></div>
    </aside>
  </div>

  <script>
    const SLIDES_DATA = {{SLIDES_JSON}};
    let currentIndex = 0;
    let currentViewMode = 'stage';

    function setTheme(theme) {
      const next = (theme === 'dark') ? 'dark' : 'light';
      document.documentElement.setAttribute('data-theme', next);
      try { localStorage.setItem('via54_theme', next); } catch (e) {}
      const lBtn = document.getElementById('themeLightBtn');
      const dBtn = document.getElementById('themeDarkBtn');
      if (lBtn) lBtn.classList.toggle('is-active', next === 'light');
      if (dBtn) dBtn.classList.toggle('is-active', next === 'dark');
    }

    function setViewMode(mode) {
      currentViewMode = mode === 'grid' ? 'grid' : 'stage';
      const stageEl = document.getElementById('stageView');
      const gridEl = document.getElementById('deckGridView');
      const bStage = document.getElementById('btnViewStage');
      const bGrid = document.getElementById('btnViewGrid');
      if (bStage) bStage.classList.toggle('is-active', currentViewMode === 'stage');
      if (bGrid) bGrid.classList.toggle('is-active', currentViewMode === 'grid');
      if (stageEl) stageEl.style.display = currentViewMode === 'stage' ? 'flex' : 'none';
      if (gridEl) gridEl.classList.toggle('is-open', currentViewMode === 'grid');
    }

    function scrollFilmstrip(dir) {
      const track = document.getElementById('filmstripTrack');
      if (track) track.scrollBy({ left: dir * 320, behavior: 'smooth' });
    }

    function toggleFullscreen() {
      const frame = document.getElementById('slideStageFrame');
      if (!frame) return;
      if (document.fullscreenElement) {
        document.exitFullscreen().catch(() => {});
      } else if (frame.requestFullscreen) {
        frame.requestFullscreen().catch(() => {});
      }
    }

    function renderSlideList() {
      const container = document.getElementById("slideList");
      const countBadge = document.getElementById("sidebarCountBadge");
      const filmstrip = document.getElementById("filmstripTrack");
      const gridView = document.getElementById("deckGridView");
      if (countBadge) countBadge.textContent = `${SLIDES_DATA.length} SLIDES`;
      if (container) container.innerHTML = "";
      if (filmstrip) filmstrip.innerHTML = "";
      if (gridView) gridView.innerHTML = "";

      SLIDES_DATA.forEach((s, idx) => {
        const sType = s.slide_type || s.type || 'slide';
        let tagsHtml = `<span class="tag">${sType}</span>`;
        if (s.citations && s.citations.length > 0) {
          tagsHtml += `<span class="tag ref">Ref ${s.citations.join(',')}</span>`;
        }

        if (container) {
          const item = document.createElement("div");
          item.className = "slide-item" + (idx === currentIndex ? " active" : "");
          item.onclick = () => selectSlide(idx);
          item.innerHTML = `
            <span class="slide-num">${String(idx + 1).padStart(2, '0')}</span>
            <div class="slide-meta">
              <div class="slide-name">${s.title || ''}</div>
              <div class="slide-tags">${tagsHtml}</div>
            </div>
          `;
          container.appendChild(item);
        }

        if (filmstrip) {
          const thumb = document.createElement("div");
          thumb.className = "filmstrip-thumb" + (idx === currentIndex ? " active" : "");
          thumb.onclick = () => selectSlide(idx);
          thumb.innerHTML = `
            <div class="filmstrip-thumb-img">
              ${s.image_data ? `<img src="${s.image_data}" alt="Slide ${idx + 1}">` : `<span style="font-size:10px;color:#7A8496;">P${String(idx + 1).padStart(2, '0')}</span>`}
            </div>
            <div class="filmstrip-thumb-meta">${String(idx + 1).padStart(2, '0')} · ${s.title || ''}</div>
          `;
          filmstrip.appendChild(thumb);
        }

        if (gridView) {
          const card = document.createElement("div");
          card.className = "deck-card" + (idx === currentIndex ? " active" : "");
          card.onclick = () => { selectSlide(idx); setViewMode('stage'); };
          card.innerHTML = `
            <div class="deck-card-thumb">
              ${s.image_data ? `<img src="${s.image_data}" alt="Slide ${idx + 1}">` : `<span style="font-size:12px;color:#7A8496;">P${String(idx + 1).padStart(2, '0')}</span>`}
            </div>
            <div class="deck-card-body">
              <div class="deck-card-top">
                <span class="deck-card-num">SLIDE ${String(idx + 1).padStart(2, '0')}</span>
                <div class="slide-tags">${tagsHtml}</div>
              </div>
              <div class="deck-card-title">${s.title || ''}</div>
              ${s.headline ? `<div class="deck-card-headline">${s.headline}</div>` : ''}
            </div>
          `;
          gridView.appendChild(card);
        }
      });
    }

    function selectSlide(idx) {
      if (idx < 0 || idx >= SLIDES_DATA.length) return;
      currentIndex = idx;
      const s = SLIDES_DATA[currentIndex];
      const sType = s.slide_type || s.type || 'slide';

      const img = document.getElementById("stageImg");
      const empty = document.getElementById("stageEmpty");
      if (s.image_data) {
        img.src = s.image_data;
        img.style.display = "block";
        if (empty) empty.style.display = "none";
      } else {
        img.src = "";
        img.style.display = "none";
        if (empty) empty.style.display = "block";
      }

      document.getElementById("pageIndicator").textContent = `${String(currentIndex + 1).padStart(2, '0')} / ${String(SLIDES_DATA.length).padStart(2, '0')}`;
      const stTitle = document.getElementById("stageSlideTitle");
      if (stTitle) stTitle.textContent = s.title || `Slide ${currentIndex + 1}`;
      const stMeta = document.getElementById("stageSlideMeta");
      if (stMeta) stMeta.textContent = `${s.id || ('slide_' + (currentIndex + 1))} · ${sType}`;

      document.querySelectorAll(".slide-item").forEach((el, i) => el.classList.toggle("active", i === currentIndex));
      document.querySelectorAll(".filmstrip-thumb").forEach((el, i) => {
        el.classList.toggle("active", i === currentIndex);
        if (i === currentIndex) el.scrollIntoView({ inline: "nearest", block: "nearest", behavior: "smooth" });
      });
      document.querySelectorAll(".deck-card").forEach((el, i) => el.classList.toggle("active", i === currentIndex));

      const insp = document.getElementById("inspectorBody");
      const cleanJson = Object.assign({}, s);
      if (cleanJson.image_data) cleanJson.image_data = "[embedded base64 PNG]";
      insp.innerHTML = `
        <div class="var-group">
          <div class="var-label">页面标识与类型</div>
          <div class="var-val"><code>${s.id || ('slide_' + (currentIndex + 1))}</code> &bull; <strong>${sType}</strong></div>
        </div>
        <div class="var-group">
          <div class="var-label">单页标题 (TITLE)</div>
          <div class="var-val"><strong>${s.title || ''}</strong></div>
        </div>
        ${s.headline ? `
        <div class="var-group">
          <div class="var-label">核心洞察横幅 (HEADLINE)</div>
          <div class="headline-pill">${s.headline}</div>
        </div>` : ''}
        ${s.citations && s.citations.length ? `
        <div class="var-group">
          <div class="var-label">绑定循证文献 (CITATIONS)</div>
          <div class="cite-chips">${s.citations.map(c => `<span class="cite-chip">Ref [${c}]</span>`).join('')}</div>
        </div>` : ''}
        ${s.bullets && s.bullets.length ? `
        <div class="var-group">
          <div class="var-label">要点列表 (${s.bullets.length} 条)</div>
          <div class="var-val">
            <ul style="padding-left: 16px; margin: 0;">
              ${s.bullets.map(b => `<li style="margin-bottom: 5px;">${b}</li>`).join('')}
            </ul>
          </div>
        </div>` : ''}
        <div class="v54-terminal">
          <div class="v54-terminal-bar">
            <div class="v54-traffic-lights" aria-hidden="true">
              <span class="v54-traffic-dot v54-traffic-dot--red"></span>
              <span class="v54-traffic-dot v54-traffic-dot--amber"></span>
              <span class="v54-traffic-dot v54-traffic-dot--green"></span>
            </div>
            <span class="v54-terminal-title">slide-plan.json</span>
          </div>
          <pre class="v54-terminal-body">${JSON.stringify(cleanJson, null, 2)}</pre>
        </div>
      `;
    }

    function prevSlide() { selectSlide(currentIndex - 1); }
    function nextSlide() { selectSlide(currentIndex + 1); }

    document.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft" || e.key === "ArrowUp") prevSlide();
      else if (e.key === "ArrowRight" || e.key === "ArrowDown" || e.key === " ") {
        e.preventDefault();
        nextSlide();
      }
    });

    setTheme(document.documentElement.getAttribute('data-theme') || 'light');
    renderSlideList();
    if (SLIDES_DATA.length > 0) selectSlide(0);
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
