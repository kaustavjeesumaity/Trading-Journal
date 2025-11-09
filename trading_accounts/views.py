from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from .models import TradingAccount
from .forms import TradingAccountForm

@login_required
def account_list(request):
    """List all trading accounts for the current user"""
    accounts = TradingAccount.objects.filter(user=request.user)
    
    # Calculate summary statistics
    total_balance = accounts.aggregate(Sum('current_balance'))['current_balance__sum'] or 0
    mt5_count = accounts.filter(account_type='MT5').count()
    mt4_count = accounts.filter(account_type='MT4').count()
    
    return render(request, 'trading_accounts/account_list.html', {
        'accounts': accounts,
        'total_balance': total_balance,
        'mt5_count': mt5_count,
        'mt4_count': mt4_count
    })

@login_required
def account_create(request):
    """Create a new trading account"""
    if request.method == 'POST':
        form = TradingAccountForm(request.POST)
        if form.is_valid():
            account = form.save(commit=False)
            account.user = request.user
            account.save()
            messages.success(request, f'Trading account "{account.name}" has been created successfully!')
            return redirect('trading_accounts:account_detail', pk=account.pk)
    else:
        form = TradingAccountForm()
    
    return render(request, 'trading_accounts/account_form.html', {'form': form})

@login_required
def account_detail(request, pk):
    """View details of a specific trading account"""
    account = get_object_or_404(TradingAccount, pk=pk, user=request.user)
    return render(request, 'trading_accounts/account_detail.html', {'account': account})

@login_required
def account_edit(request, pk):
    """Edit an existing trading account"""
    account = get_object_or_404(TradingAccount, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TradingAccountForm(request.POST, instance=account)
        if form.is_valid():
            form.save()
            messages.success(request, f'Trading account "{account.name}" has been updated successfully!')
            return redirect('trading_accounts:account_detail', pk=account.pk)
    else:
        form = TradingAccountForm(instance=account)
    
    return render(request, 'trading_accounts/account_form.html', {'form': form, 'account': account})

@login_required
def account_delete(request, pk):
    """Delete a trading account"""
    account = get_object_or_404(TradingAccount, pk=pk, user=request.user)
    if request.method == 'POST':
        account_name = account.name
        account.delete()
        messages.success(request, f'Account "{account_name}" has been deleted.')
        return redirect('trading_accounts:account_list')
    return render(request, 'trading_accounts/account_confirm_delete.html', {'account': account})
