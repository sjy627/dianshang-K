from django.urls import path
from . import views

app_name = 'analytics'

urlpatterns = [
    path('', views.index, name='index'),
    path('upload/', views.upload_data, name='upload'),
    path('data/', views.data_list, name='data_list'),
    path('data/<int:pk>/edit/', views.data_edit, name='data_edit'),
    path('data/<int:pk>/delete/', views.data_delete, name='data_delete'),
    path('analysis/time/', views.time_analysis, name='time_analysis'),
    path('analysis/product/', views.product_analysis, name='product_analysis'),
    path('analysis/user/', views.user_analysis, name='user_analysis'),
    path('analysis/transaction/', views.transaction_analysis, name='transaction_analysis'),
    path('report/', views.report_view, name='report'),
    path('report/export/', views.export_pdf, name='export_pdf'),
    path('upload-records/', views.upload_records, name='upload_records'),
]
