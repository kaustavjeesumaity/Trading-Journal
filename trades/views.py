from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.utils import timezone
from datetime import timedelta
import csv
from .models import Trade
from .forms import TradeForm

@login_required
def trade_list(request):
    """List all trades for the current user"""
    trades = Trade.objects.filter(user=request.user).order_by('-entry_date')
    
    # Apply filters
    account_id = request.GET.get('account')
    symbol = request.GET.get('symbol')
    direction = request.GET.get('direction')
    status = request.GET.get('status')
    period = request.GET.get('period')
    
    if account_id:
        trades = trades.filter(account_id=account_id)
    
    if symbol:
        trades = trades.filter(symbol=symbol)
    
    if direction:
        trades = trades.filter(direction=direction)
    
    if status:
        trades = trades.filter(status=status)
    
    if period:
        if period == 'today':
            start_date = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
            trades = trades.filter(entry_date__gte=start_date)
        elif period.isdigit():
            days = int(period)
            start_date = timezone.now() - timedelta(days=days)
            trades = trades.filter(entry_date__gte=start_date)
    
    open_trades_count = trades.filter(status='OPEN').count()
    closed_trades_count = trades.filter(status='CLOSED').count()
    
    # Calculate win rate
    closed_trades = trades.filter(status='CLOSED')
    winning_trades = closed_trades.filter(net_profit_loss__gt=0).count()
    win_rate = (winning_trades / closed_trades_count * 100) if closed_trades_count > 0 else 0
    
    return render(request, 'trades/trade_list.html', {
        'trades': trades,
        'open_trades_count': open_trades_count,
        'closed_trades_count': closed_trades_count,
        'win_rate': round(win_rate, 2),
    })

@login_required
def trade_create(request):
    """Create a new trade"""
    if request.method == 'POST':
        form = TradeForm(request.POST, user=request.user)
        if form.is_valid():
            trade = form.save(commit=False)
            trade.user = request.user
            trade.save()
            messages.success(request, f'Trade for {trade.symbol} has been created successfully!')
            return redirect('trades:trade_detail', pk=trade.pk)
    else:
        form = TradeForm(user=request.user)
    
    return render(request, 'trades/trade_form.html', {'form': form})

@login_required
def trade_detail(request, pk):
    """View details of a specific trade"""
    trade = get_object_or_404(Trade, pk=pk, user=request.user)
    return render(request, 'trades/trade_detail.html', {'trade': trade})

@login_required
def trade_edit(request, pk):
    """Edit an existing trade"""
    trade = get_object_or_404(Trade, pk=pk, user=request.user)
    if request.method == 'POST':
        form = TradeForm(request.POST, instance=trade, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, f'Trade for {trade.symbol} has been updated successfully!')
            return redirect('trades:trade_detail', pk=trade.pk)
    else:
        form = TradeForm(instance=trade, user=request.user)
    
    return render(request, 'trades/trade_form.html', {'form': form, 'trade': trade})

@login_required
def trade_delete(request, pk):
    """Delete a trade"""
    trade = get_object_or_404(Trade, pk=pk, user=request.user)
    if request.method == 'POST':
        symbol = trade.symbol
        trade.delete()
        messages.success(request, f'Trade for {symbol} has been deleted.')
        return redirect('trades:trade_list')
    return render(request, 'trades/trade_confirm_delete.html', {'trade': trade})

@login_required
def export_trades_csv(request):
    """Export all trades to CSV"""
    trades = Trade.objects.filter(user=request.user).order_by('-entry_date')
    
    # Create the HttpResponse object with CSV header
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="trades_export.csv"'
    
    writer = csv.writer(response)
    
    # Write header row
    writer.writerow([
        'Date', 'Symbol', 'Direction', 'Status', 'Position Size',
        'Entry Price', 'Exit Price', 'Stop Loss', 'Take Profit',
        'Profit/Loss', 'Commission', 'Swap', 'Net P/L',
        'Risk Amount', 'R-Multiple', 'Account', 'Notes', 'Tags'
    ])
    
    # Write data rows
    for trade in trades:
        r_multiple = trade.calculate_r_multiple()
        writer.writerow([
            trade.entry_date.strftime('%Y-%m-%d %H:%M:%S'),
            trade.symbol,
            trade.direction,
            trade.status,
            trade.position_size,
            trade.entry_price,
            trade.exit_price or '',
            trade.stop_loss or '',
            trade.take_profit or '',
            trade.profit_loss or '',
            trade.commission,
            trade.swap,
            trade.net_profit_loss or '',
            trade.risk_amount or '',
            f'{r_multiple:.2f}R' if r_multiple is not None else '',
            trade.account.name,
            trade.notes,
            trade.tags
        ])
    
    return response
