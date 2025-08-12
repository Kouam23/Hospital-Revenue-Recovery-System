from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class UserAdmin(BaseUserAdmin):
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('employee_id', 'role', 'phone', 'department', 'avatar', 'is_verified', 'last_login_ip')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('employee_id', 'role', 'phone', 'department', 'avatar', 'is_verified', 'last_login_ip')}),
    )
    list_display = BaseUserAdmin.list_display + ('employee_id', 'role', 'is_verified')
    search_fields = BaseUserAdmin.search_fields + ('employee_id', 'role', 'phone', 'department') 