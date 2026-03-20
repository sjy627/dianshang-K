from django.contrib import admin
from .models import SalesData, UploadRecord

@admin.register(SalesData)
class SalesDataAdmin(admin.ModelAdmin):
    """销售数据后台管理"""
    list_display = ('order_id', 'user_id', 'product_category', 'order_time', 
                    'payment_amount', 'sales_quantity', 'province', 'payment_method')
    list_filter = ('product_category', 'province', 'payment_method', 'order_time')
    search_fields = ('order_id', 'user_id', 'product_category')
    date_hierarchy = 'order_time'
    list_per_page = 50

@admin.register(UploadRecord)
class UploadRecordAdmin(admin.ModelAdmin):
    """上传记录后台管理"""
    list_display = ('file_name', 'upload_time', 'upload_user', 'record_count', 'status')
    list_filter = ('status', 'upload_time')
    search_fields = ('file_name', 'upload_user')
    date_hierarchy = 'upload_time'
    list_per_page = 30
