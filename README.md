# 风电法兰瓶颈设备智能排程系统

## 项目简介
本系统专为风电法兰生产企业设计，以解决大型立车和数控钻床等瓶颈设备的排产优化问题。系统能够智能地为不同直径、不同交货期的法兰产品创建最优生产计划，确保设备利用率最大化，同时满足订单按时交付的要求。

## 核心功能特点

### 1. 设备资源管理
- 精确管理3台8米、2台9米和1台11米大型立车，以及数控钻床
- 基于法兰直径与设备最大加工直径的智能匹配
- 设备状态监控（可用、维修中、保养中）

### 2. 生产工艺与工时管理
- 支持多工艺路线排程（粗车、精车、钻孔等）
- 为不同设备类型设置差异化的标准工时
- 考虑工艺顺序约束

### 3. 订单与批次管理
- 支持多客户、多订单管理
- 订单可拆分为多个交货批次，每个批次有独立的交货期
- 批次级别的优先级管理

### 4. 智能排程算法
- 基于数学规划的优化求解
- 核心约束条件：设备能力匹配、交货期、唯一资源、工序顺序
- 优化目标：优先处理紧急订单、最大化瓶颈设备利用率、同类任务合并

### 5. 可视化与分析
- 直观的甘特图展示排产结果
- 设备利用率分析
- 订单按期交付率统计
- 详细的排产报表导出

## 安装说明

### 环境要求
- Python 3.8+ 
- 依赖包：pulp, pandas, matplotlib, numpy

### 安装步骤
1. 克隆或下载本项目到本地
2. 安装依赖包：
   ```bash
   pip install -r requirements.txt
   ```

## 使用方法详解

### 基本使用
直接运行主程序文件：
```bash
python wind_farm_flange_scheduler.py
```

程序会自动：
1. 生成5个示例订单数据
2. 执行排产优化计算
3. 生成排产甘特图
4. 导出排产结果到CSV文件
5. 输出排产分析报告

### 自定义订单数据
您可以通过修改主函数或创建新的脚本来使用自定义订单数据：

```python
# 创建自定义订单数据示例
custom_orders = [
    {
        'order_id': 'ORD-001',
        'customer': '客户A',
        'batches': [
            {
                'batch_id': 'BATCH-001-01',
                'product_model': 'FLANGE-A',
                'quantity': 2,
                'delivery_date': '2023-12-30',
                'customer': '客户A'
            }
            # 更多批次...
        ],
        'order_date': '2023-12-01'
    }
    # 更多订单...
]

# 加载自定义产品和订单数据
scheduler = WindFarmFlangeScheduler()
custom_products = [
    # 产品数据...
]
scheduler.load_products(custom_products)
scheduler.load_orders(custom_orders)

# 执行排产
scheduler.solve()
```

### 调整设备参数
您可以在初始化调度器后修改设备参数：

```python
scheduler = WindFarmFlangeScheduler()

# 修改设备状态
scheduler.machines['lathe'][0]['status'] = 'maintenance'  # 将第一台8米立车设为维修中

# 添加新设备
scheduler.machines['lathe'].append({
    'id': 'LATHE-007',
    'type': '10m_lathe',
    'max_diameter': 10.0,
    'name': '10米立车',
    'status': 'available'
})

# 更新设备列表
scheduler.all_machines = []
for machine_type, machines in scheduler.machines.items():
    scheduler.all_machines.extend(machines)
```

### 调整工作时间参数
```python
scheduler = WindFarmFlangeScheduler()
scheduler.shift_hours = 8  # 改为每班8小时
scheduler.shifts_per_day = 1  # 改为每天1班
scheduler.hours_per_day = scheduler.shift_hours * scheduler.shifts_per_day
```

## 输出结果详解

### 1. 文本分析结果
程序运行后会在控制台输出详细的排产分析，包括：
- 总任务数和延迟任务数统计
- 各设备的加工时间和利用率
- 各客户的订单完成情况

### 2. 甘特图可视化
生成的甘特图文件：`production_schedule_gantt.png`
- 横轴表示时间，纵轴表示设备
- 不同颜色区分不同客户的订单
- 任务块显示批次ID和产品型号
- 清晰展示各任务的开始和结束时间

### 3. CSV排产结果
导出的CSV文件：`production_schedule.csv`
包含字段：
- 订单ID：销售订单编号
- 批次ID：订单内的交货批次编号
- 产品型号：法兰产品型号
- 客户：客户名称
- 工序类型：加工工序类型
- 设备名称：分配的设备名称
- 开始时间：工序开始时间
- 结束时间：工序结束时间
- 加工工时(小时)：该工序的加工时间
- 交货期：批次要求交货日期
- 延迟天数：是否延迟及延迟天数

## 模型假设与限制
1. 假设设备在计划期间不会发生意外故障
2. 假设所有订单信息（数量、交货期）是确定的
3. 换型和准备时间已包含在标准工时中
4. 目前仅支持单工厂、单车间的排产场景
5. 订单数量较多时，求解时间会显著增加

## 扩展与改进方向
1. 集成实时设备状态监控系统
2. 添加动态调度功能，支持计划调整和重新优化
3. 引入机器学习算法预测订单延迟风险
4. 开发Web界面，提供更友好的用户交互
5. 支持多工厂、多车间的协同排产

## 技术栈
- Python 3.8+：核心编程语言
- PuLP：数学规划优化库，用于求解排产问题
- Pandas：数据处理和分析
- Matplotlib：数据可视化，生成甘特图
- NumPy：数值计算支持

## 联系与支持
如有任何问题或建议，请联系系统管理员或技术支持团队。

## 版本信息
当前版本：v1.0
更新日期：2023-12

© 2023 风电法兰智能排程系统开发团队