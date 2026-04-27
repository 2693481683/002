from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Department(models.Model):
    name = models.CharField(max_length=100, verbose_name='院系名称')
    code = models.CharField(max_length=20, unique=True, verbose_name='院系代码')
    description = models.TextField(blank=True, null=True, verbose_name='院系描述')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '院系'
        verbose_name_plural = '院系'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Budget(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='所属院系')
    year = models.IntegerField(verbose_name='年度')
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='预算总额')
    used_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name='已使用金额')
    remaining_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name='剩余金额')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '预算'
        verbose_name_plural = '预算'
        unique_together = ['department', 'year']
        ordering = ['-year', '-created_at']

    def __str__(self):
        return f"{self.department.name} - {self.year}年预算"

    def save(self, *args, **kwargs):
        self.remaining_amount = self.total_amount - self.used_amount
        super().save(*args, **kwargs)


class EquipmentCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name='设备类别名称')
    code = models.CharField(max_length=20, unique=True, verbose_name='类别代码')
    description = models.TextField(blank=True, null=True, verbose_name='类别描述')
    inspection_cycle_days = models.IntegerField(default=365, verbose_name='巡检周期(天)')
    warranty_years = models.IntegerField(default=1, verbose_name='质保年限')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '设备类别'
        verbose_name_plural = '设备类别'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Classroom(models.Model):
    BUILDING_CHOICES = [
        ('A', 'A栋'),
        ('B', 'B栋'),
        ('C', 'C栋'),
        ('D', 'D栋'),
        ('E', 'E栋'),
    ]

    building = models.CharField(max_length=10, choices=BUILDING_CHOICES, verbose_name='楼栋')
    room_number = models.CharField(max_length=20, verbose_name='教室号')
    capacity = models.IntegerField(default=0, verbose_name='容纳人数')
    description = models.TextField(blank=True, null=True, verbose_name='教室描述')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '教室'
        verbose_name_plural = '教室'
        unique_together = ['building', 'room_number']
        ordering = ['building', 'room_number']

    def __str__(self):
        return f"{self.building}栋 {self.room_number}"


class Equipment(models.Model):
    STATUS_CHOICES = [
        ('IN_STOCK', '入库待分配'),
        ('IN_USE', '使用中'),
        ('BORROWED', '已借出'),
        ('UNDER_MAINTENANCE', '维修中'),
        ('DAMAGED', '损坏'),
        ('SCRAPPED', '已报废'),
    ]

    name = models.CharField(max_length=200, verbose_name='设备名称')
    code = models.CharField(max_length=50, unique=True, verbose_name='设备编号')
    category = models.ForeignKey(EquipmentCategory, on_delete=models.CASCADE, verbose_name='设备类别')
    model = models.CharField(max_length=100, blank=True, null=True, verbose_name='型号')
    brand = models.CharField(max_length=100, blank=True, null=True, verbose_name='品牌')
    serial_number = models.CharField(max_length=100, blank=True, null=True, verbose_name='序列号')
    purchase_date = models.DateField(verbose_name='购买日期')
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='购买价格')
    supplier = models.CharField(max_length=200, blank=True, null=True, verbose_name='供应商')
    warranty_expire_date = models.DateField(blank=True, null=True, verbose_name='质保到期日')
    expected_lifetime_years = models.IntegerField(default=5, verbose_name='预计使用年限')
    current_status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='IN_STOCK', verbose_name='当前状态')
    classroom = models.ForeignKey(Classroom, on_delete=models.SET_NULL, blank=True, null=True, verbose_name='所在教室')
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, blank=True, null=True, verbose_name='所属院系')
    last_maintenance_date = models.DateField(blank=True, null=True, verbose_name='上次维护日期')
    next_maintenance_date = models.DateField(blank=True, null=True, verbose_name='下次维护日期')
    maintenance_count = models.IntegerField(default=0, verbose_name='维修次数')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '设备'
        verbose_name_plural = '设备'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} ({self.code})"


