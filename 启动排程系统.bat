@echo off

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python环境，请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

REM 检查并安装依赖包
echo 正在检查并安装依赖包...
pip install -r requirements.txt

REM 运行排产系统
echo 正在启动风电法兰瓶颈设备智能排程系统...
python wind_farm_flange_scheduler.py

REM 等待用户按键后退出
echo 程序已完成运行
pause