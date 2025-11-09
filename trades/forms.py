from django import forms
from .models import Trade
from trading_accounts.models import TradingAccount

# Common trading symbols
COMMON_SYMBOLS = [
    ('EURUSD', 'EUR/USD - Euro / US Dollar'),
    ('GBPUSD', 'GBP/USD - British Pound / US Dollar'),
    ('USDJPY', 'USD/JPY - US Dollar / Japanese Yen'),
    ('USDCHF', 'USD/CHF - US Dollar / Swiss Franc'),
    ('AUDUSD', 'AUD/USD - Australian Dollar / US Dollar'),
    ('USDCAD', 'USD/CAD - US Dollar / Canadian Dollar'),
    ('NZDUSD', 'NZD/USD - New Zealand Dollar / US Dollar'),
    ('EURGBP', 'EUR/GBP - Euro / British Pound'),
    ('EURJPY', 'EUR/JPY - Euro / Japanese Yen'),
    ('GBPJPY', 'GBP/JPY - British Pound / Japanese Yen'),
    ('XAUUSD', 'XAU/USD - Gold'),
    ('XAGUSD', 'XAG/USD - Silver'),
    ('BTCUSD', 'BTC/USD - Bitcoin'),
    ('ETHUSD', 'ETH/USD - Ethereum'),
    ('US30', 'US30 - Dow Jones'),
    ('US100', 'US100 - NASDAQ'),
    ('US500', 'US500 - S&P 500'),
    ('AAPL', 'AAPL - Apple Inc.'),
    ('GOOGL', 'GOOGL - Alphabet Inc.'),
    ('MSFT', 'MSFT - Microsoft Corp.'),
    ('AMZN', 'AMZN - Amazon.com Inc.'),
    ('TSLA', 'TSLA - Tesla Inc.'),
    ('OTHER', 'Other (Custom Symbol)'),
]


class TradeForm(forms.ModelForm):
    """Form for creating and editing trades"""
    
    # Override symbol field to use choices
    symbol = forms.ChoiceField(
        choices=COMMON_SYMBOLS,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 bg-slate-50 dark:bg-slate-700 border border-slate-300 dark:border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-900 dark:text-slate-100 transition-colors'
        })
    )
    
    class Meta:
        model = Trade
        fields = (
            'account',
            'symbol',
            'direction',
            'position_size',
            'entry_price',
            'entry_date',
            'exit_price',
            'exit_date',
            'stop_loss',
            'take_profit',
            'commission',
            'swap',
            'status',
            'notes'
        )
        widgets = {
            'account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'symbol': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'direction': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'position_size': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '1.00',
                'step': '0.01',
                'min': '0.01'
            }),
            'entry_price': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '1.08500',
                'step': '0.00001'
            }),
            'entry_date': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'type': 'datetime-local'
            }),
            'exit_price': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '1.09000',
                'step': '0.00001'
            }),
            'exit_date': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'type': 'datetime-local'
            }),
            'stop_loss': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '1.08000',
                'step': '0.00001'
            }),
            'take_profit': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '1.10000',
                'step': '0.00001'
            }),
            'commission': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0'
            }),
            'swap': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '0.00',
                'step': '0.01'
            }),
            'status': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'Describe your trade setup, strategy, market conditions, or any other relevant information...',
                'rows': 4
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        # Filter accounts to only show user's accounts
        if user:
            self.fields['account'].queryset = TradingAccount.objects.filter(user=user)
        
        # Set default values for optional fields
        if not self.instance.pk:
            self.fields['commission'].initial = 0
            self.fields['swap'].initial = 0
            self.fields['status'].initial = 'OPEN'

    def clean(self):
        """Custom validation for trade data"""
        cleaned_data = super().clean()
        entry_price = cleaned_data.get('entry_price')
        exit_price = cleaned_data.get('exit_price')
        entry_date = cleaned_data.get('entry_date')
        exit_date = cleaned_data.get('exit_date')
        status = cleaned_data.get('status')
        position_size = cleaned_data.get('position_size')

        # Validate exit date is after entry date
        if entry_date and exit_date and exit_date < entry_date:
            self.add_error('exit_date', 'Exit date must be after entry date.')

        # If status is CLOSED, require exit price and date
        if status == 'CLOSED':
            if not exit_price:
                self.add_error('exit_price', 'Exit price is required for closed trades.')
            if not exit_date:
                self.add_error('exit_date', 'Exit date is required for closed trades.')

        # Validate position size is positive
        if position_size and position_size <= 0:
            self.add_error('position_size', 'Position size must be greater than zero.')

        # Validate entry price is positive
        if entry_price and entry_price <= 0:
            self.add_error('entry_price', 'Entry price must be greater than zero.')

        # Validate exit price is positive (if provided)
        if exit_price and exit_price <= 0:
            self.add_error('exit_price', 'Exit price must be greater than zero.')

        return cleaned_data

    def clean_symbol(self):
        """Uppercase the symbol"""
        symbol = self.cleaned_data.get('symbol')
        if symbol:
            return symbol.upper()
        return symbol

    def save(self, commit=True):
        """Override save to set user and calculate P/L"""
        instance = super().save(commit=False)
        
        # Calculate profit/loss if exit price is set
        if instance.exit_price:
            instance.calculate_profit_loss()
            # net_profit_loss is calculated in model's save() method
        
        if commit:
            instance.save()
        
        return instance


class QuickTradeForm(forms.ModelForm):
    """Simplified form for quick trade entry"""
    
    # Override symbol field to use choices
    symbol = forms.ChoiceField(
        choices=COMMON_SYMBOLS,
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-3 bg-slate-50 dark:bg-slate-700 border border-slate-300 dark:border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-900 dark:text-slate-100 transition-colors'
        })
    )
    
    class Meta:
        model = Trade
        fields = (
            'account',
            'symbol',
            'direction',
            'position_size',
            'entry_price',
            'entry_date'
        )
        widgets = {
            'account': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'symbol': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'direction': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100'
            }),
            'position_size': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'step': '0.01'
            }),
            'entry_price': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'step': '0.00001'
            }),
            'entry_date': forms.DateTimeInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'type': 'datetime-local'
            }),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        
        if user:
            self.fields['account'].queryset = TradingAccount.objects.filter(user=user)

    def save(self, commit=True):
        """Set default values for optional fields"""
        instance = super().save(commit=False)
        instance.commission = 0
        instance.swap = 0
        instance.status = 'OPEN'
        
        if commit:
            instance.save()
        
        return instance
