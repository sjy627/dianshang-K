import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.graph_objects as go
import plotly.express as px
from plotly.offline import plot
import base64
import io
import pandas as pd
from .data_processor import SalesAnalyzer

plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100
plt.rcParams['figure.figsize'] = (10, 6)

class ChartGenerator:
    """图表生成器"""
    
    @staticmethod
    def fig_to_base64(fig):
        """将matplotlib图表转换为base64字符串"""
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
        buf.seek(0)
        img_str = base64.b64encode(buf.read()).decode()
        plt.close(fig)
        return img_str
    
    @staticmethod
    def trend_chart(df, period='D'):
        """生成销售趋势折线图"""
        result = SalesAnalyzer.time_analysis(df, period)
        if not result['labels']:
            return None
        
        fig, ax = plt.subplots()
        ax.plot(result['labels'], result['values'], marker='o', linewidth=2, color='#1f77b4')
        ax.set_title('销售趋势图', fontsize=14, pad=20)
        ax.set_xlabel('时间', fontsize=12)
        ax.set_ylabel('销售额', fontsize=12)
        ax.tick_params(axis='x', rotation=45)
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        
        return ChartGenerator.fig_to_base64(fig)
    
    @staticmethod
    def category_ranking_chart(df):
        """生成商品类别排行柱状图"""
        result = SalesAnalyzer.product_analysis(df)
        if not result['category_ranking']:
            return None
        
        categories = [item['product_category'] for item in result['category_ranking']]
        amounts = [item['payment_amount'] for item in result['category_ranking']]
        
        fig, ax = plt.subplots()
        bars = ax.bar(categories, amounts, color='#2ca02c')
        ax.set_title('商品类别销售额排行', fontsize=14, pad=20)
        ax.set_xlabel('商品类别', fontsize=12)
        ax.set_ylabel('销售额', fontsize=12)
        ax.tick_params(axis='x', rotation=45)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height):,}', ha='center', va='bottom')
        
        plt.tight_layout()
        return ChartGenerator.fig_to_base64(fig)
    
    @staticmethod
    def payment_pie_chart(df):
        """生成支付方式占比饼图"""
        result = SalesAnalyzer.transaction_analysis(df)
        if not result['payment_methods']:
            return None
        
        methods = [item['method'] for item in result['payment_methods']]
        amounts = [item['total_amount'] for item in result['payment_methods']]
        
        fig, ax = plt.subplots()
        wedges, texts, autotexts = ax.pie(amounts, labels=methods, autopct='%1.1f%%', 
                                          startangle=90, colors=sns.color_palette('Set3'))
        ax.set_title('支付方式占比', fontsize=14, pad=20)
        ax.axis('equal')
        
        plt.tight_layout()
        return ChartGenerator.fig_to_base64(fig)
    
    @staticmethod
    def province_heatmap(df):
        """生成省份分布热力图"""
        result = SalesAnalyzer.user_analysis(df)
        if not result['province_distribution']:
            return None
        
        provinces = [item['province'] for item in result['province_distribution'][:15]]
        amounts = [item['total_amount'] for item in result['province_distribution'][:15]]
        
        data_matrix = pd.DataFrame({'省份': provinces, '销售额': amounts})
        data_matrix = data_matrix.set_index('省份')
        
        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(data_matrix, annot=True, fmt='.0f', cmap='YlOrRd', ax=ax)
        ax.set_title('省份销售额分布热力图(Top15)', fontsize=14, pad=20)
        
        plt.tight_layout()
        return ChartGenerator.fig_to_base64(fig)
    
    @staticmethod
    def interactive_trend_chart(df, period='D'):
        """生成交互式趋势图(Plotly)"""
        result = SalesAnalyzer.time_analysis(df, period)
        if not result['labels']:
            return None
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=result['labels'],
            y=result['values'],
            mode='lines+markers',
            name='销售额',
            line=dict(color='#1f77b4', width=2),
            marker=dict(size=8)
        ))
        
        fig.update_layout(
            title='销售趋势分析',
            xaxis_title='时间',
            yaxis_title='销售额',
            hovermode='x unified',
            template='plotly_white'
        )
        
        return plot(fig, output_type='div', include_plotlyjs=True)
    
    @staticmethod
    def interactive_category_chart(df):
        """生成交互式类别排行图(Plotly)"""
        result = SalesAnalyzer.product_analysis(df)
        if not result['category_ranking']:
            return None
        
        categories = [item['product_category'] for item in result['category_ranking']]
        amounts = [item['payment_amount'] for item in result['category_ranking']]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=categories,
            y=amounts,
            marker_color='#2ca02c',
            text=[f'{int(x):,}' for x in amounts],
            textposition='auto'
        ))
        
        fig.update_layout(
            title='商品类别销售额排行',
            xaxis_title='商品类别',
            yaxis_title='销售额',
            xaxis_tickangle=-45,
            template='plotly_white'
        )
        
        return plot(fig, output_type='div', include_plotlyjs=True)

