from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Sum
from django.http import JsonResponse
from .models import (
    Department, Budget, EquipmentCategory, Classroom, Equipment,
    PurchaseRequest, PurchaseRequestItem, EquipmentAssignment,
    BorrowRecord, MaintenanceRecord, InspectionPlan, InspectionRecord,
    DisposalRecord, InventoryRecord, InventoryItem, Notification
)


@login_required
def dashboard(request):
    total_equipment = Equipment.objects.count()
    active_equipment = Equipment.objects.filter(current_status='IN_USE').count()
    maintenance_count = MaintenanceRecord.objects.filter(status='IN_PROGRESS').count()
    pending_approvals = PurchaseRequest.objects.filter(
        Q(status='PENDING_APPROVAL') | Q(status='DEPARTMENT_APPROVED')
    ).count()
    pending_borrows = BorrowRecord.objects.filter(status='PENDING').count()
    overdue_returns = BorrowRecord.objects.filter(
        status='BORROWED',
        expected_return_date__lt=timezone.now().date()
    ).count()
    notifications = Notification.objects.filter(
        recipient=request.user,
        is_read=False
    ).order_by('-created_at')[:10]
    
    recent_equipment = Equipment.objects.order_by('-created_at')[:5]
    recent_maintenance = MaintenanceRecord.objects.order_by('-created_at')[:5]
    
    context = {
        'total_equipment': total_equipment,
        'active_equipment': active_equipment,
        'maintenance_count': maintenance_count,
        'pending_approvals': pending_approvals,
        'pending_borrows': pending_borrows,
        'overdue_returns': overdue_returns,
        'notifications': notifications,
        'recent_equipment': recent_equipment,
        'recent_maintenance': recent_maintenance,
    }
    return render(request, 'equipment/dashboard.html', context)


@login_required
def equipment_list(request):
    equipments = Equipment.objects.all()
    
    search_query = request.GET.get('search', '')
    if search_query:
        equipments = equipments.filter(
            Q(name__icontains=search_query) |
            Q(code__icontains=search_query) |
            Q(brand__icontains=search_query) |
            Q(model__icontains=search_query)
        )
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        equipments = equipments.filter(current_status=status_filter)
    
    category_filter = request.GET.get('category', '')
    if category_filter:
        equipments = equipments.filter(category_id=category_filter)
    
    categories = EquipmentCategory.objects.all()
    
    context = {
        'equipments': equipments,
        'categories': categories,
        'status_choices': Equipment.STATUS_CHOICES,
        'search_query': search_query,
        'status_filter': status_filter,
        'category_filter': category_filter,
    }
    return render(request, 'equipment/equipment_list.html', context)


