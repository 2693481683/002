from django.contrib import admin
from .models import (
    Department, Budget, EquipmentCategory, Classroom, Equipment,
    PurchaseRequest, PurchaseRequestItem, EquipmentAssignment,
    BorrowRecord, MaintenanceRecord, InspectionPlan, InspectionRecord,
    DisposalRecord, InventoryRecord, InventoryItem, Notification
)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']
    list_filter = ['created_at']


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ['department', 'year', 'total_amount', 'used_amount', 'remaining_amount']
    search_fields = ['department__name', 'year']
    list_filter = ['year', 'department']
    readonly_fields = ['remaining_amount']


@admin.register(EquipmentCategory)
class EquipmentCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'inspection_cycle_days', 'warranty_years']
    search_fields = ['name', 'code']


@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = ['building', 'room_number', 'capacity']
    search_fields = ['building', 'room_number']
    list_filter = ['building']


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'category', 'current_status', 'classroom', 'department', 'purchase_date']
    search_fields = ['name', 'code', 'serial_number', 'brand', 'model']
    list_filter = ['current_status', 'category', 'department', 'classroom']
    readonly_fields = ['maintenance_count']
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'code', 'category', 'model', 'brand', 'serial_number')
        }),
        ('采购信息', {
            'fields': ('purchase_date', 'purchase_price', 'supplier', 'warranty_expire_date', 'expected_lifetime_years')
        }),
        ('状态与位置', {
            'fields': ('current_status', 'classroom', 'department')
        }),
        ('维护信息', {
            'fields': ('last_maintenance_date', 'next_maintenance_date', 'maintenance_count')
        }),
    )


class PurchaseRequestItemInline(admin.TabularInline):
    model = PurchaseRequestItem
    extra = 1
    readonly_fields = ['total_price']


@admin.register(PurchaseRequest)
class PurchaseRequestAdmin(admin.ModelAdmin):
    list_display = ['request_number', 'title', 'department', 'requester', 'total_amount', 'status', 'request_date']
    search_fields = ['request_number', 'title', 'requester__username']
    list_filter = ['status', 'department', 'request_date']
    readonly_fields = ['request_number']
    inlines = [PurchaseRequestItemInline]
    fieldsets = (
        ('基本信息', {
            'fields': ('request_number', 'title', 'department', 'requester', 'request_date')
        }),
        ('申请详情', {
            'fields': ('description', 'total_amount', 'budget')
        }),
        ('审批信息', {
            'fields': ('status', 'department_approver', 'department_approval_time', 'department_approval_comment',
                       'admin_approver', 'admin_approval_time', 'admin_approval_comment')
        }),
    )


@admin.register(EquipmentAssignment)
class EquipmentAssignmentAdmin(admin.ModelAdmin):
    list_display = ['equipment', 'classroom', 'department', 'assigned_by', 'assigned_date', 'is_active']
    search_fields = ['equipment__name', 'classroom__room_number', 'department__name']
    list_filter = ['is_active', 'department', 'assigned_date']


@admin.register(BorrowRecord)
class BorrowRecordAdmin(admin.ModelAdmin):
    list_display = ['borrow_number', 'equipment', 'borrower', 'borrow_date', 'expected_return_date', 'actual_return_date', 'status']
    search_fields = ['borrow_number', 'equipment__name', 'borrower__username']
    list_filter = ['status', 'borrow_date', 'expected_return_date']
    readonly_fields = ['borrow_number']


@admin.register(MaintenanceRecord)
class MaintenanceRecordAdmin(admin.ModelAdmin):
    list_display = ['maintenance_number', 'equipment', 'maintenance_type', 'reporter', 'report_date', 'status', 'cost']
    search_fields = ['maintenance_number', 'equipment__name', 'reporter__username']
    list_filter = ['maintenance_type', 'status', 'report_date']
    readonly_fields = ['maintenance_number']


@admin.register(InspectionPlan)
class InspectionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'cycle_days', 'status', 'created_by', 'created_at']
    search_fields = ['name', 'category__name']
    list_filter = ['status', 'category']


@admin.register(InspectionRecord)
class InspectionRecordAdmin(admin.ModelAdmin):
    list_display = ['inspection_plan', 'equipment', 'inspector', 'scheduled_date', 'actual_date', 'status']
    search_fields = ['inspection_plan__name', 'equipment__name', 'inspector__username']
    list_filter = ['status', 'scheduled_date']


@admin.register(DisposalRecord)
class DisposalRecordAdmin(admin.ModelAdmin):
    list_display = ['disposal_number', 'equipment', 'disposal_type', 'applicant', 'application_date', 'status', 'estimated_value']
    search_fields = ['disposal_number', 'equipment__name', 'applicant__username']
    list_filter = ['disposal_type', 'status', 'application_date']
    readonly_fields = ['disposal_number']


class InventoryItemInline(admin.TabularInline):
    model = InventoryItem
    extra = 0
    readonly_fields = ['status']


@admin.register(InventoryRecord)
class InventoryRecordAdmin(admin.ModelAdmin):
    list_display = ['inventory_number', 'title', 'department', 'start_date', 'end_date', 'status', 'created_by']
    search_fields = ['inventory_number', 'title', 'created_by__username']
    list_filter = ['status', 'department', 'start_date']
    readonly_fields = ['inventory_number']
    inlines = [InventoryItemInline]


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ['notification_type', 'title', 'recipient', 'priority', 'is_read', 'created_at']
    search_fields = ['title', 'content', 'recipient__username']
    list_filter = ['notification_type', 'priority', 'is_read', 'created_at']
    readonly_fields = ['read_time']
