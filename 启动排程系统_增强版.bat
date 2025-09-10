@echo off

REM 增强版启动脚本 - 显示详细错误信息并保持窗口打开

REM 设置命令窗口编码为UTF-8以正确显示中文
chcp 65001 >nul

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

REM 运行排产系统并显示详细错误信息
echo 正在启动风电法兰瓶颈设备智能排程系统...
echo 请注意：如果程序出现错误，窗口将保持打开以便您查看错误信息
echo.

REM 使用python -i参数运行，这样即使程序崩溃也会进入交互模式，保持窗口打开
python -i wind_farm_flange_scheduler.py

REM 如果上面的命令意外退出，这里也会暂停
if %errorlevel% neq 0 (
    echo.
    echo 程序执行过程中出现错误，请查看上方的错误信息
    echo 如果错误信息显示缺少某个模块，请运行: pip install 模块名
    echo 如果错误信息显示语法错误，请联系技术支持
)

REM 等待用户按键后退出
echo.
echo 程序已完成运行
pause