class ReportGenerator:
    """报告生成器"""
    
    @staticmethod
    def generate_summary(df):
        """生成分析总结"""
        if df.empty:
            return "暂无数据可分析"
        
        basic_stats = SalesAnalyzer.get_basic_stats(df)
        time_result = SalesAnalyzer.time_analysis(df, 'M')
        product_result = SalesAnalyzer.product_analysis(df)
        user_result = SalesAnalyzer.user_analysis(df)
        trans_result = SalesAnalyzer.transaction_analysis(df)
        
        summary = f"""
        销售分析报告
        
        一、核心指标概览
        ------------------------
        总销售额: ¥{basic_stats['total_sales']:,.2f}
        总订单数: {basic_stats['total_orders']:,} 单
        总用户数: {basic_stats['total_users']:,} 人
        客单价: ¥{basic_stats['avg_order_value']:.2f}
        总销量: {basic_stats['total_quantity']:,} 件
        
        二、销售趋势分析
        ------------------------
        销售高峰时段主要集中在: {', '.join(map(str, time_result['peak_hours']))} 点
        
        三、商品分析
        ------------------------
        """
        
        if product_result['hot_products']:
            summary += "热销商品类别:\n"
            for idx, item in enumerate(product_result['hot_products'], 1):
                summary += f"  {idx}. {item['product_category']}: ¥{item['payment_amount']:,.2f}\n"
        
        if product_result['cold_products']:
            summary += "\n需关注商品类别(销售额较低):\n"
            for idx, item in enumerate(product_result['cold_products'], 1):
                summary += f"  {idx}. {item['product_category']}: ¥{item['payment_amount']:,.2f}\n"
        
        summary += """
        四、用户分析
        ------------------------
        """
        
        if user_result['province_distribution']:
            top_province = user_result['province_distribution'][0]
            summary += f"消费能力最强省份: {top_province['province']} (¥{top_province['total_amount']:,.2f})\n"
        
        summary += f"平均客单价: ¥{user_result['avg_order_value']:.2f}\n"
        
        summary += """
        五、交易分析
        ------------------------
        """
        
        if trans_result['payment_methods']:
            summary += "支付方式分布:\n"
            total = sum(item['total_amount'] for item in trans_result['payment_methods'])
            for item in trans_result['payment_methods']:
                ratio = item['total_amount'] / total * 100 if total > 0 else 0
                summary += f"  {item['method']}: {ratio:.1f}%\n"
        
        summary += f"\n订单转化率: {trans_result['conversion_rate']:.1%}\n"
        summary += f"用户复购率: {trans_result['repurchase_rate']:.1%}\n"
        
        summary += """
        六、运营建议
        ------------------------
        1. 建议在高峰时段({}点)加大促销活动力度
        2. 重点推广热销商品，对滞销商品可考虑捆绑销售或优化定价
        3. 针对高消费省份({})可增加区域定向营销
        4. 优化支付体验，针对主流支付方式提供专属优惠
        5. 关注用户复购率，可通过会员体系、积分兑换等方式提升用户粘性
        """.format(
            ', '.join(map(str, time_result['peak_hours'])),
            user_result['province_distribution'][0]['province'] if user_result['province_distribution'] else 'N/A'
        )
        
        return summary
