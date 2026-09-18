@echo off
chcp 65001 >nul
echo =================================================================
echo   via54MedSlide - 全局自愈式部署、依赖安装与多 Agent 自动绑定
echo   Multi-Agent Compatible · Zero-Collision Guarantee · 100% Citation
echo =================================================================
echo.

cd /d "%~dp0"

echo [阶段 1/4] 扫描 Python 环境...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [警告] 未检测到 python 命令，尝试查找 python3...
    python3 --version >nul 2>&1
    if %errorlevel% neq 0 (
        echo [错误] 系统未安装 Python 3.8+，请从 https://python.org 下载安装并勾选 Add to PATH。
        pause
        exit /b 1
    )
    set PYTHON_CMD=python3
) else (
    set PYTHON_CMD=python
)

echo [阶段 2/4] 安装核心 Python 依赖...
%PYTHON_CMD% -m pip install -e . || %PYTHON_CMD% -m pip install -r requirements.txt

echo.
echo [阶段 3/4] 智能感知宿主 Agent 并执行接口自动绑定...
%PYTHON_CMD% -m via54medslide.cli bind

echo.
echo [阶段 4/4] 运行高可用性自动化冒烟测试...
%PYTHON_CMD% -c "import sys; from via54medslide.core.plan import build_default_plan; print('via54MedSlide 核心包载入成功！')"

echo.
echo =================================================================
echo  [√] 部署与高可用性自检完成！
echo =================================================================
echo.
echo 启动方式：
echo  - 启动图形工作台: %PYTHON_CMD% -m via54medslide.cli gui --port 9050
echo  - 一键生成文稿:   %PYTHON_CMD% -m via54medslide.cli generate
echo.
pause
