@echo off

:: 智能软件研发协作系统启动脚本

echo 正在启动智能软件研发协作系统...
echo ================================

:: 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: Python未安装，请先安装Python 3.10+
    pause
    exit /b 1
)

:: 检查虚拟环境是否存在
if not exist "venv" (
    echo 创建虚拟环境...
    python -m venv venv
)

:: 激活虚拟环境
echo 激活虚拟环境...
call venv\Scripts\activate.bat

:: 安装依赖
echo 安装依赖...
pip install -r requirements.txt

:: 启动应用
echo 启动应用...
streamlit run app.py

pause
