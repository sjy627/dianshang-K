from django.db import models
from django.utils import timezone

class SalesData(models.Model):
    """销售数据模型"""
    order_id = models.CharField(max_length=100, unique=True, verbose_name='订单号')
    user_id = models.CharField(max_length=100, verbose_name='用户ID')
    product_category = models.CharField(max_length=100, verbose_name='商品类别')
    order_time = models.DateTimeField(verbose_name='下单时间')
    payment_amount = models.DecimalField(max_digits=10, decimal_places=2, verbose_name='支付金额')
    sales_quantity = models.IntegerField(verbose_name='销量')
    province = models.CharField(max_length=50, verbose_name='省份')
    payment_method = models.CharField(max_length=50, verbose_name='支付方式')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '销售数据'
        verbose_name_plural = verbose_name
        ordering = ['-order_time']

    def __str__(self):
        return self.order_id

class UploadRecord(models.Model):
    """上传记录模型"""
    file_name = models.CharField(max_length=200, verbose_name='文件名')
    upload_time = models.DateTimeField(default=timezone.now, verbose_name='上传时间')
    upload_user = models.CharField(max_length=100, verbose_name='上传用户')
    record_count = models.IntegerField(verbose_name='记录数量')
    status = models.CharField(max_length=20, choices=[
        ('success', '成功'), ('failed', '失败')
    ], verbose_name='状态')
    error_message = models.TextField(blank=True, null=True, verbose_name='错误信息')

    class Meta:
        verbose_name = '上传记录'
        verbose_name_plural = verbose_name
        ordering = ['-upload_time']

    def __str__(self):
        return self.file_name
