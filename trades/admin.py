from django.contrib import admin
from .models import Trade

@admin.register(Trade)
class TradeAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'user', 'account', 'direction', 'status', 'entry_date', 'exit_date', 'net_profit_loss']
    list_filter = ['status', 'direction', 'account', 'entry_date', 'created_at']
    search_fields = ['symbol', 'user__username', 'account__name', 'notes', 'tags']
    readonly_fields = ['created_at', 'updated_at', 'net_profit_loss']
    date_hierarchy = 'entry_date'
    
    fieldsets = (
        ('Trade Information', {
            'fields': ('user', 'account', 'symbol', 'direction', 'status')
        }),
        ('Position Details', {
            'fields': ('position_size', 'entry_price', 'entry_date', 'exit_price', 'exit_date')
        }),
        ('Risk Management', {
            'fields': ('stop_loss', 'take_profit')
        }),
        ('Financial Results', {
            'fields': ('profit_loss', 'commission', 'swap', 'net_profit_loss')
        }),
        ('Additional Information', {
            'fields': ('notes', 'tags', 'mt5_ticket', 'created_at', 'updated_at')
        }),
    )
