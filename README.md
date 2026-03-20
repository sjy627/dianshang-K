# 电商销售数据分析可视化Web系统

## 项目简介

基于Python+Django框架开发的电商销售数据分析可视化Web系统，面向电商运营人员提供一站式销售数据分析解决方案。

## ✨ 核心功能

### 📊 数据上传与管理
- ✅ 支持 Excel(.xlsx, .xls) / CSV 格式数据导入
- ✅ 数据自动清洗与验证
- ✅ 数据列表展示与筛选搜索
- ✅ 数据编辑/删除操作
- ✅ 上传历史记录追踪

### 📈 多维度分析

#### 时间维度分析
- ✅ 日/周/月销售趋势图
- ✅ 销售高峰时段识别
- ✅ 交互式图表展示

#### 商品维度分析
- ✅ 商品类别销售额排行
- ✅ 热销/滞销商品识别
- ✅ 销量与销售额对比分析

#### 用户维度分析
- ✅ 省份消费分布热力图
- ✅ 客单价分析
- ✅ 用户地域覆盖统计

#### 交易维度分析
- ✅ 支付方式占比统计
- ✅ 订单转化率计算
- ✅ 用户复购率分析

### 🎨 可视化展示
- ✅ 折线图 - 销售趋势
- ✅ 柱状图 - 类别排行
- ✅ 饼图 - 占比分析
- ✅ 热力图 - 地域分布
- ✅ Plotly 交互式图表
- ✅ 图表图片下载支持

### 📑 报告生成
- ✅ 自动生成文字版分析总结
- ✅ 核心指标概览
- ✅ 智能运营建议
- ✅ PDF报告导出

## 🛠 技术栈

| 类别 | 技术选型 |
|------|----------|
| **后端框架** | Django 4.2+ |
| **数据处理** | pandas, numpy |
| **可视化** | matplotlib, seaborn, plotly |
| **前端框架** | Bootstrap 5 |
| **PDF导出** | xhtml2pdf, reportlab |
| **Excel处理** | openpyxl |
| **数据库** | SQLite (开发环境) |

## 📦 项目结构

```
sales_analysis_system/
├── sales_analysis/              # 项目配置目录
│   ├── settings.py             # 配置文件
│   ├── urls.py                 # 路由配置
│   └── wsgi.py
├── analytics/                   # 数据分析应用
│   ├── migrations/             # 数据库迁移
│   ├── templatetags/           # 自定义模板过滤器
│   ├── models.py               # 数据模型
│   ├── views.py                # 视图函数
│   ├── urls.py                 # 应用路由
│   ├── admin.py                # 后台管理
│   ├── data_processor.py       # 数据处理模块
│   └── charts.py               # 图表与报告生成
├── templates/                   # HTML模板
│   ├── base.html               # 基础模板
│   └── analytics/              # 页面模板
│       ├── index.html
│       ├── upload.html
│       ├── data_list.html
│       ├── time_analysis.html
│       ├── product_analysis.html
│       ├── user_analysis.html
│       ├── transaction_analysis.html
│       ├── report.html
│       └── pdf_report.html
├── manage.py                   # Django管理脚本
├── requirements.txt            # 依赖列表
├── sample_data.csv             # 测试数据
├── README.md                   # 项目说明
└── 使用说明.md                  # 详细使用指南
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 克隆或下载项目到本地
cd dianshang-K

# 安装依赖
pip install -r requirements.txt
```

### 2. 初始化项目

```bash
# 数据库迁移
python manage.py makemigrations
python manage.py migrate

# 创建超级用户（可选）
python manage.py createsuperuser

# 启动开发服务器
python manage.py runserver
```

### 3. 访问系统

- 系统首页：http://localhost:8000
- 后台管理：http://localhost:8000/admin

### 4. 测试数据

项目根目录提供 `sample_data.csv` 测试数据文件，可直接用于上传测试。

## 📝 数据格式要求

上传文件必须包含以下字段：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 订单号 | 字符串 | 订单唯一标识 |
| 用户ID | 字符串 | 用户唯一标识 |
| 商品类别 | 字符串 | 如：电子产品、服装鞋帽 |
| 下单时间 | 日期时间 | YYYY-MM-DD HH:MM:SS |
| 支付金额 | 数值 | 订单实际支付金额 |
| 销量 | 整数 | 商品销售数量 |
| 省份 | 字符串 | 用户所在省份 |
| 支付方式 | 字符串 | 如：微信支付、支付宝 |

## 🔧 核心模块说明

### data_processor.py - 数据处理核心

```python
DataProcessor:
├── read_file()          # 读取Excel/CSV文件
├── validate_data()      # 验证数据格式
├── clean_data()         # 数据清洗与转换
└── save_to_database()   # 批量保存到数据库

SalesAnalyzer:
├── time_analysis()      # 时间维度分析
├── product_analysis()   # 商品维度分析
├── user_analysis()      # 用户维度分析
└── transaction_analysis() # 交易维度分析
```

### charts.py - 图表与报告生成

```python
ChartGenerator:
├── trend_chart()            # 趋势折线图
├── category_ranking_chart() # 类别排行柱状图
├── payment_pie_chart()      # 支付方式饼图
├── province_heatmap()       # 省份热力图
└── interactive_*_chart()    # Plotly交互式图表

ReportGenerator:
└── generate_summary()       # 生成分析报告文本
```

## 🎯 使用流程

1. **上传数据** → 2. **数据验证** → 3. **多维度分析** → 4. **生成报告**

## 📊 分析报告内容

- **核心指标概览**：总销售额、订单数、用户数、客单价
- **销售趋势分析**：时间趋势、高峰时段
- **商品分析**：热销/滞销商品排行
- **用户分析**：地域消费分布
- **交易分析**：支付方式、转化率、复购率
- **运营建议**：基于数据的智能建议

## 🔍 运行截图

系统包含以下主要页面：
- 首页概览（核心指标卡片）
- 数据上传页面
- 数据管理列表
- 四个分析维度页面（时间/商品/用户/交易）
- 分析报告页面

## ⚙️ 部署说明

### 生产环境建议

1. **数据库**：使用 MySQL 或 PostgreSQL 替代 SQLite
2. **Web服务器**：使用 uWSGI + Nginx
3. **静态文件**：配置 `STATIC_ROOT` 并执行 `collectstatic`
4. **安全设置**：关闭 `DEBUG`，配置 `ALLOWED_HOSTS`
5. **HTTPS**：启用HTTPS协议

### Docker部署建议

```dockerfile
# 可基于 python:3.10-slim 镜像构建
```

## 📈 扩展功能建议

- [ ] 支持更多数据源接入（API、数据库直连）
- [ ] 实时数据更新与推送
- [ ] 自定义分析维度组合
- [ ] 多用户权限管理
- [ ] 数据导出Excel/CSV
- [ ] 邮件自动报表
- [ ] 数据大屏展示

## 🤝 技术支持

如有问题，请参考：
1. `使用说明.md` - 详细使用指南
2. Django官方文档：https://docs.djangoproject.com/
3. pandas官方文档：https://pandas.pydata.org/docs/

---

**项目已完成所有核心功能开发，可直接部署使用！** 🎉
