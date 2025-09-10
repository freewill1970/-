import pandas as pd
from datetime import datetime, timedelta
from wind_farm_flange_scheduler import WindFarmFlangeScheduler

"""
风电法兰排程系统演示程序

本程序展示如何：
1. 创建自定义产品和订单数据
2. 运行排产系统
3. 分析排产结果
4. 进行设备能力验证和时间冲突检查
"""

# 定义颜色输出
class Color:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    ENDC = '\033[0m'

# 确保中文显示正常
import matplotlib
matplotlib.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

# 演示1: 使用自定义产品和订单数据
print(f"\n{Color.BLUE}===== 演示1: 使用自定义产品和订单数据 ====={Color.ENDC}")

def demo_custom_data():
    # 创建排产器实例
    scheduler = WindFarmFlangeScheduler()
    
    # 定义自定义产品数据
    custom_products = [
        {'model': 'FLANGE-A1', 'diameter': 7.5, 'customer': '风能科技', 'processes': ['rough_lathe', 'drill'],
         'standard_time': {'8m_lathe': 10.0, '9m_lathe': 9.5, '11m_lathe': 9.0, 'drill': 4.0}},
        {'model': 'FLANGE-B1', 'diameter': 8.5, 'customer': '绿色能源', 'processes': ['rough_lathe', 'drill'],
         'standard_time': {'8m_lathe': None, '9m_lathe': 12.0, '11m_lathe': 11.5, 'drill': 5.0}},
        {'model': 'FLANGE-C1', 'diameter': 10.0, 'customer': '风电装备', 'processes': ['rough_lathe', 'drill'],
         'standard_time': {'8m_lathe': None, '9m_lathe': None, '11m_lathe': 15.0, 'drill': 6.0}},
    ]
    
    # 加载产品数据
    scheduler.load_products(custom_products)
    print(f"已加载 {len(custom_products)} 个自定义产品")
    
    # 定义自定义订单数据
    today = datetime.now()
    custom_orders = [
        {
            'order_id': 'ORD-WF-001',
            'customer': '风能科技',
            'batches': [
                {
                    'batch_id': 'BATCH-WF-001-01',
                    'product_model': 'FLANGE-A1',
                    'quantity': 2,
                    'delivery_date': (today + timedelta(days=10)).strftime('%Y-%m-%d'),
                    'customer': '风能科技'
                },
                {
                    'batch_id': 'BATCH-WF-001-02',
                    'product_model': 'FLANGE-B1',
                    'quantity': 1,
                    'delivery_date': (today + timedelta(days=15)).strftime('%Y-%m-%d'),
                    'customer': '风能科技'
                }
            ],
            'order_date': today.strftime('%Y-%m-%d')
        },
        {
            'order_id': 'ORD-GE-001',
            'customer': '绿色能源',
            'batches': [
                {
                    'batch_id': 'BATCH-GE-001-01',
                    'product_model': 'FLANGE-B1',
                    'quantity': 3,
                    'delivery_date': (today + timedelta(days=20)).strftime('%Y-%m-%d'),
                    'customer': '绿色能源'
                }
            ],
            'order_date': today.strftime('%Y-%m-%d')
        },
        {
            'order_id': 'ORD-WE-001',
            'customer': '风电装备',
            'batches': [
                {
                    'batch_id': 'BATCH-WE-001-01',
                    'product_model': 'FLANGE-C1',
                    'quantity': 2,
                    'delivery_date': (today + timedelta(days=25)).strftime('%Y-%m-%d'),
                    'customer': '风电装备'
                }
            ],
            'order_date': today.strftime('%Y-%m-%d')
        }
    ]
    
    # 加载订单数据
    scheduler.load_orders(custom_orders)
    print(f"已加载 {len(custom_orders)} 个自定义订单，共 {len(scheduler.batches)} 个批次")
    
    # 运行排产求解
    print("开始排产计算...")
    success = scheduler.solve()
    
    if success:
        print(f"{Color.GREEN}排产成功！{Color.ENDC}")
        
        # 分析排产结果
        print(f"\n{Color.YELLOW}排产结果分析:{Color.ENDC}")
        scheduler.analyze_schedule()
        
        # 生成自定义名称的甘特图
        gantt_file = 'custom_schedule_gantt.png'
        scheduler.generate_gantt_chart(output_file=gantt_file)
        
        # 导出排产结果
        csv_file = 'custom_production_schedule.csv'
        scheduler.export_schedule(output_file=csv_file)
        
        # 显示部分排产结果
        print(f"\n{Color.YELLOW}部分排产结果预览:{Color.ENDC}")
        if scheduler.schedule_result is not None:
            # 选择关键列进行显示
            preview_columns = ['order_id', 'batch_id', 'product_model', 'machine_name', 'start_time', 'end_time', 'delay_days']
            print(scheduler.schedule_result[preview_columns].head(10).to_string(index=False))
    else:
        print(f"{Color.RED}排产失败，无法找到可行解{Color.ENDC}")
    
    return scheduler

# 演示2: 设备能力验证和时间冲突检查
print(f"\n{Color.BLUE}===== 演示2: 设备能力验证和时间冲突检查 ====={Color.ENDC}")

