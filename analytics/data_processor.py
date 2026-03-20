import pandas as pd
import numpy as np
from datetime import datetime
from .models import SalesData, UploadRecord
from django.db import transaction
import io

class DataProcessor:
    """数据处理器"""
    
    REQUIRED_COLUMNS = ['订单号', '用户ID', '商品类别', '下单时间', '支付金额', '销量', '省份', '支付方式']
    
    @staticmethod
    def read_file(file):
        """读取Excel或CSV文件"""
        file_name = file.name.lower()
        try:
            if file_name.endswith('.csv'):
                df = pd.read_csv(file)
            elif file_name.endswith(('.xlsx', '.xls')):
                df = pd.read_excel(file)
            else:
                raise ValueError('不支持的文件格式，请上传Excel或CSV文件')
            return df
        except Exception as e:
            raise ValueError(f'文件读取失败: {str(e)}')
    
    @staticmethod
    def validate_data(df):
        """验证数据格式"""
        missing_columns = [col for col in DataProcessor.REQUIRED_COLUMNS if col not in df.columns]
        if missing_columns:
            raise ValueError(f'缺少必要列: {", ".join(missing_columns)}')
        return True
    
    @staticmethod
    def clean_data(df):
        """数据清洗"""
        df_clean = df.copy()
        
        df_clean['支付金额'] = pd.to_numeric(df_clean['支付金额'], errors='coerce').fillna(0)
        df_clean['销量'] = pd.to_numeric(df_clean['销量'], errors='coerce').fillna(0).astype(int)
        
        df_clean['下单时间'] = pd.to_datetime(df_clean['下单时间'], errors='coerce')
        df_clean = df_clean.dropna(subset=['下单时间'])
        
        df_clean = df_clean[df_clean['支付金额'] >= 0]
        df_clean = df_clean[df_clean['销量'] >= 0]
        
        for col in ['订单号', '用户ID', '商品类别', '省份', '支付方式']:
            df_clean[col] = df_clean[col].fillna('未知').astype(str)
        
        return df_clean
    
    @staticmethod
    @transaction.atomic
    def save_to_database(df):
        """保存数据到数据库"""
        records = []
        for _, row in df.iterrows():
            sales_data = SalesData(
                order_id=str(row['订单号']),
                user_id=str(row['用户ID']),
                product_category=str(row['商品类别']),
                order_time=row['下单时间'],
                payment_amount=row['支付金额'],
                sales_quantity=row['销量'],
                province=str(row['省份']),
                payment_method=str(row['支付方式'])
            )
            records.append(sales_data)
        
        SalesData.objects.bulk_create(records, ignore_conflicts=True)
        return len(records)

class SalesAnalyzer:
    """销售数据分析器"""
    
    @staticmethod
    def get_sales_data(queryset=None):
        """获取销售数据DataFrame"""
        if queryset is None:
            queryset = SalesData.objects.all()
        
        data = list(queryset.values(
            'order_id', 'user_id', 'product_category', 'order_time',
            'payment_amount', 'sales_quantity', 'province', 'payment_method'
        ))
        
        if not data:
            return pd.DataFrame()
        
        df = pd.DataFrame(data)
        df['order_time'] = pd.to_datetime(df['order_time'])
        return df
    
    @staticmethod
    def time_analysis(df, period='D'):
        """时间维度分析"""
        if df.empty:
            return {'labels': [], 'values': [], 'peak_hours': []}
        
        df['date'] = df['order_time'].dt.to_period(period)
        sales_by_period = df.groupby('date')['payment_amount'].sum().reset_index()
        sales_by_period['date'] = sales_by_period['date'].astype(str)
        
        df['hour'] = df['order_time'].dt.hour
        sales_by_hour = df.groupby('hour')['payment_amount'].sum().sort_values(ascending=False)
        peak_hours = sales_by_hour.head(3).index.tolist()
        
        return {
            'labels': sales_by_period['date'].tolist(),
            'values': sales_by_period['payment_amount'].tolist(),
            'peak_hours': peak_hours
        }
    
    @staticmethod
    def product_analysis(df):
        """商品维度分析"""
        if df.empty:
            return {'category_ranking': [], 'hot_products': [], 'cold_products': []}
        
        category_stats = df.groupby('product_category').agg({
            'payment_amount': 'sum',
            'sales_quantity': 'sum'
        }).sort_values('payment_amount', ascending=False).reset_index()
        
        category_ranking = category_stats.to_dict('records')
        
        threshold = df['payment_amount'].quantile(0.75)
        hot_products = category_stats[category_stats['payment_amount'] >= threshold].head(5).to_dict('records')
        cold_products = category_stats[category_stats['payment_amount'] < threshold * 0.25].tail(5).to_dict('records')
        
        return {
            'category_ranking': category_ranking,
            'hot_products': hot_products,
            'cold_products': cold_products
        }
    
    @staticmethod
    def user_analysis(df):
        """用户维度分析"""
        if df.empty:
            return {'province_distribution': [], 'avg_order_value': 0}
        
        province_stats = df.groupby('province').agg({
            'payment_amount': ['sum', 'count'],
            'user_id': 'nunique'
        }).reset_index()
        province_stats.columns = ['province', 'total_amount', 'order_count', 'user_count']
        province_stats = province_stats.sort_values('total_amount', ascending=False)
        
        avg_order_value = df['payment_amount'].mean()
        
        return {
            'province_distribution': province_stats.to_dict('records'),
            'avg_order_value': float(avg_order_value) if not np.isnan(avg_order_value) else 0
        }
    
    @staticmethod
    def transaction_analysis(df):
        """交易维度分析"""
        if df.empty:
            return {'payment_methods': [], 'conversion_rate': 0, 'repurchase_rate': 0}
        
        payment_stats = df.groupby('payment_method').agg({
            'payment_amount': 'sum',
            'order_id': 'count'
        }).reset_index()
        payment_stats.columns = ['method', 'total_amount', 'order_count']
        
        total_orders = len(df)
        conversion_rate = (df['payment_amount'] > 0).sum() / total_orders if total_orders > 0 else 0
        
        user_order_count = df.groupby('user_id')['order_id'].nunique()
        repurchase_rate = (user_order_count >= 2).sum() / len(user_order_count) if len(user_order_count) > 0 else 0
        
        return {
            'payment_methods': payment_stats.to_dict('records'),
            'conversion_rate': float(conversion_rate),
            'repurchase_rate': float(repurchase_rate)
        }
    
    @staticmethod
    def get_basic_stats(df):
        """获取基本统计数据"""
        if df.empty:
            return {
                'total_sales': 0, 'total_orders': 0, 'total_users': 0,
                'avg_order_value': 0, 'total_quantity': 0
            }
        
        return {
            'total_sales': float(df['payment_amount'].sum()),
            'total_orders': len(df),
            'total_users': df['user_id'].nunique(),
            'avg_order_value': float(df['payment_amount'].mean()),
            'total_quantity': int(df['sales_quantity'].sum())
        }
