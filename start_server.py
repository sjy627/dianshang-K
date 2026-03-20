"""
项目启动脚本 - 自动执行数据库迁移并创建超级用户
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'sales_analysis.settings')

# 执行数据库迁移
print("=== 执行数据库迁移 ===")
os.system('C:\\Users\\EDY\\AppData\\Local\\Programs\\Python\\Python314\\python.exe manage.py makemigrations')
os.system('C:\\Users\\EDY\\AppData\\Local\\Programs\\Python\\Python314\\python.exe manage.py migrate')

# 初始化Django
django.setup()

# 创建超级用户
from django.contrib.auth.models import User

print("\n=== 创建超级用户 ===")
try:
    if not User.objects.filter(username='admin').exists():
        User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
        print("超级用户创建成功！")
        print("用户名: admin")
        print("密码: admin123")
    else:
        print("超级用户已存在！")
except Exception as e:
    print(f"创建用户时出错: {e}")

print("\n=== 服务器启动 ===")
print("服务器即将启动，请访问: http://localhost:8000")
print("Admin后台: http://localhost:8000/admin")
print("用户名: admin, 密码: admin123")
print("\n按 Ctrl+C 停止服务器")

# 启动服务器
os.system('C:\\Users\\EDY\\AppData\\Local\\Programs\\Python\\Python314\\python.exe manage.py runserver 8000')