@login_required
def equipment_detail(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    maintenance_records = MaintenanceRecord.objects.filter(equipment=equipment).order_by('-created_at')
    borrow_records = BorrowRecord.objects.filter(equipment=equipment).order_by('-created_at')
    inspection_records = InspectionRecord.objects.filter(equipment=equipment).order_by('-created_at')
    
    context = {
        'equipment': equipment,
        'maintenance_records': maintenance_records,
        'borrow_records': borrow_records,
        'inspection_records': inspection_records,
    }
    return render(request, 'equipment/equipment_detail.html', context)


@login_required
def equipment_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        category_id = request.POST.get('category')
        model = request.POST.get('model', '')
        brand = request.POST.get('brand', '')
        serial_number = request.POST.get('serial_number', '')
        purchase_date = request.POST.get('purchase_date')
        purchase_price = request.POST.get('purchase_price')
        supplier = request.POST.get('supplier', '')
        warranty_expire_date = request.POST.get('warranty_expire_date')
        expected_lifetime_years = request.POST.get('expected_lifetime_years', 5)
        classroom_id = request.POST.get('classroom')
        department_id = request.POST.get('department')
        
        try:
            category = EquipmentCategory.objects.get(pk=category_id) if category_id else None
            classroom = Classroom.objects.get(pk=classroom_id) if classroom_id else None
            department = Department.objects.get(pk=department_id) if department_id else None
            
            equipment = Equipment(
                name=name,
                code=code,
                category=category,
                model=model,
                brand=brand,
                serial_number=serial_number,
                purchase_date=purchase_date,
                purchase_price=purchase_price,
                supplier=supplier,
                warranty_expire_date=warranty_expire_date if warranty_expire_date else None,
                expected_lifetime_years=int(expected_lifetime_years),
                classroom=classroom,
                department=department,
            )
            equipment.save()
            
            messages.success(request, '设备添加成功！')
            return redirect('equipment:equipment_detail', pk=equipment.pk)
        except Exception as e:
            messages.error(request, f'添加失败：{str(e)}')
    
    categories = EquipmentCategory.objects.all()
    classrooms = Classroom.objects.all()
    departments = Department.objects.all()
    
    context = {
        'categories': categories,
        'classrooms': classrooms,
        'departments': departments,
    }
    return render(request, 'equipment/equipment_form.html', context)


@login_required
def equipment_edit(request, pk):
    equipment = get_object_or_404(Equipment, pk=pk)
    
    if request.method == 'POST':
        equipment.name = request.POST.get('name')
        equipment.code = request.POST.get('code')
        equipment.model = request.POST.get('model', '')
        equipment.brand = request.POST.get('brand', '')
        equipment.serial_number = request.POST.get('serial_number', '')
        equipment.purchase_date = request.POST.get('purchase_date')
        equipment.purchase_price = request.POST.get('purchase_price')
        equipment.supplier = request.POST.get('supplier', '')
        equipment.warranty_expire_date = request.POST.get('warranty_expire_date') if request.POST.get('warranty_expire_date') else None
        equipment.expected_lifetime_years = int(request.POST.get('expected_lifetime_years', 5))
        equipment.current_status = request.POST.get('current_status')
        
        category_id = request.POST.get('category')
        classroom_id = request.POST.get('classroom')
        department_id = request.POST.get('department')
        
        try:
            equipment.category = EquipmentCategory.objects.get(pk=category_id) if category_id else equipment.category
            equipment.classroom = Classroom.objects.get(pk=classroom_id) if classroom_id else None
            equipment.department = Department.objects.get(pk=department_id) if department_id else None
            
            equipment.save()
            messages.success(request, '设备更新成功！')
            return redirect('equipment:equipment_detail', pk=equipment.pk)
        except Exception as e:
            messages.error(request, f'更新失败：{str(e)}')
    
    categories = EquipmentCategory.objects.all()
    classrooms = Classroom.objects.all()
    departments = Department.objects.all()
    
    context = {
        'equipment': equipment,
        'categories': categories,
        'classrooms': classrooms,
        'departments': departments,
        'status_choices': Equipment.STATUS_CHOICES,
    }
    return render(request, 'equipment/equipment_form.html', context)


@login_required
def purchase_list(request):
    purchases = PurchaseRequest.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        purchases = purchases.filter(status=status_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        purchases = purchases.filter(
            Q(title__icontains=search_query) |
            Q(request_number__icontains=search_query)
        )
    
    context = {
        'purchases': purchases,
        'status_choices': PurchaseRequest.STATUS_CHOICES,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/purchase_list.html', context)


@login_required
def purchase_detail(request, pk):
    purchase = get_object_or_404(PurchaseRequest, pk=pk)
    items = purchase.items.all()
    
    context = {
        'purchase': purchase,
        'items': items,
    }
    return render(request, 'equipment/purchase_detail.html', context)


@login_required
def purchase_add(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        department_id = request.POST.get('department')
        description = request.POST.get('description')
        total_amount = request.POST.get('total_amount')
        
        try:
            department = Department.objects.get(pk=department_id)
            current_year = timezone.now().year
            budget = Budget.objects.filter(department=department, year=current_year).first()
            
            total_amount_value = float(total_amount)
            if budget and budget.remaining_amount < total_amount_value:
                messages.warning(request, f'预算不足！当前预算剩余：{budget.remaining_amount}，申请金额：{total_amount_value}')
            
            purchase = PurchaseRequest(
                title=title,
                department=department,
                requester=request.user,
                description=description,
                total_amount=total_amount_value,
                budget=budget,
                status='DRAFT',
            )
            purchase.save()
            
            item_count = int(request.POST.get('item_count', 0))
            for i in range(item_count):
                equipment_name = request.POST.get(f'item_{i}_name')
                category_id = request.POST.get(f'item_{i}_category')
                model = request.POST.get(f'item_{i}_model', '')
                brand = request.POST.get(f'item_{i}_brand', '')
                quantity = int(request.POST.get(f'item_{i}_quantity', 1))
                unit_price = float(request.POST.get(f'item_{i}_unit_price', 0))
                
                if equipment_name and category_id:
                    category = EquipmentCategory.objects.get(pk=category_id)
                    item = PurchaseRequestItem(
                        purchase_request=purchase,
                        equipment_name=equipment_name,
                        category=category,
                        model=model,
                        brand=brand,
                        quantity=quantity,
                        unit_price=unit_price,
                    )
                    item.save()
            
            messages.success(request, '采购申请创建成功！')
            return redirect('equipment:purchase_detail', pk=purchase.pk)
        except Exception as e:
            messages.error(request, f'创建失败：{str(e)}')
    
    departments = Department.objects.all()
    categories = EquipmentCategory.objects.all()
    current_year = timezone.now().year
    
    context = {
        'departments': departments,
        'categories': categories,
        'current_year': current_year,
    }
    return render(request, 'equipment/purchase_form.html', context)


@login_required
def purchase_approve(request, pk):
    purchase = get_object_or_404(PurchaseRequest, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        comment = request.POST.get('comment', '')
        
        if action == 'submit':
            purchase.status = 'PENDING_APPROVAL'
            messages.success(request, '采购申请已提交审批！')
        elif action == 'dept_approve':
            purchase.status = 'DEPARTMENT_APPROVED'
            purchase.department_approver = request.user
            purchase.department_approval_time = timezone.now()
            purchase.department_approval_comment = comment
            messages.success(request, '院系审批通过！')
        elif action == 'admin_approve':
            purchase.status = 'APPROVED'
            purchase.admin_approver = request.user
            purchase.admin_approval_time = timezone.now()
            purchase.admin_approval_comment = comment
            
            if purchase.budget:
                purchase.budget.used_amount += purchase.total_amount
                purchase.budget.save()
            
            messages.success(request, '管理部门审批通过！')
        elif action == 'reject':
            purchase.status = 'REJECTED'
            if request.user.groups.filter(name='院系管理员').exists():
                purchase.department_approver = request.user
                purchase.department_approval_time = timezone.now()
                purchase.department_approval_comment = comment
            else:
                purchase.admin_approver = request.user
                purchase.admin_approval_time = timezone.now()
                purchase.admin_approval_comment = comment
            messages.success(request, '采购申请已拒绝！')
        
        purchase.save()
        return redirect('equipment:purchase_detail', pk=purchase.pk)
    
    context = {
        'purchase': purchase,
    }
    return render(request, 'equipment/purchase_approve.html', context)


@login_required
def borrow_list(request):
    borrows = BorrowRecord.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        borrows = borrows.filter(status=status_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        borrows = borrows.filter(
            Q(equipment__name__icontains=search_query) |
            Q(borrow_number__icontains=search_query)
        )
    
    context = {
        'borrows': borrows,
        'status_choices': BorrowRecord.STATUS_CHOICES,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/borrow_list.html', context)


@login_required
def borrow_detail(request, pk):
    borrow = get_object_or_404(BorrowRecord, pk=pk)
    
    context = {
        'borrow': borrow,
    }
    return render(request, 'equipment/borrow_detail.html', context)


@login_required
def borrow_add(request):
    if request.method == 'POST':
        equipment_id = request.POST.get('equipment')
        purpose = request.POST.get('purpose')
        borrow_date = request.POST.get('borrow_date')
        expected_return_date = request.POST.get('expected_return_date')
        department_id = request.POST.get('department')
        
        try:
            equipment = Equipment.objects.get(pk=equipment_id)
            department = Department.objects.get(pk=department_id)
            
            if equipment.current_status != 'IN_USE':
                messages.error(request, '该设备当前不可借用！')
            else:
                borrow = BorrowRecord(
                    equipment=equipment,
                    borrower=request.user,
                    borrower_department=department,
                    purpose=purpose,
                    borrow_date=borrow_date,
                    expected_return_date=expected_return_date,
                    status='PENDING',
                )
                borrow.save()
                
                messages.success(request, '借用申请创建成功！')
                return redirect('equipment:borrow_detail', pk=borrow.pk)
        except Exception as e:
            messages.error(request, f'创建失败：{str(e)}')
    
    equipments = Equipment.objects.filter(current_status='IN_USE')
    departments = Department.objects.all()
    
    context = {
        'equipments': equipments,
        'departments': departments,
    }
    return render(request, 'equipment/borrow_form.html', context)


@login_required
def borrow_approve(request, pk):
    borrow = get_object_or_404(BorrowRecord, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        comment = request.POST.get('comment', '')
        
        if action == 'approve':
            borrow.status = 'APPROVED'
            borrow.approver = request.user
            borrow.approval_time = timezone.now()
            borrow.approval_comment = comment
            messages.success(request, '借用申请已批准！')
        elif action == 'reject':
            borrow.status = 'REJECTED'
            borrow.approver = request.user
            borrow.approval_time = timezone.now()
            borrow.approval_comment = comment
            messages.success(request, '借用申请已拒绝！')
        elif action == 'confirm_borrow':
            borrow.status = 'BORROWED'
            borrow.equipment.current_status = 'BORROWED'
            borrow.equipment.save()
            messages.success(request, '设备已借出！')
        
        borrow.save()
        return redirect('equipment:borrow_detail', pk=borrow.pk)
    
    context = {
        'borrow': borrow,
    }
    return render(request, 'equipment/borrow_approve.html', context)


@login_required
def borrow_return(request, pk):
    borrow = get_object_or_404(BorrowRecord, pk=pk)
    
    if request.method == 'POST':
        borrow.status = 'RETURNED'
        borrow.actual_return_date = timezone.now().date()
        borrow.equipment.current_status = 'IN_USE'
        borrow.equipment.save()
        borrow.save()
        
        messages.success(request, '设备已归还！')
        return redirect('equipment:borrow_detail', pk=borrow.pk)
    
    context = {
        'borrow': borrow,
    }
    return render(request, 'equipment/borrow_return.html', context)


@login_required
def maintenance_list(request):
    maintenances = MaintenanceRecord.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        maintenances = maintenances.filter(status=status_filter)
    
    type_filter = request.GET.get('type', '')
    if type_filter:
        maintenances = maintenances.filter(maintenance_type=type_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        maintenances = maintenances.filter(
            Q(equipment__name__icontains=search_query) |
            Q(maintenance_number__icontains=search_query)
        )
    
    context = {
        'maintenances': maintenances,
        'status_choices': MaintenanceRecord.STATUS_CHOICES,
        'type_choices': MaintenanceRecord.MAINTENANCE_TYPE_CHOICES,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/maintenance_list.html', context)


@login_required
def maintenance_detail(request, pk):
    maintenance = get_object_or_404(MaintenanceRecord, pk=pk)
    
    context = {
        'maintenance': maintenance,
    }
    return render(request, 'equipment/maintenance_detail.html', context)


@login_required
def maintenance_add(request):
    if request.method == 'POST':
        equipment_id = request.POST.get('equipment')
        maintenance_type = request.POST.get('maintenance_type')
        problem_description = request.POST.get('problem_description')
        
        try:
            equipment = Equipment.objects.get(pk=equipment_id)
            
            maintenance = MaintenanceRecord(
                equipment=equipment,
                maintenance_type=maintenance_type,
                reporter=request.user,
                problem_description=problem_description,
                status='REPORTED',
            )
            maintenance.save()
            
            equipment.current_status = 'UNDER_MAINTENANCE'
            equipment.save()
            
            messages.success(request, '维修报修提交成功！')
            return redirect('equipment:maintenance_detail', pk=maintenance.pk)
        except Exception as e:
            messages.error(request, f'提交失败：{str(e)}')
    
    equipments = Equipment.objects.exclude(current_status='SCRAPPED')
    
    context = {
        'equipments': equipments,
        'type_choices': MaintenanceRecord.MAINTENANCE_TYPE_CHOICES,
    }
    return render(request, 'equipment/maintenance_form.html', context)


@login_required
def maintenance_update(request, pk):
    maintenance = get_object_or_404(MaintenanceRecord, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'assign':
            technician_id = request.POST.get('technician')
            if technician_id:
                from django.contrib.auth.models import User
                maintenance.assigned_technician = User.objects.get(pk=technician_id)
                maintenance.assigned_time = timezone.now()
                maintenance.status = 'ASSIGNED'
                messages.success(request, '维修任务已派单！')
        elif action == 'start':
            maintenance.start_time = timezone.now()
            maintenance.status = 'IN_PROGRESS'
            messages.success(request, '维修已开始！')
        elif action == 'complete':
            solution_description = request.POST.get('solution_description', '')
            parts_replaced = request.POST.get('parts_replaced', '')
            cost = request.POST.get('cost', 0)
            
            maintenance.solution_description = solution_description
            maintenance.parts_replaced = parts_replaced
            maintenance.cost = float(cost) if cost else 0
            maintenance.completion_time = timezone.now()
            maintenance.status = 'COMPLETED'
            
            maintenance.equipment.current_status = 'IN_USE'
            maintenance.equipment.maintenance_count += 1
            maintenance.equipment.last_maintenance_date = timezone.now().date()
            maintenance.equipment.save()
            
            messages.success(request, '维修已完成！')
        
        maintenance.save()
        return redirect('equipment:maintenance_detail', pk=maintenance.pk)
    
    from django.contrib.auth.models import User
    technicians = User.objects.filter(is_staff=True)
    
    context = {
        'maintenance': maintenance,
        'technicians': technicians,
    }
    return render(request, 'equipment/maintenance_update.html', context)


@login_required
def inspection_list(request):
    inspections = InspectionRecord.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        inspections = inspections.filter(status=status_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        inspections = inspections.filter(
            Q(equipment__name__icontains=search_query) |
            Q(inspection_plan__name__icontains=search_query)
        )
    
    context = {
        'inspections': inspections,
        'status_choices': InspectionRecord.STATUS_CHOICES,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/inspection_list.html', context)


@login_required
def inspection_detail(request, pk):
    inspection = get_object_or_404(InspectionRecord, pk=pk)
    
    context = {
        'inspection': inspection,
    }
    return render(request, 'equipment/inspection_detail.html', context)


@login_required
def inspection_add(request):
    if request.method == 'POST':
        inspection_plan_id = request.POST.get('inspection_plan')
        equipment_id = request.POST.get('equipment')
        scheduled_date = request.POST.get('scheduled_date')
        
        try:
            inspection_plan = InspectionPlan.objects.get(pk=inspection_plan_id)
            equipment = Equipment.objects.get(pk=equipment_id)
            
            inspection = InspectionRecord(
                inspection_plan=inspection_plan,
                equipment=equipment,
                inspector=request.user,
                scheduled_date=scheduled_date,
                status='PENDING',
            )
            inspection.save()
            
            messages.success(request, '巡检计划创建成功！')
            return redirect('equipment:inspection_detail', pk=inspection.pk)
        except Exception as e:
            messages.error(request, f'创建失败：{str(e)}')
    
    inspection_plans = InspectionPlan.objects.filter(status='ACTIVE')
    equipments = Equipment.objects.exclude(current_status='SCRAPPED')
    
    context = {
        'inspection_plans': inspection_plans,
        'equipments': equipments,
    }
    return render(request, 'equipment/inspection_form.html', context)


@login_required
def disposal_list(request):
    disposals = DisposalRecord.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        disposals = disposals.filter(status=status_filter)
    
    type_filter = request.GET.get('type', '')
    if type_filter:
        disposals = disposals.filter(disposal_type=type_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        disposals = disposals.filter(
            Q(equipment__name__icontains=search_query) |
            Q(disposal_number__icontains=search_query)
        )
    
    context = {
        'disposals': disposals,
        'status_choices': DisposalRecord.STATUS_CHOICES,
        'type_choices': DisposalRecord.DISPOSAL_TYPE_CHOICES,
        'status_filter': status_filter,
        'type_filter': type_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/disposal_list.html', context)


@login_required
def disposal_detail(request, pk):
    disposal = get_object_or_404(DisposalRecord, pk=pk)
    
    context = {
        'disposal': disposal,
    }
    return render(request, 'equipment/disposal_detail.html', context)


@login_required
def disposal_add(request):
    if request.method == 'POST':
        equipment_id = request.POST.get('equipment')
        disposal_type = request.POST.get('disposal_type')
        reason = request.POST.get('reason')
        estimated_value = request.POST.get('estimated_value', 0)
        
        try:
            equipment = Equipment.objects.get(pk=equipment_id)
            
            disposal = DisposalRecord(
                equipment=equipment,
                disposal_type=disposal_type,
                applicant=request.user,
                reason=reason,
                estimated_value=float(estimated_value) if estimated_value else 0,
                status='PENDING',
            )
            disposal.save()
            
            messages.success(request, '处置申请创建成功！')
            return redirect('equipment:disposal_detail', pk=disposal.pk)
        except Exception as e:
            messages.error(request, f'创建失败：{str(e)}')
    
    equipments = Equipment.objects.exclude(current_status='SCRAPPED')
    
    context = {
        'equipments': equipments,
        'type_choices': DisposalRecord.DISPOSAL_TYPE_CHOICES,
    }
    return render(request, 'equipment/disposal_form.html', context)


@login_required
def disposal_approve(request, pk):
    disposal = get_object_or_404(DisposalRecord, pk=pk)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        comment = request.POST.get('comment', '')
        actual_value = request.POST.get('actual_value')
        
        if action == 'approve':
            disposal.status = 'APPROVED'
            disposal.approver = request.user
            disposal.approval_time = timezone.now()
            disposal.approval_comment = comment
            if actual_value:
                disposal.actual_value = float(actual_value)
            messages.success(request, '处置申请已批准！')
        elif action == 'reject':
            disposal.status = 'REJECTED'
            disposal.approver = request.user
            disposal.approval_time = timezone.now()
            disposal.approval_comment = comment
            messages.success(request, '处置申请已拒绝！')
        elif action == 'complete':
            disposal.status = 'COMPLETED'
            disposal.completion_date = timezone.now().date()
            disposal.equipment.current_status = 'SCRAPPED'
            disposal.equipment.save()
            messages.success(request, '设备处置已完成！')
        
        disposal.save()
        return redirect('equipment:disposal_detail', pk=disposal.pk)
    
    context = {
        'disposal': disposal,
    }
    return render(request, 'equipment/disposal_approve.html', context)


@login_required
def inventory_list(request):
    inventories = InventoryRecord.objects.all().order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        inventories = inventories.filter(status=status_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        inventories = inventories.filter(
            Q(title__icontains=search_query) |
            Q(inventory_number__icontains=search_query)
        )
    
    context = {
        'inventories': inventories,
        'status_choices': InventoryRecord.STATUS_CHOICES,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/inventory_list.html', context)


@login_required
def inventory_detail(request, pk):
    inventory = get_object_or_404(InventoryRecord, pk=pk)
    items = inventory.items.all()
    
    matched_count = items.filter(status='MATCHED').count()
    missing_count = items.filter(status='MISSING').count()
    extra_count = items.filter(status='EXTRA').count()
    damaged_count = items.filter(status='DAMAGED').count()
    
    context = {
        'inventory': inventory,
        'items': items,
        'matched_count': matched_count,
        'missing_count': missing_count,
        'extra_count': extra_count,
        'damaged_count': damaged_count,
    }
    return render(request, 'equipment/inventory_detail.html', context)


@login_required
def inventory_add(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description', '')
        department_id = request.POST.get('department')
        start_date = request.POST.get('start_date')
        
        try:
            department = Department.objects.get(pk=department_id)
            
            inventory = InventoryRecord(
                title=title,
                description=description,
                department=department,
                start_date=start_date,
                status='PLANNED',
                created_by=request.user,
            )
            inventory.save()
            
            equipments = Equipment.objects.filter(department=department)
            for equipment in equipments:
                InventoryItem.objects.create(
                    inventory_record=inventory,
                    equipment=equipment,
                    expected_location=equipment.classroom,
                    expected_status=equipment.current_status,
                    status='MATCHED',
                )
            
            messages.success(request, '盘点计划创建成功！')
            return redirect('equipment:inventory_detail', pk=inventory.pk)
        except Exception as e:
            messages.error(request, f'创建失败：{str(e)}')
    
    departments = Department.objects.all()
    
    context = {
        'departments': departments,
    }
    return render(request, 'equipment/inventory_form.html', context)


@login_required
def budget_list(request):
    budgets = Budget.objects.all().order_by('-year', '-created_at')
    
    year_filter = request.GET.get('year', '')
    if year_filter:
        budgets = budgets.filter(year=year_filter)
    
    search_query = request.GET.get('search', '')
    if search_query:
        budgets = budgets.filter(
            Q(department__name__icontains=search_query) |
            Q(department__code__icontains=search_query)
        )
    
    current_year = timezone.now().year
    years = range(current_year - 5, current_year + 2)
    
    context = {
        'budgets': budgets,
        'years': years,
        'year_filter': year_filter,
        'search_query': search_query,
    }
    return render(request, 'equipment/budget_list.html', context)


@login_required
def budget_detail(request, pk):
    budget = get_object_or_404(Budget, pk=pk)
    purchases = PurchaseRequest.objects.filter(
        budget=budget,
        status__in=['APPROVED', 'IN_PROCUREMENT', 'RECEIVED']
    ).order_by('-created_at')
    
    context = {
        'budget': budget,
        'purchases': purchases,
    }
    return render(request, 'equipment/budget_detail.html', context)


@login_required
def budget_add(request):
    if request.method == 'POST':
        department_id = request.POST.get('department')
        year = request.POST.get('year')
        total_amount = request.POST.get('total_amount')
        
        try:
            department = Department.objects.get(pk=department_id)
            
            if Budget.objects.filter(department=department, year=int(year)).exists():
                messages.error(request, '该院系该年度预算已存在！')
            else:
                budget = Budget(
                    department=department,
                    year=int(year),
                    total_amount=float(total_amount),
                    used_amount=0,
                )
                budget.save()
                
                messages.success(request, '预算创建成功！')
                return redirect('equipment:budget_detail', pk=budget.pk)
        except Exception as e:
            messages.error(request, f'创建失败：{str(e)}')
    
    departments = Department.objects.all()
    current_year = timezone.now().year
    years = range(current_year - 2, current_year + 3)
    
    context = {
        'departments': departments,
        'years': years,
        'current_year': current_year,
    }
    return render(request, 'equipment/budget_form.html', context)


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(recipient=request.user).order_by('-created_at')
    
    is_read_filter = request.GET.get('is_read', '')
    if is_read_filter:
        notifications = notifications.filter(is_read=(is_read_filter == 'true'))
    
    type_filter = request.GET.get('type', '')
    if type_filter:
        notifications = notifications.filter(notification_type=type_filter)
    
    context = {
        'notifications': notifications,
        'type_choices': Notification.NOTIFICATION_TYPE_CHOICES,
        'is_read_filter': is_read_filter,
        'type_filter': type_filter,
    }
    return render(request, 'equipment/notification_list.html', context)


@login_required
def notification_mark_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, recipient=request.user)
    notification.is_read = True
    notification.read_time = timezone.now()
    notification.save()
    
    if request.META.get('HTTP_X_REQUESTED_WITH') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    
    return redirect('equipment:notification_list')