class PurchaseRequest(models.Model):
    STATUS_CHOICES = [
        ('DRAFT', '草稿'),
        ('PENDING_APPROVAL', '待审批'),
        ('DEPARTMENT_APPROVED', '院系已审批'),
        ('ADMIN_APPROVED', '管理部门已审批'),
        ('APPROVED', '已批准'),
        ('REJECTED', '已拒绝'),
        ('IN_PROCUREMENT', '采购中'),
        ('RECEIVED', '已验收'),
        ('CANCELLED', '已取消'),
    ]

    request_number = models.CharField(max_length=50, unique=True, verbose_name='申请单号')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='申请院系')
    requester = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='申请人')
    request_date = models.DateField(auto_now_add=True, verbose_name='申请日期')
    title = models.CharField(max_length=200, verbose_name='申请标题')
    description = models.TextField(verbose_name='申请描述')
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, verbose_name='总金额')
    budget = models.ForeignKey(Budget, on_delete=models.SET_NULL, blank=True, null=True, verbose_name='关联预算')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='DRAFT', verbose_name='状态')
    department_approver = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='dept_approved_requests', verbose_name='院系审批人')
    department_approval_time = models.DateTimeField(blank=True, null=True, verbose_name='院系审批时间')
    department_approval_comment = models.TextField(blank=True, null=True, verbose_name='院系审批意见')
    admin_approver = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='admin_approved_requests', verbose_name='管理部门审批人')
    admin_approval_time = models.DateTimeField(blank=True, null=True, verbose_name='管理部门审批时间')
    admin_approval_comment = models.TextField(blank=True, null=True, verbose_name='管理部门审批意见')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '采购申请'
        verbose_name_plural = '采购申请'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.request_number} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.request_number:
            from django.utils import timezone
            import random
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices('0123456789', k=4))
            self.request_number = f'PO{date_str}{random_str}'
        super().save(*args, **kwargs)


class PurchaseRequestItem(models.Model):
    purchase_request = models.ForeignKey(PurchaseRequest, on_delete=models.CASCADE, related_name='items', verbose_name='采购申请')
    equipment_name = models.CharField(max_length=200, verbose_name='设备名称')
    category = models.ForeignKey(EquipmentCategory, on_delete=models.CASCADE, verbose_name='设备类别')
    model = models.CharField(max_length=100, blank=True, null=True, verbose_name='型号')
    brand = models.CharField(max_length=100, blank=True, null=True, verbose_name='品牌')
    quantity = models.IntegerField(default=1, verbose_name='数量')
    unit_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='单价')
    total_price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name='总价')
    specification = models.TextField(blank=True, null=True, verbose_name='规格说明')
    purpose = models.TextField(blank=True, null=True, verbose_name='用途')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '采购申请明细'
        verbose_name_plural = '采购申请明细'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.equipment_name} x {self.quantity}"

    def save(self, *args, **kwargs):
        self.total_price = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class EquipmentAssignment(models.Model):
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name='设备')
    classroom = models.ForeignKey(Classroom, on_delete=models.CASCADE, verbose_name='教室')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='使用院系')
    assigned_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='分配人')
    assigned_date = models.DateField(auto_now_add=True, verbose_name='分配日期')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    is_active = models.BooleanField(default=True, verbose_name='是否有效')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '设备分配'
        verbose_name_plural = '设备分配'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.equipment} -> {self.classroom}"


class BorrowRecord(models.Model):
    STATUS_CHOICES = [
        ('PENDING', '待审批'),
        ('APPROVED', '已批准'),
        ('BORROWED', '已借出'),
        ('RETURNED', '已归还'),
        ('REJECTED', '已拒绝'),
        ('CANCELLED', '已取消'),
    ]

    borrow_number = models.CharField(max_length=50, unique=True, verbose_name='借用单号')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name='设备')
    borrower = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrowed_equipment', verbose_name='借用人')
    borrower_department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='借用人所在院系')
    purpose = models.TextField(verbose_name='借用用途')
    borrow_date = models.DateField(verbose_name='借用日期')
    expected_return_date = models.DateField(verbose_name='预计归还日期')
    actual_return_date = models.DateField(blank=True, null=True, verbose_name='实际归还日期')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDING', verbose_name='状态')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='approved_borrows', verbose_name='审批人')
    approval_time = models.DateTimeField(blank=True, null=True, verbose_name='审批时间')
    approval_comment = models.TextField(blank=True, null=True, verbose_name='审批意见')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '借用记录'
        verbose_name_plural = '借用记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.borrow_number} - {self.equipment}"

    def save(self, *args, **kwargs):
        if not self.borrow_number:
            from django.utils import timezone
            import random
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices('0123456789', k=4))
            self.borrow_number = f'BR{date_str}{random_str}'
        super().save(*args, **kwargs)


