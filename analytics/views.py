from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods
from .models import SalesData, UploadRecord
from .data_processor import DataProcessor, SalesAnalyzer
from .charts import ChartGenerator, ReportGenerator
from django.db.models import Q
from datetime import datetime
import pandas as pd
from django.template.loader import get_template
import io

# 可选导入PDF导出库
try:
    from xhtml2pdf import pisa
    PDF_EXPORT_AVAILABLE = True
except ImportError:
    PDF_EXPORT_AVAILABLE = False
    pisa = None

def index(request):
    """首页"""
    df = SalesAnalyzer.get_sales_data()
    basic_stats = SalesAnalyzer.get_basic_stats(df)
    
    context = {
        'basic_stats': basic_stats,
        'has_data': not df.empty
    }
    return render(request, 'analytics/index.html', context)

def upload_data(request):
    """数据上传"""
    if request.method == 'POST' and request.FILES.get('file'):
        file = request.FILES['file']
        
        try:
            df = DataProcessor.read_file(file)
            DataProcessor.validate_data(df)
            df_clean = DataProcessor.clean_data(df)
            record_count = DataProcessor.save_to_database(df_clean)
            
            UploadRecord.objects.create(
                file_name=file.name,
                upload_user='admin',
                record_count=record_count,
                status='success'
            )
            
            messages.success(request, f'数据上传成功！共导入 {record_count} 条记录')
            return redirect('data_list')
            
        except Exception as e:
            UploadRecord.objects.create(
                file_name=file.name,
                upload_user='admin',
                record_count=0,
                status='failed',
                error_message=str(e)
            )
            messages.error(request, f'上传失败: {str(e)}')
    
    return render(request, 'analytics/upload.html')

def data_list(request):
    """数据列表"""
    search = request.GET.get('search', '')
    category = request.GET.get('category', '')
    province = request.GET.get('province', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')
    
    sales_data = SalesData.objects.all()
    
    if search:
        sales_data = sales_data.filter(
            Q(order_id__icontains=search) | 
            Q(user_id__icontains=search) |
            Q(product_category__icontains=search)
        )
    
    if category:
        sales_data = sales_data.filter(product_category=category)
    
    if province:
        sales_data = sales_data.filter(province=province)
    
    if start_date:
        sales_data = sales_data.filter(order_time__gte=datetime.strptime(start_date, '%Y-%m-%d'))
    
    if end_date:
        sales_data = sales_data.filter(order_time__lte=datetime.strptime(end_date + ' 23:59:59', '%Y-%m-%d %H:%M:%S'))
    
    categories = SalesData.objects.values_list('product_category', flat=True).distinct()
    provinces = SalesData.objects.values_list('province', flat=True).distinct()
    
    context = {
        'sales_data': sales_data[:100],
        'categories': categories,
        'provinces': provinces,
        'search': search,
        'category': category,
        'province': province,
        'start_date': start_date,
        'end_date': end_date
    }
    return render(request, 'analytics/data_list.html', context)

def data_edit(request, pk):
    """编辑数据"""
    data = get_object_or_404(SalesData, pk=pk)
    
    if request.method == 'POST':
        data.order_id = request.POST.get('order_id')
        data.user_id = request.POST.get('user_id')
        data.product_category = request.POST.get('product_category')
        data.order_time = datetime.strptime(request.POST.get('order_time'), '%Y-%m-%dT%H:%M')
        data.payment_amount = request.POST.get('payment_amount')
        data.sales_quantity = request.POST.get('sales_quantity')
        data.province = request.POST.get('province')
        data.payment_method = request.POST.get('payment_method')
        data.save()
        
        messages.success(request, '数据更新成功')
        return redirect('data_list')
    
    context = {'data': data}
    return render(request, 'analytics/data_edit.html', context)

def data_delete(request, pk):
    """删除数据"""
    data = get_object_or_404(SalesData, pk=pk)
    data.delete()
    messages.success(request, '数据删除成功')
    return redirect('data_list')

def time_analysis(request):
    """时间维度分析"""
    period = request.GET.get('period', 'D')
    period_map = {'D': '日', 'W': '周', 'M': '月'}
    
    df = SalesAnalyzer.get_sales_data()
    result = SalesAnalyzer.time_analysis(df, period)
    
    trend_chart = ChartGenerator.trend_chart(df, period)
    interactive_chart = ChartGenerator.interactive_trend_chart(df, period)
    
    context = {
        'period': period,
        'period_name': period_map.get(period, '日'),
        'result': result,
        'trend_chart': trend_chart,
        'interactive_chart': interactive_chart,
        'has_data': not df.empty
    }
    return render(request, 'analytics/time_analysis.html', context)

def product_analysis(request):
    """商品维度分析"""
    df = SalesAnalyzer.get_sales_data()
    result = SalesAnalyzer.product_analysis(df)
    
    category_chart = ChartGenerator.category_ranking_chart(df)
    interactive_chart = ChartGenerator.interactive_category_chart(df)
    
    context = {
        'result': result,
        'category_chart': category_chart,
        'interactive_chart': interactive_chart,
        'has_data': not df.empty
    }
    return render(request, 'analytics/product_analysis.html', context)

def user_analysis(request):
    """用户维度分析"""
    df = SalesAnalyzer.get_sales_data()
    result = SalesAnalyzer.user_analysis(df)
    
    heatmap = ChartGenerator.province_heatmap(df)
    
    context = {
        'result': result,
        'heatmap': heatmap,
        'has_data': not df.empty
    }
    return render(request, 'analytics/user_analysis.html', context)

def transaction_analysis(request):
    """交易维度分析"""
    df = SalesAnalyzer.get_sales_data()
    result = SalesAnalyzer.transaction_analysis(df)
    
    pie_chart = ChartGenerator.payment_pie_chart(df)
    
    context = {
        'result': result,
        'pie_chart': pie_chart,
        'has_data': not df.empty
    }
    return render(request, 'analytics/transaction_analysis.html', context)

def report_view(request):
    """分析报告"""
    df = SalesAnalyzer.get_sales_data()
    summary = ReportGenerator.generate_summary(df)
    basic_stats = SalesAnalyzer.get_basic_stats(df)
    
    context = {
        'summary': summary,
        'basic_stats': basic_stats,
        'has_data': not df.empty
    }
    return render(request, 'analytics/report.html', context)

def export_pdf(request):
    """导出PDF报告"""
    if not PDF_EXPORT_AVAILABLE:
        messages.error(request, 'PDF导出功能不可用，请安装xhtml2pdf库')
        return redirect('report')
    
    df = SalesAnalyzer.get_sales_data()
    summary = ReportGenerator.generate_summary(df)
    basic_stats = SalesAnalyzer.get_basic_stats(df)
    
    template = get_template('analytics/pdf_report.html')
    html = template.render({
        'summary': summary,
        'basic_stats': basic_stats,
        'current_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    })
    
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="sales_report_{datetime.now().strftime("%Y%m%d%H%M%S")}.pdf"'
    
    pisa_status = pisa.CreatePDF(io.BytesIO(html.encode('utf-8')), dest=response)
    if pisa_status.err:
        messages.error(request, 'PDF生成失败')
        return redirect('report')
    
    return response

def upload_records(request):
    """上传记录"""
    records = UploadRecord.objects.all()[:50]
    context = {'records': records}
    return render(request, 'analytics/upload_records.html', context)
