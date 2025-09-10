@echo off

REM 设置命令窗口编码为UTF-8以正确显示中文
chcp 65001 >nul

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误: 未找到Python环境，请先安装Python 3.8或更高版本
    pause
    exit /b 1
)

REM 运行系统测试脚本
echo 正在运行排程系统功能测试...
echo 这个测试将检查系统的基本功能是否正常工作
echo 包括模块导入、优化求解、数据处理和绘图功能
echo.

python test_simple.py

REM 等待用户按键后退出
echo.
echo 测试已完成，请查看测试结果
pause