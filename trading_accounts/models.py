from django.db import models
from django.conf import settings

class TradingAccount(models.Model):
    """Model for trading accounts (Manual and MT5)"""
    ACCOUNT_TYPES = [
        ('MANUAL', 'Manual'),
        ('MT5', 'MetaTrader 5'),
    ]
    
    ACCOUNT_STATUS = [
        ('ACTIVE', 'Active'),
        ('INACTIVE', 'Inactive'),
        ('CLOSED', 'Closed'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trading_accounts')
    name = models.CharField(max_length=200)
    account_type = models.CharField(max_length=10, choices=ACCOUNT_TYPES, default='MANUAL')
    broker = models.CharField(max_length=200)
    account_number = models.CharField(max_length=100, blank=True)
    initial_balance = models.DecimalField(max_digits=15, decimal_places=2)
    current_balance = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=10, default='USD')
    status = models.CharField(max_length=10, choices=ACCOUNT_STATUS, default='ACTIVE')
    
    # MT5 specific fields
    mt5_login = models.CharField(max_length=100, blank=True, null=True)
    mt5_server = models.CharField(max_length=200, blank=True, null=True)
    mt5_password = models.CharField(max_length=200, blank=True, null=True)  # Should be encrypted
    last_sync = models.DateTimeField(blank=True, null=True)
    auto_sync = models.BooleanField(default=False)
    
    # Metadata
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['user', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.broker})"
    
    def calculate_profit_loss(self):
        """Calculate total profit/loss for this account"""
        return self.current_balance - self.initial_balance
    
    def get_total_trades(self):
        """Get total number of trades for this account"""
        return self.trades.count()
