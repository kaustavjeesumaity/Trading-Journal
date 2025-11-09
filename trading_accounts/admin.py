from django.contrib import admin
from .models import TradingAccount

@admin.register(TradingAccount)
class TradingAccountAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'broker', 'account_type', 'current_balance', 'currency', 'status', 'created_at']
    list_filter = ['account_type', 'status', 'broker', 'created_at']
    search_fields = ['name', 'user__username', 'broker', 'account_number']
    readonly_fields = ['created_at', 'updated_at', 'last_sync']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'name', 'account_type', 'broker', 'account_number', 'status')
        }),
        ('Financial Details', {
            'fields': ('initial_balance', 'current_balance', 'currency')
        }),
        ('MT5 Settings', {
            'fields': ('mt5_login', 'mt5_server', 'mt5_password', 'auto_sync', 'last_sync'),
            'classes': ('collapse',)
        }),
        ('Additional Information', {
            'fields': ('notes', 'created_at', 'updated_at')
        }),
    )
