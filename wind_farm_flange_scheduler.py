import pulp
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
import random
import os
from typing import List, Dict, Tuple, Any

class WindFarmFlangeScheduler:
    def __init__(self):
        # 初始化瓶颈设备配置（大型立车和数控钻床）
        self.initialize_machines()
        
        # 初始化工作时间参数
        self.shift_hours = 10  # 每班工作小时数
        self.shifts_per_day = 2  # 每天工作班次
        self.hours_per_day = self.shift_hours * self.shifts_per_day  # 每天工作小时数
        
        # 初始化数据存储
        self.products = {}
        self.orders = {}
        self.batches = {}
        self.schedule_result = None
        
        # 确保中文显示正常
        plt.rcParams["font.family"] = ["SimHei", "WenQuanYi Micro Hei", "Heiti TC"]
        
    def initialize_machines(self):
        """初始化瓶颈设备配置"""
        # 定义大型立车配置 - 3台8米、2台9米、1台11米
        self.machines = {
            'lathe': [
                {'id': 'LATHE-001', 'type': '8m_lathe', 'max_diameter': 8.0, 'name': '8米立车1', 'status': 'available'},
                {'id': 'LATHE-002', 'type': '8m_lathe', 'max_diameter': 8.0, 'name': '8米立车2', 'status': 'available'},
                {'id': 'LATHE-003', 'type': '8m_lathe', 'max_diameter': 8.0, 'name': '8米立车3', 'status': 'available'},
                {'id': 'LATHE-004', 'type': '9m_lathe', 'max_diameter': 9.0, 'name': '9米立车1', 'status': 'available'},
                {'id': 'LATHE-005', 'type': '9m_lathe', 'max_diameter': 9.0, 'name': '9米立车2', 'status': 'available'},
                {'id': 'LATHE-006', 'type': '11m_lathe', 'max_diameter': 11.0, 'name': '11米立车', 'status': 'available'}
            ],
            # 定义数控钻床配置
            'drill': [
                {'id': 'DRILL-001', 'name': '数控钻床1', 'status': 'available'},
                {'id': 'DRILL-002', 'name': '数控钻床2', 'status': 'available'}
            ]
        }
        
        # 合并所有设备到一个列表，便于管理
        self.all_machines = []
        for machine_type, machines in self.machines.items():
            self.all_machines.extend(machines)
    
    def load_products(self, products_data: List[Dict]):
        """加载产品信息库"""
        for product in products_data:
            self.products[product['model']] = product
    
    def load_orders(self, orders_data: List[Dict]):
        """加载订单信息"""
        for order in orders_data:
            self.orders[order['order_id']] = order
            # 处理批次信息
            for batch in order.get('batches', []):
                self.batches[batch['batch_id']] = batch
                batch['order_id'] = order['order_id']
    
    def generate_sample_data(self, num_orders=5):
        """生成示例数据"""
        # 生成示例产品数据
        sample_products = [
            {'model': 'FLANGE-A', 'diameter': 7.5, 'customer': '客户A', 'processes': ['rough_lathe', 'drill'],
             'standard_time': {'8m_lathe': 10.0, '9m_lathe': 9.5, '11m_lathe': 9.0, 'drill': 4.0}},
            {'model': 'FLANGE-B', 'diameter': 8.5, 'customer': '客户B', 'processes': ['rough_lathe', 'drill'],
             'standard_time': {'8m_lathe': None, '9m_lathe': 12.0, '11m_lathe': 11.5, 'drill': 5.0}},
            {'model': 'FLANGE-C', 'diameter': 10.0, 'customer': '客户C', 'processes': ['rough_lathe', 'drill'],
             'standard_time': {'8m_lathe': None, '9m_lathe': None, '11m_lathe': 15.0, 'drill': 6.0}},
            {'model': 'FLANGE-D', 'diameter': 7.8, 'customer': '客户A', 'processes': ['rough_lathe', 'drill'],
             'standard_time': {'8m_lathe': 10.5, '9m_lathe': 10.0, '11m_lathe': 9.5, 'drill': 4.5}},
            {'model': 'FLANGE-E', 'diameter': 9.2, 'customer': '客户D', 'processes': ['rough_lathe', 'drill'],
             'standard_time': {'8m_lathe': None, '9m_lathe': None, '11m_lathe': 14.0, 'drill': 5.5}}
        ]
        
        self.load_products(sample_products)
        
        # 生成示例订单数据
        orders_data = []
        for i in range(1, num_orders + 1):
            order_id = f'ORD-{str(i).zfill(3)}'
            customer = random.choice(['客户A', '客户B', '客户C', '客户D', '客户E'])
            
            # 每个订单有2-4个批次
            num_batches = random.randint(2, 4)
            batches = []
            
            for j in range(1, num_batches + 1):
                batch_id = f'BATCH-{order_id}-{str(j).zfill(2)}'
                product_model = random.choice(list(self.products.keys()))
                product = self.products[product_model]
                
                # 批次数量和交货期
                quantity = random.randint(1, 3)
                # 交货期在3-30天内
                delivery_days = random.randint(3, 30)
                delivery_date = datetime.now() + timedelta(days=delivery_days)
                
                batches.append({
                    'batch_id': batch_id,
                    'product_model': product_model,
                    'quantity': quantity,
                    'delivery_date': delivery_date.strftime('%Y-%m-%d'),
                    'customer': customer
                })
            
            orders_data.append({
                'order_id': order_id,
                'customer': customer,
                'batches': batches,
                'order_date': datetime.now().strftime('%Y-%m-%d')
            })
        
        self.load_orders(orders_data)
        return orders_data
    
    def find_suitable_machines(self, product_model: str, process_type: str) -> List[Dict]:
        """根据产品和工艺类型查找合适的设备"""
        product = self.products[product_model]
        suitable_machines = []
        
        if process_type in ['rough_lathe', 'finish_lathe']:
            # 对于立车工序，需要考虑直径匹配
            for machine in self.machines['lathe']:
                if machine['status'] == 'available' and product['diameter'] <= machine['max_diameter']:
                    # 检查该产品在该设备上是否有标准工时
                    if product['standard_time'].get(machine['type']) is not None:
                        suitable_machines.append(machine)
        elif process_type == 'drill':
            # 对于钻孔工序，所有可用的钻床都可以
            suitable_machines = [m for m in self.machines['drill'] if m['status'] == 'available']
        
        return suitable_machines
    
    def solve(self):
        """求解排产优化问题"""
        # 创建问题实例
        prob = pulp.LpProblem("WindFarmFlangeScheduling", pulp.LpMinimize)
        
        # 准备所有任务数据
        all_tasks = []
        for batch_id, batch in self.batches.items():
            product_model = batch['product_model']
            product = self.products[product_model]
            quantity = batch['quantity']
            
            # 每个批次的每个工艺都是一个任务
            for process_type in product['processes']:
                suitable_machines = self.find_suitable_machines(product_model, process_type)
                if not suitable_machines:
                    print(f"警告: 批次 {batch_id} 的 {process_type} 工序没有合适的设备")
                    continue
                
                # 计算该工艺的加工时间
                if process_type in ['rough_lathe', 'finish_lathe']:
                    # 为不同设备类型存储不同的加工时间
                    machine_times = {}
                    for machine in suitable_machines:
                        machine_type = machine['type']
                        machine_times[machine['id']] = product['standard_time'][machine_type] * quantity
                else:
                    # 钻孔工序时间相同
                    drill_time = product['standard_time']['drill'] * quantity
                    machine_times = {machine['id']: drill_time for machine in suitable_machines}
                
                all_tasks.append({
                    'batch_id': batch_id,
                    'product_model': product_model,
                    'process_type': process_type,
                    'suitable_machines': suitable_machines,
                    'machine_times': machine_times,
                    'delivery_date': batch['delivery_date'],
                    'customer': batch['customer'],
                    'order_id': batch['order_id']
                })
        
        # 为每个任务分配索引
        task_indices = {task_info['batch_id'] + '-' + task_info['process_type']: idx for idx, task_info in enumerate(all_tasks)}
        
        # 创建变量
        # 1. 开始时间变量
        start_time_vars = {}  # (task_idx) -> 开始时间
        # 2. 设备分配变量
        machine_assign_vars = {}  # (task_idx, machine_id) -> 0/1 变量
        # 3. 顺序变量（用于处理设备上的任务顺序）
        sequence_vars = {}  # (task_i_idx, task_j_idx, machine_id) -> 0/1 变量，表示任务i在任务j之前在该设备上加工
        
        # 初始化变量
        for task_idx, task_info in enumerate(all_tasks):
            # 开始时间变量
            start_time_vars[task_idx] = pulp.LpVariable(f'StartTime_{task_idx}', lowBound=0)
            
            # 设备分配变量
            for machine in task_info['suitable_machines']:
                var_name = f'MachineAssign_{task_idx}_{machine["id"]}'
                machine_assign_vars[(task_idx, machine["id"])] = pulp.LpVariable(var_name, cat='Binary')
            
            # 顺序变量
            for other_task_idx, other_task_info in enumerate(all_tasks):
                if task_idx != other_task_idx:
                    # 找出两个任务共同可用的设备
                    common_machines = set([m['id'] for m in task_info['suitable_machines']]) & set([m['id'] for m in other_task_info['suitable_machines']])
                    for machine_id in common_machines:
                        var_name = f'Sequence_{task_idx}_{other_task_idx}_{machine_id}'
                        sequence_vars[(task_idx, other_task_idx, machine_id)] = pulp.LpVariable(var_name, cat='Binary')
        
        # 设置目标函数: 最小化总延迟时间 + 最大化设备利用率
        objective = pulp.LpAffineExpression()
        
        # 1. 延迟时间惩罚
        for task_idx, task_info in enumerate(all_tasks):
            delivery_date = datetime.strptime(task_info['delivery_date'], '%Y-%m-%d')
            delivery_days = (delivery_date - datetime.now()).days
            # 转换为小时
            delivery_hours = delivery_days * self.hours_per_day
            
            # 创建延迟变量
            delay_var = pulp.LpVariable(f'Delay_{task_idx}', lowBound=0)
            prob += (start_time_vars[task_idx] + sum(
                machine_assign_vars.get((task_idx, machine['id']), 0) * task_info['machine_times'][machine['id']]
                for machine in task_info['suitable_machines']
            ) - delivery_hours) <= delay_var
            
            # 紧急订单权重更高
            urgency_weight = 1.0
            if delivery_days <= 7:  # 一周内交货的订单更紧急
                urgency_weight = 3.0
            elif delivery_days <= 14:  # 两周内交货的订单次紧急
                urgency_weight = 2.0
            
            objective += urgency_weight * delay_var
        
        # 2. 设备利用率优化 - 尽量减少空闲时间
        # 这个部分比较复杂，这里简化处理
        
        prob.setObjective(objective)
        
        # 添加约束条件
        # 1. 每个任务只能分配给一台设备
        for task_idx, task_info in enumerate(all_tasks):
            machine_vars = [machine_assign_vars.get((task_idx, machine['id']), 0) for machine in task_info['suitable_machines']]
            prob += sum(machine_vars) == 1, f'OneMachinePerTask_{task_idx}'
        
        # 2. 工序顺序约束 - 同一批次的不同工序必须按顺序执行
        for batch_id, batch in self.batches.items():
            product_model = batch['product_model']
            product = self.products[product_model]
            
            for i in range(len(product['processes']) - 1):
                current_process = product['processes'][i]
                next_process = product['processes'][i + 1]
                
                current_task_key = f'{batch_id}-{current_process}'
                next_task_key = f'{batch_id}-{next_process}'
                
                if current_task_key in task_indices and next_task_key in task_indices:
                    current_task_idx = task_indices[current_task_key]
                    next_task_idx = task_indices[next_task_key]
                    
                    # 当前工序的结束时间 <= 下一工序的开始时间
                    current_process_end = start_time_vars[current_task_idx] + sum(
                        machine_assign_vars.get((current_task_idx, machine['id']), 0) * 
                        all_tasks[current_task_idx]['machine_times'][machine['id']]
                        for machine in all_tasks[current_task_idx]['suitable_machines']
                    )
                    
                    prob += current_process_end <= start_time_vars[next_task_idx], f'SequenceConstraint_{current_task_idx}_{next_task_idx}'
        
        # 3. 设备容量约束 - 同一设备上的任务不能重叠
        # 使用大M法处理
        M = 10000  # 足够大的数
        
        for machine_id in [m['id'] for m in self.all_machines]:
            # 找出所有可以在该设备上加工的任务
            machine_tasks = []
            for task_idx, task_info in enumerate(all_tasks):
                if machine_id in [m['id'] for m in task_info['suitable_machines']]:
                    machine_tasks.append(task_idx)
            
            # 对每对任务添加不重叠约束
            for i in range(len(machine_tasks)):
                for j in range(i + 1, len(machine_tasks)):
                    task_i_idx = machine_tasks[i]
                    task_j_idx = machine_tasks[j]
                    
                    if (task_i_idx, task_j_idx, machine_id) in sequence_vars and (task_j_idx, task_i_idx, machine_id) in sequence_vars:
                        # 任务i在任务j之前
                        prob += start_time_vars[task_i_idx] + all_tasks[task_i_idx]['machine_times'][machine_id] * machine_assign_vars.get((task_i_idx, machine_id), 0) <= start_time_vars[task_j_idx] + M * (1 - sequence_vars[(task_i_idx, task_j_idx, machine_id)])
                        
                        # 任务j在任务i之前
                        prob += start_time_vars[task_j_idx] + all_tasks[task_j_idx]['machine_times'][machine_id] * machine_assign_vars.get((task_j_idx, machine_id), 0) <= start_time_vars[task_i_idx] + M * (1 - sequence_vars[(task_j_idx, task_i_idx, machine_id)])
                        
                        # 确保两个顺序变量中只有一个为1
                        prob += sequence_vars[(task_i_idx, task_j_idx, machine_id)] + sequence_vars[(task_j_idx, task_i_idx, machine_id)] <= 1
        
        # 求解问题
        print("正在求解排产问题...")
        prob.solve(pulp.PULP_CBC_CMD(msg=True))
        
        # 检查求解状态
        if pulp.LpStatus[prob.status] != 'Optimal':
            print("警告: 无法找到最优解，尝试寻找可行解...")
            return False
        
        # 提取结果
        schedule = []
        for task_idx, task_info in enumerate(all_tasks):
            # 找出分配的设备
            assigned_machine = None
            for machine in task_info['suitable_machines']:
                if pulp.value(machine_assign_vars.get((task_idx, machine['id']), 0)) > 0.5:
                    assigned_machine = machine
                    break
            
            if assigned_machine:
                # 计算开始和结束时间
                start_hours = pulp.value(start_time_vars[task_idx])
                process_time = task_info['machine_times'][assigned_machine['id']]
                end_hours = start_hours + process_time
                
                # 转换为天和小时
                start_days = int(start_hours // self.hours_per_day)
                start_day_hours = start_hours % self.hours_per_day
                
                end_days = int(end_hours // self.hours_per_day)
                end_day_hours = end_hours % self.hours_per_day
                
                # 计算实际日期
                start_date = datetime.now() + timedelta(days=start_days)
                end_date = datetime.now() + timedelta(days=end_days)
                
                # 格式化时间字符串
                start_time_str = f"{start_date.strftime('%Y-%m-%d')} {int(start_day_hours // 1)}:{int((start_day_hours % 1) * 60):02d}"
                end_time_str = f"{end_date.strftime('%Y-%m-%d')} {int(end_day_hours // 1)}:{int((end_day_hours % 1) * 60):02d}"
                
                # 检查是否延迟
                delivery_date = datetime.strptime(task_info['delivery_date'], '%Y-%m-%d')
                end_datetime = datetime.strptime(end_time_str, '%Y-%m-%d %H:%M')
                delay_days = max(0, (end_datetime - delivery_date).total_seconds() / (24 * 3600))
                
                schedule.append({
                    'task_idx': task_idx,
                    'order_id': task_info['order_id'],
                    'batch_id': task_info['batch_id'],
                    'product_model': task_info['product_model'],
                    'process_type': task_info['process_type'],
                    'customer': task_info['customer'],
                    'machine_id': assigned_machine['id'],
                    'machine_name': assigned_machine['name'],
                    'start_time': start_time_str,
                    'end_time': end_time_str,
                    'process_time': process_time,
                    'delivery_date': task_info['delivery_date'],
                    'delay_days': delay_days
                })
        
        # 保存结果
        self.schedule_result = pd.DataFrame(schedule)
        return True
    
    def generate_gantt_chart(self, output_file='production_schedule_gantt.png'):
        """生成甘特图可视化"""
        if self.schedule_result is None:
            print("错误: 请先运行排产求解")
            return False
        
        # 准备数据
        df = self.schedule_result.copy()
        df['start_datetime'] = pd.to_datetime(df['start_time'])
        df['end_datetime'] = pd.to_datetime(df['end_time'])
        
        # 创建颜色映射
        customers = df['customer'].unique()
        colors = plt.cm.tab10.colors
        color_map = {customer: colors[i % len(colors)] for i, customer in enumerate(customers)}
        
        # 设置图表
        fig, ax = plt.subplots(figsize=(16, 10))
        
        # 为每个设备创建一行
        machines = df['machine_name'].unique()
        machine_y_pos = {machine: i for i, machine in enumerate(machines)}
        
        # 绘制甘特图
        for idx, row in df.iterrows():
            y_pos = machine_y_pos[row['machine_name']]
            color = color_map[row['customer']]
            
            # 绘制任务块
            ax.barh(y_pos, 
                   (row['end_datetime'] - row['start_datetime']).total_seconds() / 3600,  # 转换为小时
                   left=mdates.date2num(row['start_datetime']),
                   height=0.6, align='center', color=color, edgecolor='black')
            
            # 添加任务标签（只在足够宽的任务块上显示）
            task_duration = (row['end_datetime'] - row['start_datetime']).total_seconds() / 3600
            if task_duration > 5:  # 只有时长超过5小时的任务才显示标签
                mid_time = row['start_datetime'] + (row['end_datetime'] - row['start_datetime']) / 2
                ax.text(mdates.date2num(mid_time), y_pos, 
                       f"{row['batch_id'][:8]}\n{row['product_model']}",
                       ha='center', va='center', fontsize=8)
        
        # 设置图表属性
        ax.set_yticks(list(machine_y_pos.values()))
        ax.set_yticklabels(list(machine_y_pos.keys()))
        ax.set_xlabel('时间')
        ax.set_ylabel('设备')
        ax.set_title('风电法兰瓶颈设备生产排产甘特图')
        
        # 格式化x轴日期
        ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d %H:%M'))
        plt.xticks(rotation=45)
        
        # 添加图例
        legend_handles = [plt.Rectangle((0, 0), 1, 1, color=color_map[customer]) for customer in customers]
        ax.legend(legend_handles, customers, title='客户', loc='upper right')
        
        # 添加网格
        ax.grid(True, linestyle='--', alpha=0.7)
        
        # 调整布局
        plt.tight_layout()
        
        # 保存图表
        plt.savefig(output_file, dpi=300, bbox_inches='tight')
        print(f"排产甘特图已保存为 {output_file}")
        
        return True
    
    def export_schedule(self, output_file='production_schedule.csv'):
        """导出排产结果到CSV文件"""
        if self.schedule_result is None:
            print("错误: 请先运行排产求解")
            return False
        
        # 重命名列名，使其更直观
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
        
        # 选择需要导出的列
        export_columns = ['订单ID', '批次ID', '产品型号', '客户', '工序类型', '设备名称', 
                          '开始时间', '结束时间', '加工工时(小时)', '交货期', '延迟天数']
        
        # 导出到CSV
        export_df[export_columns].to_csv(output_file, index=False, encoding='utf-8-sig')
        print(f"排产结果已导出为 {output_file}")
        
        return True
    
    def analyze_schedule(self):
        """分析排产结果"""
        if self.schedule_result is None:
            print("错误: 请先运行排产求解")
            return
        
        df = self.schedule_result.copy()
        
        # 1. 延迟订单统计
        delayed_orders = df[df['delay_days'] > 0]
        print(f"\n排产分析结果:")
        print(f"总任务数: {len(df)}")
        print(f"延迟任务数: {len(delayed_orders)}")
        print(f"延迟率: {len(delayed_orders) / len(df) * 100:.2f}%")
        
        if len(delayed_orders) > 0:
            print("延迟任务详情:")
            for _, row in delayed_orders.iterrows():
                print(f"  - {row['batch_id']} ({row['product_model']}) 延迟 {row['delay_days']:.2f} 天")
        
        # 2. 设备利用率分析
        print(f"\n设备利用率分析:")
        
        for machine_id, machine_group in df.groupby('machine_id'):
            machine_name = machine_group['machine_name'].iloc[0]
            total_process_time = machine_group['process_time'].sum()
            
            # 计算该设备的时间范围
            start_times = pd.to_datetime(machine_group['start_time'])
            end_times = pd.to_datetime(machine_group['end_time'])
            
            if len(start_times) > 0:
                machine_time_range = (end_times.max() - start_times.min()).total_seconds() / 3600
                utilization = total_process_time / machine_time_range * 100 if machine_time_range > 0 else 0
                print(f"  - {machine_name}: 总加工时间 {total_process_time:.2f} 小时, 利用率 {utilization:.2f}%")
        
        # 3. 客户订单分析
        print(f"\n客户订单分析:")
        for customer, customer_group in df.groupby('customer'):
            delayed_tasks = customer_group[customer_group['delay_days'] > 0]
            print(f"  - {customer}: 订单数 {len(customer_group['order_id'].unique())}, 任务数 {len(customer_group)}, \
            延迟任务数 {len(delayed_tasks)}, 延迟率 {len(delayed_tasks) / len(customer_group) * 100:.2f}%")
    
    def check_machine_capacity(self, product_model: str, machine_id: str) -> bool:
        """检查设备是否有能力加工指定产品"""
        if product_model not in self.products:
            return False
        
        product = self.products[product_model]
        
        # 查找设备
        machine = next((m for m in self.all_machines if m['id'] == machine_id), None)
        if not machine or machine['status'] != 'available':
            return False
        
        # 检查设备类型和加工能力
        if machine['id'].startswith('LATHE'):
            # 立车需要检查直径
            return product['diameter'] <= machine['max_diameter']
        elif machine['id'].startswith('DRILL'):
            # 钻床默认可以加工
            return True
        
        return False
    
    def get_machine_availability(self, machine_id: str, start_time: str, end_time: str) -> bool:
        """检查设备在指定时间段内是否可用"""
        if self.schedule_result is None:
            return True  # 如果还没有排产结果，默认可用
        
        # 转换时间格式
        start_dt = datetime.strptime(start_time, '%Y-%m-%d %H:%M')
        end_dt = datetime.strptime(end_time, '%Y-%m-%d %H:%M')
        
        # 检查该设备的现有任务是否与请求时间段重叠
        machine_tasks = self.schedule_result[self.schedule_result['machine_id'] == machine_id]
        
        for _, row in machine_tasks.iterrows():
            task_start = datetime.strptime(row['start_time'], '%Y-%m-%d %H:%M')
            task_end = datetime.strptime(row['end_time'], '%Y-%m-%d %H:%M')
            
            # 检查时间段重叠
            if not (end_dt <= task_start or start_dt >= task_end):
                return False
        
        return True

# 主程序入口
if __name__ == '__main__':
    # 创建排产器实例
    scheduler = WindFarmFlangeScheduler()
    
    # 生成示例数据（5个订单）
    print("正在生成示例数据...")
    sample_orders = scheduler.generate_sample_data(num_orders=5)
    
    # 打印订单概览
    print(f"生成了 {len(sample_orders)} 个订单，{len(scheduler.batches)} 个批次")
    
    # 运行排产求解
    print("开始排产计算...")
    success = scheduler.solve()
    
    if success:
        print("排产成功！")
        
        # 分析排产结果
        scheduler.analyze_schedule()
        
        # 生成甘特图
        scheduler.generate_gantt_chart()
        
        # 导出排产结果
        scheduler.export_schedule()
    else:
        print("排产失败，无法找到可行解")
        
    print("排产任务已完成！")