#!/usr/bin/env python
"""
初始化脚本 - 创建超级用户和示例数据
"""

import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'classroom_equipment.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User
from equipment.models import Department, EquipmentCategory, Classroom, Budget
from django.utils import timezone


def create_superuser():
    """创建超级用户"""
    username = 'admin'
    email = 'admin@example.com'
    password = 'admin123'
    
    if not User.objects.filter(username=username).exists():
        User.objects.create_superuser(username=username, email=email, password=password)
        print(f"超级用户创建成功：")
        print(f"  用户名: {username}")
        print(f"  密码: {password}")
    else:
        print(f"超级用户 '{username}' 已存在")


def create_sample_data():
    """创建示例数据"""
    print("\n创建示例数据...")
    
    departments = [
        {'name': '计算机学院', 'code': 'CS'},
        {'name': '电子工程学院', 'code': 'EE'},
        {'name': '机械工程学院', 'code': 'ME'},
        {'name': '外国语学院', 'code': 'FL'},
        {'name': '商学院', 'code': 'BUS'},
    ]
    
    created_depts = []
    for dept_data in departments:
        dept, created = Department.objects.get_or_create(
            code=dept_data['code'],
            defaults={'name': dept_data['name']}
        )
        created_depts.append(dept)
        if created:
            print(f"  创建院系: {dept.name}")
    
    categories = [
        {'name': '计算机', 'code': 'COMPUTER', 'inspection_cycle_days': 180, 'warranty_years': 3},
        {'name': '投影仪', 'code': 'PROJECTOR', 'inspection_cycle_days': 90, 'warranty_years': 2},
        {'name': '音响设备', 'code': 'AUDIO', 'inspection_cycle_days': 120, 'warranty_years': 2},
        {'name': '显示设备', 'code': 'DISPLAY', 'inspection_cycle_days': 180, 'warranty_years': 3},
        {'name': '网络设备', 'code': 'NETWORK', 'inspection_cycle_days': 365, 'warranty_years': 3},
    ]
    
    created_categories = []
    for cat_data in categories:
        cat, created = EquipmentCategory.objects.get_or_create(
            code=cat_data['code'],
            defaults={
                'name': cat_data['name'],
                'inspection_cycle_days': cat_data['inspection_cycle_days'],
                'warranty_years': cat_data['warranty_years'],
            }
        )
        created_categories.append(cat)
        if created:
            print(f"  创建设备类别: {cat.name}")
    
    buildings = ['A', 'B', 'C', 'D', 'E']
    created_classrooms = []
    for building in buildings:
        for i in range(1, 6):
            room_number = f'{building}10{i}'
            classroom, created = Classroom.objects.get_or_create(
                building=building,
                room_number=room_number,
                defaults={'capacity': 60}
            )
            created_classrooms.append(classroom)
            if created:
                print(f"  创建教室: {classroom}")
    
    current_year = timezone.now().year
    for dept in created_depts[:3]:
        budget, created = Budget.objects.get_or_create(
            department=dept,
            year=current_year,
            defaults={
                'total_amount': 500000.00,
                'used_amount': 0.00,
            }
        )
        if created:
            print(f"  创建预算: {dept.name} {current_year}年度 - ¥{budget.total_amount}")


if __name__ == '__main__':
    print("=" * 60)
    print("教室教学设备管理系统 - 初始化脚本")
    print("=" * 60)
    
    create_superuser()
    create_sample_data()
    
    print("\n" + "=" * 60)
    print("初始化完成！")
    print("=" * 60)
    print("\n您现在可以：")
    print("  1. 运行 'python manage.py runserver' 启动开发服务器")
    print("  2. 访问 http://127.0.0.1:8000/ 进入系统")
    print("  3. 访问 http://127.0.0.1:8000/admin/ 进入管理后台")
