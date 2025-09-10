import pulp
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import sys
import traceback

# 设置中文显示
plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]

class MinimalFlangeScheduler:
    def __init__(self):
        # 初始化最简化的设备配置
        self.initialize_machines()
        self.products = {}
        self.orders = {}
        self.batches = {}
        self.schedule_result = None
        
        # 工作时间参数
        self.shift_hours = 10
        self.shifts_per_day = 2
        self.hours_per_day = self.shift_hours * self.shifts_per_day
        
        print("最小化排程系统初始化完成")
    
    def initialize_machines(self):
        # 简化的设备配置
        self.machines = {
            'lathe': [
                {'id': 'LATHE-006', 'type': '11m_lathe', 'max_diameter': 11.0, 'name': '11米立车', 'status': 'available'},
            ],
            'drill': [
                {'id': 'DRILL-001', 'name': '数控钻床1', 'status': 'available'}
            ]
        }
        
        self.all_machines = []
        for machine_type, machines in self.machines.items():
            self.all_machines.extend(machines)
        
        print(f"已初始化 {len(self.all_machines)} 台设备")
    
    def load_sample_data(self):
        # 加载最简单的示例数据
        print("正在加载简化的示例数据...")
        
        # 产品数据
        self.products = {
            'FLANGE-SMALL': {
                'model': 'FLANGE-SMALL', 
                'diameter': 7.5, 
                'customer': '测试客户', 
                'processes': ['rough_lathe', 'drill'],
                'standard_time': {'8m_lathe': 10.0, '9m_lathe': 9.5, '11m_lathe': 9.0, 'drill': 4.0}
            }
        }
        
        # 订单数据
        today = datetime.now()
        self.orders = {
            'TEST-ORDER-001': {
                'order_id': 'TEST-ORDER-001',
                'customer': '测试客户',
                'batches': [
                    {
                        'batch_id': 'TEST-BATCH-001',
                        'product_model': 'FLANGE-SMALL',
                        'quantity': 1,
                        'delivery_date': (today + timedelta(days=5)).strftime('%Y-%m-%d'),
                        'customer': '测试客户',
                        'order_id': 'TEST-ORDER-001'
                    }
                ],
                'order_date': today.strftime('%Y-%m-%d')
            }
        }
        
        # 批次数据
        self.batches = {
            'TEST-BATCH-001': {
                'batch_id': 'TEST-BATCH-001',
                'product_model': 'FLANGE-SMALL',
                'quantity': 1,
                'delivery_date': (today + timedelta(days=5)).strftime('%Y-%m-%d'),
                'customer': '测试客户',
                'order_id': 'TEST-ORDER-001'
            }
        }
        
        print(f"已加载 {len(self.orders)} 个订单，{len(self.batches)} 个批次")
    
    def solve(self):
        try:
            print("开始简化版排产计算...")
            
            # 创建问题
            prob = pulp.LpProblem("MinimalScheduling", pulp.LpMinimize)
            
            # 准备任务数据
            all_tasks = []
            for batch_id, batch in self.batches.items():
                product_model = batch['product_model']
                product = self.products[product_model]
                
                for process_type in product['processes']:
                    # 简化版只使用11米立车和第一台钻床
                    if process_type == 'rough_lathe':
                        machine = self.machines['lathe'][0]
                    else:
                        machine = self.machines['drill'][0]
                    
                    # 计算加工时间
                    if process_type == 'rough_lathe':
                        process_time = product['standard_time'][machine['type']] * batch['quantity']
                    else:
                        process_time = product['standard_time']['drill'] * batch['quantity']
                    
                    all_tasks.append({
                        'batch_id': batch_id,
                        'product_model': product_model,
                        'process_type': process_type,
                        'machine': machine,
                        'process_time': process_time,
                        'delivery_date': batch['delivery_date'],
                        'customer': batch['customer'],
                        'order_id': batch['order_id']
                    })
            
            print(f"共生成 {len(all_tasks)} 个任务")
            
            # 创建变量 - 简化版只考虑开始时间
            start_time_vars = {}
            for task_idx, task in enumerate(all_tasks):
                start_time_vars[task_idx] = pulp.LpVariable(f'StartTime_{task_idx}', lowBound=0)
            
            # 添加目标函数 - 最小化总完成时间
            objective = pulp.LpAffineExpression()
            for task_idx, task in enumerate(all_tasks):
                # 完成时间 = 开始时间 + 加工时间
                objective += start_time_vars[task_idx] + task['process_time']
            
            prob.setObjective(objective)
            
            # 添加约束条件
            # 1. 工序顺序约束
            for i in range(len(all_tasks) - 1):
                prob += start_time_vars[i] + all_tasks[i]['process_time'] <= start_time_vars[i+1]
            
            # 2. 交货期约束
            for task_idx, task in enumerate(all_tasks):
                delivery_date = datetime.strptime(task['delivery_date'], '%Y-%m-%d')
                delivery_days = (delivery_date - datetime.now()).days
                delivery_hours = delivery_days * self.hours_per_day
                
                prob += start_time_vars[task_idx] + task['process_time'] <= delivery_hours
            
            print("约束条件添加完成，开始求解...")
            
            # 求解
            prob.solve(pulp.PULP_CBC_CMD(msg=True))
            
            # 检查求解状态
            if pulp.LpStatus[prob.status] != 'Optimal':
                print(f"警告: 求解状态为 {pulp.LpStatus[prob.status]}")
                return False
            
            # 生成排产结果
            print("求解成功，生成排产结果...")
            schedule = []
            for task_idx, task in enumerate(all_tasks):
                start_hours = pulp.value(start_time_vars[task_idx])
                end_hours = start_hours + task['process_time']
                
                # 转换为日期时间
                start_days = int(start_hours // self.hours_per_day)
                start_day_hours = start_hours % self.hours_per_day
                
                end_days = int(end_hours // self.hours_per_day)
                end_day_hours = end_hours % self.hours_per_day
                
                start_date = datetime.now() + timedelta(days=start_days)
                end_date = datetime.now() + timedelta(days=end_days)
                
                start_time_str = f"{start_date.strftime('%Y-%m-%d')} {int(start_day_hours)}:00"
                end_time_str = f"{end_date.strftime('%Y-%m-%d')} {int(end_day_hours)}:00"
                
                # 检查延迟
                delivery_date = datetime.strptime(task['delivery_date'], '%Y-%m-%d')
                end_datetime = datetime.strptime(end_time_str, '%Y-%m-%d %H:%M')
                delay_days = max(0, (end_datetime - delivery_date).total_seconds() / (24 * 3600))
                
                schedule.append({
                    'order_id': task['order_id'],
                    'batch_id': task['batch_id'],
                    'product_model': task['product_model'],
                    'process_type': task['process_type'],
                    'customer': task['customer'],
                    'machine_id': task['machine']['id'],
                    'machine_name': task['machine']['name'],
                    'start_time': start_time_str,
                    'end_time': end_time_str,
                    'process_time': task['process_time'],
                    'delivery_date': task['delivery_date'],
                    'delay_days': delay_days
                })
            
            self.schedule_result = pd.DataFrame(schedule)
            print("排产结果生成完成")
            return True
            
        except Exception as e:
            print(f"排产过程中发生错误: {e}")
            traceback.print_exc()
            return False
    
    def generate_gantt_chart(self):
        try:
            if self.schedule_result is None:
                print("错误: 没有排产结果")
                return False
            
            print("生成简化版甘特图...")
            df = self.schedule_result.copy()
            df['start_datetime'] = pd.to_datetime(df['start_time'])
            df['end_datetime'] = pd.to_datetime(df['end_time'])
            
            fig, ax = plt.subplots(figsize=(10, 6))
            
            machines = df['machine_name'].unique()
            machine_y_pos = {machine: i for i, machine in enumerate(machines)}
            
            for _, row in df.iterrows():
                y_pos = machine_y_pos[row['machine_name']]
                ax.barh(y_pos,
                       (row['end_datetime'] - row['start_datetime']).total_seconds() / 3600,
                       left=row['start_datetime'].timestamp() / 3600 / 24,
                       height=0.6, align='center', color='blue')
                
                ax.text(row['start_datetime'].timestamp() / 3600 / 24 + 
                       (row['end_datetime'] - row['start_datetime']).total_seconds() / 3600 / 2,
                       y_pos, row['batch_id'], ha='center', va='center')
            
            ax.set_yticks(list(machine_y_pos.values()))
            ax.set_yticklabels(list(machine_y_pos.keys()))
            ax.set_xlabel('时间')
            ax.set_ylabel('设备')
            ax.set_title('简化版排产甘特图')
            
            plt.tight_layout()
            plt.savefig('minimal_schedule_gantt.png')
            print("甘特图已保存为 minimal_schedule_gantt.png")
            return True
            
        except Exception as e:
            print(f"生成甘特图时发生错误: {e}")
            traceback.print_exc()
            return False
    
    def export_schedule(self):
        try:
            if self.schedule_result is None:
                print("错误: 没有排产结果")
                return False
            
            print("导出排产结果...")
            export_df = self.schedule_result.rename(columns={
                'order_id': '订单ID',
                'batch_id': '批次ID',
                'product_model': '产品型号',
                'process_type': '工序类型',
                'customer': '客户',
                'machine_id': '设备ID',
                'machine_name': '设备名称',
                'start_time': '开始时间',
                'end_time': '结束时间',
                'process_time': '加工工时(小时)',
                'delivery_date': '交货期',
                'delay_days': '延迟天数'
            })
            
            export_df.to_csv('minimal_production_schedule.csv', index=False, encoding='utf-8-sig')
            print("排产结果已导出为 minimal_production_schedule.csv")
            return True
            
        except Exception as e:
            print(f"导出排产结果时发生错误: {e}")
            traceback.print_exc()
            return False
    
    def print_results(self):
        if self.schedule_result is None:
            print("没有排产结果可以显示")
            return
        
        print("\n===== 排产结果摘要 =====")
        print(self.schedule_result.to_string(index=False))
        
        # 统计信息
        delayed_tasks = self.schedule_result[self.schedule_result['delay_days'] > 0]
        print(f"\n排产统计:")
        print(f"总任务数: {len(self.schedule_result)}")
        print(f"延迟任务数: {len(delayed_tasks)}")

# 主函数
def main():
    try:
        print("===== 最小化风电法兰排程系统 =====")
        print("这个版本经过高度简化，用于解决闪退问题")
        
        # 创建排程器实例
        scheduler = MinimalFlangeScheduler()
        
        # 加载示例数据
        scheduler.load_sample_data()
        
        # 运行排产
        success = scheduler.solve()
        
        if success:
            print("\n排产成功！")
            
            # 打印结果
            scheduler.print_results()
            
            # 生成甘特图
            scheduler.generate_gantt_chart()
            
            # 导出结果
            scheduler.export_schedule()
        else:
            print("\n排产失败，请查看错误信息")
            
        print("\n最小化排程系统运行完成")
        
    except Exception as e:
        print(f"程序运行时发生严重错误: {e}")
        traceback.print_exc()
    
    # 保持窗口打开
    input("\n按Enter键退出...")

if __name__ == '__main__':
    main()