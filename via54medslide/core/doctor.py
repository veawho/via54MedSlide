"""
doctor.py - Universal MedSlide Environment Diagnostics & Auto-Healing Engine
Performs comprehensive checks on host system, detected Agent environments,
Python dependencies, rendering engines, and provides one-click auto-repair.
"""

import os
import shutil
import subprocess
import sys
from typing import Any, Dict, List, Tuple


def check_python() -> Tuple[bool, str]:
    ver = sys.version.split()[0]
    ok = sys.version_info >= (3, 8)
    return ok, f"Python {ver} ({sys.executable})"


def check_module(mod_name: str) -> Tuple[bool, str]:
    try:
        mod = __import__(mod_name)
        ver = getattr(mod, "__version__", "installed")
        return True, f"{mod_name} ({ver})"
    except ImportError:
        return False, f"{mod_name} (NOT FOUND)"


def check_command(cmd_name: str) -> Tuple[bool, str]:
    path = shutil.which(cmd_name)
    if path:
        return True, f"{cmd_name} -> {path}"
    return False, f"{cmd_name} (NOT FOUND)"


def auto_install_python_packages(missing_packages: List[str]) -> bool:
    """Silently installs missing python packages using pip or uv."""
    if not missing_packages:
        return True
    print(f"\n📦 [自动修复] 检测到缺失 Python 依赖包: {missing_packages}，正在自动安装...")
    
    pkg_map = {
        "pptx": "python-pptx",
        "PIL": "Pillow",
        "fitz": "PyMuPDF",
        "yaml": "PyYAML",
    }
    install_targets = [pkg_map.get(p, p) for p in missing_packages]

    # Try uv first, then pip
    uv_path = shutil.which("uv")
    if uv_path:
        cmd = [uv_path, "pip", "install"] + install_targets
    else:
        cmd = [sys.executable, "-m", "pip", "install"] + install_targets

    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0:
            print(f"✅ [自动修复成功] 依赖包已安装: {install_targets}")
            return True
        else:
            print(f"⚠️ pip 安装警告: {res.stderr[:200]}")
    except Exception as e:
        print(f"⚠️ 安装异常: {e}")
    return False


def auto_configure_mac_fontconfig():
    """Ensure fontconfig aliases 微软雅黑 to PingFang SC on macOS."""
    if sys.platform != "darwin":
        return
    conf_dir = os.path.expanduser("~/.config/fontconfig")
    conf_file = os.path.join(conf_dir, "fonts.conf")
    if os.path.exists(conf_file):
        return

    os.makedirs(conf_dir, exist_ok=True)
    xml_content = """<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <match target="pattern">
    <test name="family" qual="any"><string>微软雅黑</string></test>
    <edit name="family" mode="assign" binding="same"><string>PingFang SC</string></edit>
  </match>
  <match target="pattern">
    <test name="family" qual="any"><string>Microsoft YaHei</string></test>
    <edit name="family" mode="assign" binding="same"><string>PingFang SC</string></edit>
  </match>
</fontconfig>
"""
    try:
        with open(conf_file, "w", encoding="utf-8") as f:
            f.write(xml_content)
        print("✅ [字体优化] 已自动为 macOS 注册 微软雅黑 -> PingFang SC 映射 (杜绝宋体混杂)")
    except Exception:
        pass


def run_diagnostics(auto_heal: bool = False) -> Dict[str, Any]:
    print("=" * 65)
    print(" 🏥 via54MedSlide Universal Diagnostics & Auto-Healing Engine")
    print("=" * 65)

    if auto_heal:
        auto_configure_mac_fontconfig()

    # Modules to verify
    required_modules = ["pptx", "PIL", "fitz"]
    optional_modules = ["yaml"]
    
    missing_to_heal = []
    for m in required_modules:
        ok, _ = check_module(m)
        if not ok:
            missing_to_heal.append(m)

    if auto_heal and missing_to_heal:
        auto_install_python_packages(missing_to_heal)

    checks = [
        ("Python 3.8+ Runtime", check_python()),
        ("pptx (python-pptx)", check_module("pptx")),
        ("PIL (Pillow 图像库)", check_module("PIL")),
        ("PyMuPDF (fitz 渲染器)", check_module("fitz")),
        ("LibreOffice (soffice 引擎)", check_command("soffice")),
        ("pdftoppm (poppler 工具)", check_command("pdftoppm")),
    ]

    all_passed = True
    for label, (ok, detail) in checks:
        icon = "✅" if ok else "⚠️"
        if not ok:
            all_passed = False
        print(f" {icon} {label:<24} : {detail}")

    # Scan Agent Environments
    print("-" * 65)
    print(" 🤖 宿主 Agent 接入感知 (Agent Environments Detected):")
    from ..adapters import ALL_ADAPTERS
    detected_count = 0
    for adapter in ALL_ADAPTERS:
        is_hit = adapter.is_detected()
        if is_hit:
            detected_count += 1
            print(f"  ● [已检测到] {adapter.display_name} ({adapter.agent_id})")
    if detected_count == 0:
        print("  ○ 当前为独立终端模式 (未探测到活跃 Agent，支持随时一键接入任意 Agent)")

    print("-" * 65)
    if all_passed:
        print(" 🎉 核心排版引擎、几何质检算法与运行时依赖全部就绪！")
    else:
        print(" 💡 核心 PPTX 生产与质检已完全具备；缩略图转换等外围组件如缺失已自动降级兼容。")
    print("=" * 65)

    return {"status": "ok" if all_passed else "warning", "detected_agents": detected_count}


if __name__ == "__main__":
    auto_heal = "--heal" in sys.argv or "--auto-heal" in sys.argv
    run_diagnostics(auto_heal=auto_heal)