class MaintenanceRecord(models.Model):
    MAINTENANCE_TYPE_CHOICES = [
        ('ROUTINE', '日常维护'),
        ('REPAIR', '故障维修'),
        ('INSPECTION', '定期巡检'),
        ('UPGRADE', '设备升级'),
    ]

    STATUS_CHOICES = [
        ('REPORTED', '已报修'),
        ('ASSIGNED', '已派单'),
        ('IN_PROGRESS', '维修中'),
        ('COMPLETED', '已完成'),
        ('CANCELLED', '已取消'),
    ]

    maintenance_number = models.CharField(max_length=50, unique=True, verbose_name='维修单号')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name='设备')
    maintenance_type = models.CharField(max_length=30, choices=MAINTENANCE_TYPE_CHOICES, verbose_name='维修类型')
    reporter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reported_maintenances', verbose_name='报修人')
    report_date = models.DateTimeField(auto_now_add=True, verbose_name='报修时间')
    problem_description = models.TextField(verbose_name='问题描述')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='REPORTED', verbose_name='状态')
    assigned_technician = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='assigned_maintenances', verbose_name='指派维修人员')
    assigned_time = models.DateTimeField(blank=True, null=True, verbose_name='派单时间')
    start_time = models.DateTimeField(blank=True, null=True, verbose_name='开始维修时间')
    completion_time = models.DateTimeField(blank=True, null=True, verbose_name='完成时间')
    solution_description = models.TextField(blank=True, null=True, verbose_name='解决方法描述')
    parts_replaced = models.TextField(blank=True, null=True, verbose_name='更换零件')
    cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name='维修费用')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '维修记录'
        verbose_name_plural = '维修记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.maintenance_number} - {self.equipment}"

    def save(self, *args, **kwargs):
        if not self.maintenance_number:
            from django.utils import timezone
            import random
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices('0123456789', k=4))
            self.maintenance_number = f'MA{date_str}{random_str}'
        super().save(*args, **kwargs)


class InspectionPlan(models.Model):
    STATUS_CHOICES = [
        ('ACTIVE', '启用'),
        ('INACTIVE', '停用'),
    ]

    name = models.CharField(max_length=200, verbose_name='巡检计划名称')
    description = models.TextField(blank=True, null=True, verbose_name='计划描述')
    category = models.ForeignKey(EquipmentCategory, on_delete=models.CASCADE, verbose_name='设备类别')
    cycle_days = models.IntegerField(verbose_name='巡检周期(天)')
    check_items = models.TextField(verbose_name='检查项目')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ACTIVE', verbose_name='状态')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '巡检计划'
        verbose_name_plural = '巡检计划'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class InspectionRecord(models.Model):
    STATUS_CHOICES = [
        ('PENDING', '待检查'),
        ('IN_PROGRESS', '检查中'),
        ('COMPLETED', '已完成'),
    ]

    inspection_plan = models.ForeignKey(InspectionPlan, on_delete=models.CASCADE, verbose_name='巡检计划')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name='设备')
    inspector = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='检查人')
    scheduled_date = models.DateField(verbose_name='计划检查日期')
    actual_date = models.DateField(blank=True, null=True, verbose_name='实际检查日期')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDING', verbose_name='状态')
    check_results = models.TextField(blank=True, null=True, verbose_name='检查结果')
    issues_found = models.TextField(blank=True, null=True, verbose_name='发现的问题')
    recommendations = models.TextField(blank=True, null=True, verbose_name='建议措施')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '巡检记录'
        verbose_name_plural = '巡检记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.inspection_plan} - {self.equipment}"


class DisposalRecord(models.Model):
    DISPOSAL_TYPE_CHOICES = [
        ('SCRAP', '报废'),
        ('TRANSFER', '转让'),
        ('DONATION', '捐赠'),
        ('LOSS', '丢失'),
    ]

    STATUS_CHOICES = [
        ('PENDING', '待审批'),
        ('APPROVED', '已批准'),
        ('COMPLETED', '已完成'),
        ('REJECTED', '已拒绝'),
    ]

    disposal_number = models.CharField(max_length=50, unique=True, verbose_name='处置单号')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name='设备')
    disposal_type = models.CharField(max_length=30, choices=DISPOSAL_TYPE_CHOICES, verbose_name='处置类型')
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applied_disposals', verbose_name='申请人')
    application_date = models.DateField(auto_now_add=True, verbose_name='申请日期')
    reason = models.TextField(verbose_name='处置原因')
    estimated_value = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='评估价值')
    actual_value = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True, verbose_name='实际处置价值')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PENDING', verbose_name='状态')
    approver = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, related_name='approved_disposals', verbose_name='审批人')
    approval_time = models.DateTimeField(blank=True, null=True, verbose_name='审批时间')
    approval_comment = models.TextField(blank=True, null=True, verbose_name='审批意见')
    completion_date = models.DateField(blank=True, null=True, verbose_name='完成日期')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '处置记录'
        verbose_name_plural = '处置记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.disposal_number} - {self.equipment}"

    def save(self, *args, **kwargs):
        if not self.disposal_number:
            from django.utils import timezone
            import random
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices('0123456789', k=4))
            self.disposal_number = f'DS{date_str}{random_str}'
        super().save(*args, **kwargs)


