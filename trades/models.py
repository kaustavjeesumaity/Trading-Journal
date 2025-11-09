from django.db import models
from django.conf import settings
from trading_accounts.models import TradingAccount

class Trade(models.Model):
    """Model for individual trades"""
    TRADE_DIRECTION = [
        ('LONG', 'Long'),
        ('SHORT', 'Short'),
    ]
    
    TRADE_STATUS = [
        ('OPEN', 'Open'),
        ('CLOSED', 'Closed'),
    ]
    
    # Relationships
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trades')
    account = models.ForeignKey(TradingAccount, on_delete=models.CASCADE, related_name='trades')
    
    # Trade details
    symbol = models.CharField(max_length=20, help_text="Trading pair/symbol (e.g., EURUSD, BTCUSD)")
    direction = models.CharField(max_length=5, choices=TRADE_DIRECTION)
    status = models.CharField(max_length=10, choices=TRADE_STATUS, default='OPEN')
    
    # Position sizing
    position_size = models.DecimalField(max_digits=15, decimal_places=4, help_text="Lot size or quantity")
    
    # Entry details
    entry_price = models.DecimalField(max_digits=15, decimal_places=5)
    entry_date = models.DateTimeField()
    
    # Exit details
    exit_price = models.DecimalField(max_digits=15, decimal_places=5, blank=True, null=True)
    exit_date = models.DateTimeField(blank=True, null=True)
    
    # Risk management
    stop_loss = models.DecimalField(max_digits=15, decimal_places=5, blank=True, null=True)
    take_profit = models.DecimalField(max_digits=15, decimal_places=5, blank=True, null=True)
    risk_amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, 
                                      help_text="Amount risked on this trade (for R-multiple calculation)")
    
    # Financial details
    profit_loss = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    commission = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    swap = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    net_profit_loss = models.DecimalField(max_digits=15, decimal_places=2, blank=True, null=True)
    
    # Additional information
    notes = models.TextField(blank=True)
    tags = models.CharField(max_length=500, blank=True, help_text="Comma-separated tags")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # MT5 specific
    mt5_ticket = models.CharField(max_length=100, blank=True, null=True)
    
    class Meta:
        ordering = ['-entry_date']
    
    def __str__(self):
        return f"{self.symbol} - {self.direction} - {self.entry_date.strftime('%Y-%m-%d')}"
    
    def save(self, *args, **kwargs):
        """Calculate net profit/loss on save"""
        if self.profit_loss is not None:
            self.net_profit_loss = self.profit_loss - self.commission - self.swap
        super().save(*args, **kwargs)
    
    def calculate_profit_loss(self):
        """Calculate profit/loss for the trade"""
        if self.exit_price and self.entry_price:
            if self.direction == 'LONG':
                self.profit_loss = (self.exit_price - self.entry_price) * self.position_size
            else:  # SHORT
                self.profit_loss = (self.entry_price - self.exit_price) * self.position_size
        return self.profit_loss
    
    def close_trade(self, exit_price, exit_date):
        """Close the trade with exit details"""
        self.exit_price = exit_price
        self.exit_date = exit_date
        self.status = 'CLOSED'
        self.calculate_profit_loss()
        self.save()
    
    def calculate_r_multiple(self):
        """
        Calculate R-multiple (risk-reward ratio)
        R-multiple = Net P/L / Risk Amount
        Returns None if risk_amount is not set or is zero
        """
        if self.risk_amount and self.risk_amount > 0 and self.net_profit_loss is not None:
            return float(self.net_profit_loss) / float(self.risk_amount)
        return None
    
    def calculate_risk_from_stop_loss(self):
        """
        Auto-calculate risk amount based on stop loss and entry price
        Risk = |Entry Price - Stop Loss| * Position Size
        """
        if self.stop_loss and self.entry_price:
            price_diff = abs(float(self.entry_price) - float(self.stop_loss))
            self.risk_amount = price_diff * float(self.position_size)
            return self.risk_amount
        return None
