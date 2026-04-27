from django.urls import path
from . import views

app_name = 'equipment'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    
    path('equipment/', views.equipment_list, name='equipment_list'),
    path('equipment/<int:pk>/', views.equipment_detail, name='equipment_detail'),
    path('equipment/add/', views.equipment_add, name='equipment_add'),
    path('equipment/<int:pk>/edit/', views.equipment_edit, name='equipment_edit'),
    
    path('purchase/', views.purchase_list, name='purchase_list'),
    path('purchase/<int:pk>/', views.purchase_detail, name='purchase_detail'),
    path('purchase/add/', views.purchase_add, name='purchase_add'),
    path('purchase/<int:pk>/approve/', views.purchase_approve, name='purchase_approve'),
    
    path('borrow/', views.borrow_list, name='borrow_list'),
    path('borrow/<int:pk>/', views.borrow_detail, name='borrow_detail'),
    path('borrow/add/', views.borrow_add, name='borrow_add'),
    path('borrow/<int:pk>/approve/', views.borrow_approve, name='borrow_approve'),
    path('borrow/<int:pk>/return/', views.borrow_return, name='borrow_return'),
    
    path('maintenance/', views.maintenance_list, name='maintenance_list'),
    path('maintenance/<int:pk>/', views.maintenance_detail, name='maintenance_detail'),
    path('maintenance/add/', views.maintenance_add, name='maintenance_add'),
    path('maintenance/<int:pk>/update/', views.maintenance_update, name='maintenance_update'),
    
    path('inspection/', views.inspection_list, name='inspection_list'),
    path('inspection/<int:pk>/', views.inspection_detail, name='inspection_detail'),
    path('inspection/add/', views.inspection_add, name='inspection_add'),
    
    path('disposal/', views.disposal_list, name='disposal_list'),
    path('disposal/<int:pk>/', views.disposal_detail, name='disposal_detail'),
    path('disposal/add/', views.disposal_add, name='disposal_add'),
    path('disposal/<int:pk>/approve/', views.disposal_approve, name='disposal_approve'),
    
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/<int:pk>/', views.inventory_detail, name='inventory_detail'),
    path('inventory/add/', views.inventory_add, name='inventory_add'),
    
    path('budget/', views.budget_list, name='budget_list'),
    path('budget/<int:pk>/', views.budget_detail, name='budget_detail'),
    path('budget/add/', views.budget_add, name='budget_add'),
    
    path('notifications/', views.notification_list, name='notification_list'),
    path('notifications/<int:pk>/read/', views.notification_mark_read, name='notification_mark_read'),
]