class InventoryRecord(models.Model):
    STATUS_CHOICES = [
        ('PLANNED', '计划中'),
        ('IN_PROGRESS', '盘点中'),
        ('COMPLETED', '已完成'),
    ]

    inventory_number = models.CharField(max_length=50, unique=True, verbose_name='盘点单号')
    title = models.CharField(max_length=200, verbose_name='盘点标题')
    description = models.TextField(blank=True, null=True, verbose_name='盘点描述')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name='盘点院系')
    start_date = models.DateField(verbose_name='开始日期')
    end_date = models.DateField(blank=True, null=True, verbose_name='结束日期')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='PLANNED', verbose_name='状态')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_inventories', verbose_name='创建人')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '盘点记录'
        verbose_name_plural = '盘点记录'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.inventory_number} - {self.title}"

    def save(self, *args, **kwargs):
        if not self.inventory_number:
            from django.utils import timezone
            import random
            date_str = timezone.now().strftime('%Y%m%d')
            random_str = ''.join(random.choices('0123456789', k=4))
            self.inventory_number = f'IN{date_str}{random_str}'
        super().save(*args, **kwargs)


class InventoryItem(models.Model):
    STATUS_CHOICES = [
        ('MATCHED', '账实相符'),
        ('MISSING', '盘亏'),
        ('EXTRA', '盘盈'),
        ('DAMAGED', '损坏'),
    ]

    inventory_record = models.ForeignKey(InventoryRecord, on_delete=models.CASCADE, related_name='items', verbose_name='盘点记录')
    equipment = models.ForeignKey(Equipment, on_delete=models.CASCADE, verbose_name='设备')
    expected_location = models.ForeignKey(Classroom, on_delete=models.SET_NULL, blank=True, null=True, related_name='expected_items', verbose_name='账面位置')
    actual_location = models.ForeignKey(Classroom, on_delete=models.SET_NULL, blank=True, null=True, related_name='actual_items', verbose_name='实际位置')
    expected_status = models.CharField(max_length=30, choices=Equipment.STATUS_CHOICES, verbose_name='账面状态')
    actual_status = models.CharField(max_length=30, choices=Equipment.STATUS_CHOICES, blank=True, null=True, verbose_name='实际状态')
    is_found = models.BooleanField(default=True, verbose_name='是否找到')
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='MATCHED', verbose_name='盘点结果')
    notes = models.TextField(blank=True, null=True, verbose_name='备注')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '盘点明细'
        verbose_name_plural = '盘点明细'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.equipment} - {self.status}"


class Notification(models.Model):
    NOTIFICATION_TYPE_CHOICES = [
        ('MAINTENANCE_DUE', '维保到期预警'),
        ('RETURN_DUE', '设备归还提醒'),
        ('APPROVAL_PENDING', '审批待办'),
        ('ASSET_TRANSFER', '资产调拨通知'),
        ('BUDGET_WARNING', '预算预警'),
        ('INSPECTION_DUE', '巡检到期提醒'),
        ('WARRANTY_EXPIRY', '质保到期提醒'),
        ('SYSTEM', '系统通知'),
    ]

    PRIORITY_CHOICES = [
        ('LOW', '低'),
        ('MEDIUM', '中'),
        ('HIGH', '高'),
        ('URGENT', '紧急'),
    ]

    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPE_CHOICES, verbose_name='通知类型')
    title = models.CharField(max_length=200, verbose_name='通知标题')
    content = models.TextField(verbose_name='通知内容')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name='接收人')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM', verbose_name='优先级')
    is_read = models.BooleanField(default=False, verbose_name='是否已读')
    read_time = models.DateTimeField(blank=True, null=True, verbose_name='读取时间')
    related_model = models.CharField(max_length=100, blank=True, null=True, verbose_name='关联模型')
    related_id = models.IntegerField(blank=True, null=True, verbose_name='关联ID')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '通知'
        verbose_name_plural = '通知'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.notification_type} - {self.title}"
