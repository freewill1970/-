print("开始测试排程系统基本功能...")

# 显示Python版本信息
import sys
print(f"Python版本: {sys.version}")

# 测试导入必要的模块
try:
    print("\n=== 测试导入必要的模块 ===")
    
    # 测试导入PuLP（优化库）
    try:
        import pulp
        print("✓ PuLP模块导入成功！")
    except ImportError:
        print("✗ 错误: 未找到PuLP模块。请运行 'pip install pulp' 安装")
    
    # 测试导入pandas（数据处理库）
    try:
        import pandas as pd
        print("✓ pandas模块导入成功！")
    except ImportError:
        print("✗ 错误: 未找到pandas模块。请运行 'pip install pandas' 安装")
    
    # 测试导入matplotlib（绘图库）
    try:
        import matplotlib.pyplot as plt
        print("✓ matplotlib模块导入成功！")
        # 设置中文显示
        plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
        print("  - 中文显示设置完成")
    except ImportError:
        print("✗ 错误: 未找到matplotlib模块。请运行 'pip install matplotlib' 安装")
    
    # 测试导入numpy（数值计算库）
    try:
        import numpy as np
        print("✓ numpy模块导入成功！")
    except ImportError:
        print("✗ 错误: 未找到numpy模块。请运行 'pip install numpy' 安装")
        
except Exception as e:
    print(f"导入模块过程中出现未知错误: {e}")

# 测试优化求解功能
try:
    print("\n=== 测试优化求解功能 ===")
    
    # 创建一个简单的优化问题
    prob = pulp.LpProblem("SimpleTest", pulp.LpMinimize)
    x = pulp.LpVariable("x", lowBound=0)
    y = pulp.LpVariable("y", lowBound=0)
    
    # 添加目标函数和约束条件
    prob += 2*x + 3*y  # 目标函数
    prob += x + y >= 4  # 约束条件1
    prob += x + 2*y >= 5  # 约束条件2
    
    # 求解问题
    status = prob.solve()
    
    # 打印求解结果
    print(f"优化求解状态: {pulp.LpStatus[status]}")
    print(f"最优解: x = {pulp.value(x)}, y = {pulp.value(y)}")
    print(f"目标函数值: {pulp.value(prob.objective)}")
    print("✓ 优化求解功能测试成功！")
    
except Exception as e:
    print(f"✗ 优化求解功能测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试数据处理功能
try:
    print("\n=== 测试数据处理功能 ===")
    
    # 创建测试数据
    data = {
        '设备': ['8米立车1', '8米立车2', '9米立车1'],
        '利用率': [85.5, 78.2, 90.1],
        '加工时间(小时)': [120, 105, 130]
    }
    
    # 创建DataFrame
    df = pd.DataFrame(data)
    print("创建的测试数据:")
    print(df)
    
    # 简单的数据统计
    avg_utilization = df['利用率'].mean()
    print(f"平均设备利用率: {avg_utilization:.2f}%")
    
    print("✓ 数据处理功能测试成功！")
    
except Exception as e:
    print(f"✗ 数据处理功能测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试绘图功能
try:
    print("\n=== 测试绘图功能 ===")
    
    # 创建简单的图表数据
    machines = ['8米立车1', '8米立车2', '9米立车1', '9米立车2', '11米立车']
    utilization = [85, 78, 90, 82, 88]
    
    # 创建图表
    plt.figure(figsize=(10, 6))
    plt.bar(machines, utilization, color=['blue', 'green', 'red', 'purple', 'orange'])
    plt.title('设备利用率统计')
    plt.xlabel('设备名称')
    plt.ylabel('利用率(%)')
    plt.grid(True, linestyle='--', alpha=0.7)
    
    # 保存图表
    plt.tight_layout()
    plt.savefig('test_chart.png')
    print("✓ 图表创建成功，已保存为 'test_chart.png'")
    
except Exception as e:
    print(f"✗ 绘图功能测试失败: {e}")
    import traceback
    traceback.print_exc()

# 测试基本的排程系统导入
try:
    print("\n=== 测试导入排程系统主模块 ===")
    
    # 尝试导入排程系统主模块
    try:
        from wind_farm_flange_scheduler import WindFarmFlangeScheduler
        print("✓ 排程系统主模块导入成功！")
        
        # 创建一个简单的排程器实例
        scheduler = WindFarmFlangeScheduler()
        print("✓ 排程器实例创建成功！")
        
        # 显示设备信息
        print(f"系统中配置的设备数量: {len(scheduler.all_machines)}")
        print("设备列表:")
        for machine in scheduler.all_machines[:5]:  # 只显示前5台设备
            print(f"  - {machine['name']} ({machine['id']}) - 状态: {machine['status']}")
            
except ImportError:
        print("✗ 错误: 未找到排程系统主模块。请确保 'wind_farm_flange_scheduler.py' 文件存在且没有语法错误")
    
except Exception as e:
    print(f"导入排程系统模块过程中出现未知错误: {e}")
    import traceback
    traceback.print_exc()

# 总结测试结果
print("\n=== 测试总结 ===")
print("请查看以上测试结果，找出可能导致闪退的问题。")
print("如果所有测试都通过，说明系统核心功能正常，可以尝试运行主程序。")
print("如果有测试失败，请根据错误信息进行修复，然后再尝试运行主程序。")
print("\n详细的故障排查步骤，请参考 '故障排查指南.txt' 文件。")
print("建议使用 '启动排程系统_增强版.bat' 运行主程序，以便查看详细的错误信息。")

# 保持窗口打开
input("\n按Enter键退出测试...")