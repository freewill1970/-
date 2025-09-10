@echo off
chcp 65001 >nul

rem 设置UTF-8编码
set PYTHONIOENCODING=utf-8

rem 检查Python环境
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误: 未找到Python环境！请先安装Python。
    echo 建议安装Python 3.8或更高版本。
    pause
    exit /b 1
)

rem 显示Python版本信息
python --version

rem 运行简化版排程系统
python minimal_scheduler.py

rem 检查程序退出代码
if %errorlevel% neq 0 (
    echo. 
    echo 警告: 程序退出时有错误，错误代码: %errorlevel%
    echo 如果程序仍然闪退，请查看上面显示的错误信息。
    echo 常见问题解决方案：
    echo 1. 确保已安装所有依赖: pip install -r requirements.txt
    echo 2. 关闭其他占用内存的程序
    echo 3. 这个简化版本只包含最基本的功能，应该能解决复杂版本的闪退问题。
    pause
    exit /b %errorlevel%
)

rem 程序正常结束
echo.
echo 简化版排程系统已成功运行！
echo 生成的文件：
echo - minimal_production_schedule.csv (排产结果)
echo - minimal_schedule_gantt.png (甘特图)
pause