def demo_machine_validation(scheduler):
    # 测试设备能力验证功能
    print(f"\n{Color.YELLOW}设备能力验证测试:{Color.ENDC}")
    
    # 测试案例1: 8米立车加工7.5米法兰 - 应该可行
    product_model = 'FLANGE-A1'  # 直径7.5米
    machine_id = 'LATHE-001'  # 8米立车
    result = scheduler.check_machine_capacity(product_model, machine_id)
    print(f"8米立车({machine_id})加工7.5米法兰({product_model}): {Color.GREEN if result else Color.RED}{result}{Color.ENDC}")
    
    # 测试案例2: 8米立车加工8.5米法兰 - 应该不可行
    product_model = 'FLANGE-B1'  # 直径8.5米
    machine_id = 'LATHE-001'  # 8米立车
    result = scheduler.check_machine_capacity(product_model, machine_id)
    print(f"8米立车({machine_id})加工8.5米法兰({product_model}): {Color.GREEN if result else Color.RED}{result}{Color.ENDC}")
    
    # 测试案例3: 9米立车加工8.5米法兰 - 应该可行
    product_model = 'FLANGE-B1'  # 直径8.5米
    machine_id = 'LATHE-004'  # 9米立车
    result = scheduler.check_machine_capacity(product_model, machine_id)
    print(f"9米立车({machine_id})加工8.5米法兰({product_model}): {Color.GREEN if result else Color.RED}{result}{Color.ENDC}")
    
    # 测试案例4: 11米立车加工10米法兰 - 应该可行
    product_model = 'FLANGE-C1'  # 直径10米
    machine_id = 'LATHE-006'  # 11米立车
    result = scheduler.check_machine_capacity(product_model, machine_id)
    print(f"11米立车({machine_id})加工10米法兰({product_model}): {Color.GREEN if result else Color.RED}{result}{Color.ENDC}")
    
    # 测试时间冲突检查功能
    if scheduler.schedule_result is not None:
        print(f"\n{Color.YELLOW}设备时间冲突检查测试:{Color.ENDC}")
        
        # 获取一个已排产的设备和时间段
        first_task = scheduler.schedule_result.iloc[0]
        machine_id = first_task['machine_id']
        existing_start = first_task['start_time']
        existing_end = first_task['end_time']
        
        # 测试在已排产时间内添加新任务 - 应该冲突
        result = scheduler.get_machine_availability(machine_id, existing_start, existing_end)
        print(f"在已排产时间({existing_start} - {existing_end})安排新任务: {Color.GREEN if result else Color.RED}{result}{Color.ENDC}")
        
        # 测试在已排产时间之前添加新任务 - 应该不冲突
        # 计算前一天的时间
        existing_dt = datetime.strptime(existing_start, '%Y-%m-%d %H:%M')
        new_start = (existing_dt - timedelta(days=1)).strftime('%Y-%m-%d %H:%M')
        new_end = (existing_dt - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M')
        
        result = scheduler.get_machine_availability(machine_id, new_start, new_end)
        print(f"在已排产时间之前({new_start} - {new_end})安排新任务: {Color.GREEN if result else Color.RED}{result}{Color.ENDC}")
    
# 演示3: 修改设备状态和工作时间
print(f"\n{Color.BLUE}===== 演示3: 修改设备状态和工作时间 ====={Color.ENDC}")

def demo_modify_settings():
    # 创建新的排产器实例
    scheduler = WindFarmFlangeScheduler()
    
    # 修改设备状态
    print(f"\n{Color.YELLOW}修改设备状态示例:{Color.ENDC}")
    print("将一台8米立车设置为维修中...")
    scheduler.machines['lathe'][0]['status'] = 'maintenance'  # 将第一台8米立车设为维修中
    
    # 打印修改后的设备状态
    for machine in scheduler.machines['lathe']:
        status_color = Color.GREEN if machine['status'] == 'available' else Color.RED
        print(f"{machine['name']} - 状态: {status_color}{machine['status']}{Color.ENDC}")
    
    # 修改工作时间参数
    print(f"\n{Color.YELLOW}修改工作时间参数示例:{Color.ENDC}")
    print(f"当前工作时间设置: 每天{int(scheduler.shifts_per_day)}班，每班{scheduler.shift_hours}小时，每天共{scheduler.hours_per_day}小时")
    
    scheduler.shift_hours = 8  # 改为每班8小时
    scheduler.shifts_per_day = 1  # 改为每天1班
    scheduler.hours_per_day = scheduler.shift_hours * scheduler.shifts_per_day
    
    print(f"修改后工作时间设置: 每天{int(scheduler.shifts_per_day)}班，每班{scheduler.shift_hours}小时，每天共{scheduler.hours_per_day}小时")
    
    return scheduler

# 主演示流程
if __name__ == '__main__':
    print(f"{Color.BLUE}=== 风电法兰瓶颈设备智能排程系统演示 ==={Color.ENDC}")
    
    # 运行演示1: 自定义数据排产
    scheduler = demo_custom_data()
    
    # 运行演示2: 设备能力验证
    if scheduler.schedule_result is not None:
        demo_machine_validation(scheduler)
    else:
        print(f"{Color.YELLOW}警告: 由于排产未成功，跳过设备能力验证演示{Color.ENDC}")
    
    # 运行演示3: 修改设备状态和工作时间
    demo_modify_settings()
    
    print(f"\n{Color.GREEN}所有演示已完成！{Color.ENDC}")
    print(f"{Color.BLUE}=========================================={Color.ENDC}")