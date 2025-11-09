from django import forms
from .models import TradingAccount


class TradingAccountForm(forms.ModelForm):
    """Form for creating and editing trading accounts"""
    
    class Meta:
        model = TradingAccount
        fields = (
            'name',
            'account_type',
            'broker',
            'initial_balance',
            'current_balance',
            'currency',
            'mt5_login',
            'mt5_password',
            'mt5_server',
            'notes'
        )
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., Live Trading Account, Demo Practice'
            }),
            'account_type': forms.Select(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'id': 'account-type-select'
            }),
            'broker': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., IC Markets, OANDA, Interactive Brokers'
            }),
            'initial_balance': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '10000.00',
                'step': '0.01',
                'min': '0'
            }),
            'current_balance': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': '10000.00',
                'step': '0.01',
                'min': '0'
            }),
            'currency': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'USD',
                'maxlength': '3'
            }),
            'mt5_login': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100 mt5-field',
                'placeholder': 'Your MT5 account login ID'
            }),
            'mt5_password': forms.PasswordInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100 mt5-field',
                'placeholder': 'Your MT5 password'
            }),
            'mt5_server': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100 mt5-field',
                'placeholder': 'e.g., ICMarkets-Demo01'
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'Additional notes about this account...',
                'rows': 4
            }),
        }

    def clean(self):
        """Custom validation for MT5 fields"""
        cleaned_data = super().clean()
        account_type = cleaned_data.get('account_type')
        mt5_login = cleaned_data.get('mt5_login')
        mt5_password = cleaned_data.get('mt5_password')
        mt5_server = cleaned_data.get('mt5_server')

        # If account type is MT5, require MT5 credentials
        if account_type == 'MT5':
            if not mt5_login:
                self.add_error('mt5_login', 'MT5 login is required for MT5 account type.')
            if not mt5_password:
                self.add_error('mt5_password', 'MT5 password is required for MT5 account type.')
            if not mt5_server:
                self.add_error('mt5_server', 'MT5 server is required for MT5 account type.')

        return cleaned_data

    def clean_currency(self):
        """Validate and uppercase currency code"""
        currency = self.cleaned_data.get('currency')
        if currency:
            return currency.upper()
        return currency

    def clean_current_balance(self):
        """Validate current balance is not negative"""
        current_balance = self.cleaned_data.get('current_balance')
        if current_balance and current_balance < 0:
            raise forms.ValidationError("Current balance cannot be negative.")
        return current_balance

    def clean_initial_balance(self):
        """Validate initial balance is positive"""
        initial_balance = self.cleaned_data.get('initial_balance')
        if initial_balance and initial_balance <= 0:
            raise forms.ValidationError("Initial balance must be greater than zero.")
        return initial_balance


class MT5AccountForm(forms.ModelForm):
    """Specialized form for MT5 accounts with required MT5 credentials"""
    
    class Meta:
        model = TradingAccount
        fields = (
            'name',
            'broker',
            'initial_balance',
            'current_balance',
            'currency',
            'mt5_login',
            'mt5_password',
            'mt5_server',
            'notes'
        )
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., MT5 Live Account'
            }),
            'broker': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'e.g., IC Markets, XM'
            }),
            'initial_balance': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'step': '0.01'
            }),
            'current_balance': forms.NumberInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'step': '0.01'
            }),
            'currency': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'USD',
                'maxlength': '3'
            }),
            'mt5_login': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'MT5 Login ID',
                'required': True
            }),
            'mt5_password': forms.PasswordInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'MT5 Password',
                'required': True
            }),
            'mt5_server': forms.TextInput(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'placeholder': 'MT5 Server',
                'required': True
            }),
            'notes': forms.Textarea(attrs={
                'class': 'w-full px-4 py-3 bg-slate-700 border border-slate-600 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 text-slate-100',
                'rows': 4
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Make MT5 fields required
        self.fields['mt5_login'].required = True
        self.fields['mt5_password'].required = True
        self.fields['mt5_server'].required = True

    def save(self, commit=True):
        """Override save to set account_type to MT5"""
        instance = super().save(commit=False)
        instance.account_type = 'MT5'
        if commit:
            instance.save()
        return instance
