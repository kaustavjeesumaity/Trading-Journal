from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Q
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from datetime import timedelta
from trades.models import Trade
from trading_accounts.models import TradingAccount
from observations.models import Observation
from .utils import TradingAnalytics
import csv

def home(request):
    """Home page view"""
    return render(request, 'analytics/home.html')

@login_required
def dashboard(request):
    """Main dashboard view"""
    # Get user's trading accounts
    accounts = TradingAccount.objects.filter(user=request.user)
    
    # Get recent trades
    recent_trades = Trade.objects.filter(user=request.user).order_by('-entry_date')[:10]
    
    # Get recent observations
    recent_observations = Observation.objects.filter(user=request.user)[:5]
    
    # Calculate statistics
    total_trades = Trade.objects.filter(user=request.user).count()
    closed_trades = Trade.objects.filter(user=request.user, status='CLOSED')
    
    winning_trades = closed_trades.filter(net_profit_loss__gt=0).count()
    losing_trades = closed_trades.filter(net_profit_loss__lt=0).count()
    
    total_profit = closed_trades.aggregate(
        total=Sum('net_profit_loss')
    )['total'] or 0
    
    win_rate = (winning_trades / closed_trades.count() * 100) if closed_trades.count() > 0 else 0
    
    context = {
        'accounts': accounts,
        'recent_trades': recent_trades,
        'recent_observations': recent_observations,
        'total_trades': total_trades,
        'winning_trades': winning_trades,
        'losing_trades': losing_trades,
        'total_profit': total_profit,
        'win_rate': round(win_rate, 2),
    }
    
    return render(request, 'analytics/dashboard.html', context)

@login_required
def analytics(request):
    """Advanced analytics view with comprehensive metrics"""
    # Get filter parameters
    account_id = request.GET.get('account')
    period = request.GET.get('period', '30')  # Default 30 days
    
    # Calculate date range
    try:
        days = int(period) if period != 'all' else None
    except ValueError:
        days = 30
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days) if days else None
    
    # Get account filter
    account = None
    if account_id:
        try:
            account = TradingAccount.objects.get(id=account_id, user=request.user)
        except TradingAccount.DoesNotExist:
            pass
    
    # Calculate analytics
    analytics_calc = TradingAnalytics(
        user=request.user,
        start_date=start_date,
        end_date=end_date,
        account=account
    )
    
    data = analytics_calc.get_all_analytics()
    
    # Get user's trading accounts for filter
    accounts = TradingAccount.objects.filter(user=request.user)
    
    context = {
        'analytics': data,
        'accounts': accounts,
        'selected_account': account,
        'selected_period': period,
    }
    
    return render(request, 'analytics/analytics.html', context)


@login_required
def analytics_api(request):
    """API endpoint for analytics data (JSON)"""
    # Get filter parameters
    account_id = request.GET.get('account')
    period = request.GET.get('period', '30')
    
    # Calculate date range
    try:
        days = int(period) if period != 'all' else None
    except ValueError:
        days = 30
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days) if days else None
    
    # Get account filter
    account = None
    if account_id:
        try:
            account = TradingAccount.objects.get(id=account_id, user=request.user)
        except TradingAccount.DoesNotExist:
            pass
    
    # Calculate analytics
    analytics_calc = TradingAnalytics(
        user=request.user,
        start_date=start_date,
        end_date=end_date,
        account=account
    )
    
    data = analytics_calc.get_all_analytics()
    
    return JsonResponse(data, safe=False)

@login_required
def export_analytics_csv(request):
    """Export analytics summary to CSV"""
    # Get filter parameters
    account_id = request.GET.get('account')
    period = request.GET.get('period', '30')
    
    # Calculate date range
    try:
        days = int(period) if period != 'all' else None
    except ValueError:
        days = 30
    
    end_date = timezone.now()
    start_date = end_date - timedelta(days=days) if days else None
    
    # Get account filter
    account = None
    if account_id:
        try:
            account = TradingAccount.objects.get(id=account_id, user=request.user)
        except TradingAccount.DoesNotExist:
            pass
    
    # Calculate analytics
    analytics_calc = TradingAnalytics(
        user=request.user,
        start_date=start_date,
        end_date=end_date,
        account=account
    )
    
    data = analytics_calc.get_all_analytics()
    
    # Create CSV response
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="analytics_report.csv"'
    
    writer = csv.writer(response)
    
    # Basic Stats Section
    writer.writerow(['BASIC STATISTICS'])
    writer.writerow(['Metric', 'Value'])
    writer.writerow(['Total Trades', data['basic_stats']['total_trades']])
    writer.writerow(['Winning Trades', data['basic_stats']['winning_trades']])
    writer.writerow(['Losing Trades', data['basic_stats']['losing_trades']])
    writer.writerow(['Win Rate', f"{data['basic_stats']['win_rate']:.2f}%"])
    writer.writerow(['Total Profit', f"${data['basic_stats']['total_profit']:.2f}"])
    writer.writerow(['Total Loss', f"${data['basic_stats']['total_loss']:.2f}"])
    writer.writerow(['Net Profit', f"${data['basic_stats']['net_profit']:.2f}"])
    writer.writerow(['Average Win', f"${data['basic_stats']['average_win']:.2f}"])
    writer.writerow(['Average Loss', f"${data['basic_stats']['average_loss']:.2f}"])
    writer.writerow(['Largest Win', f"${data['basic_stats']['largest_win']:.2f}"])
    writer.writerow(['Largest Loss', f"${data['basic_stats']['largest_loss']:.2f}"])
    writer.writerow(['Profit Factor', f"{data['basic_stats']['profit_factor']:.2f}"])
    writer.writerow(['Average R-Multiple', f"{data['basic_stats']['average_r_multiple']:.2f}R"])
    writer.writerow([])
    
    # Advanced Metrics Section
    writer.writerow(['ADVANCED METRICS'])
    writer.writerow(['Metric', 'Value'])
    writer.writerow(['Sharpe Ratio', f"{data['sharpe_ratio']:.2f}"])
    writer.writerow(['Expectancy', f"${data['expectancy']:.2f}"])
    writer.writerow(['Max Drawdown', f"${data['drawdown']['max_drawdown']:.2f} ({data['drawdown']['max_drawdown_percent']:.2f}%)"])
    writer.writerow(['Current Drawdown', f"${data['drawdown']['current_drawdown']:.2f} ({data['drawdown']['current_drawdown_percent']:.2f}%)"])
    writer.writerow([])
    
    # Performance by Symbol
    writer.writerow(['PERFORMANCE BY SYMBOL'])
    writer.writerow(['Symbol', 'Trades', 'Total P/L', 'Avg P/L', 'Win Rate'])
    for item in data['by_symbol']:
        writer.writerow([
            item['symbol'],
            item['trades'],
            f"${item['total_pl']:.2f}",
            f"${item['avg_pl']:.2f}",
            f"{item['win_rate']:.2f}%"
        ])
    writer.writerow([])
    
    # Performance by Weekday
    writer.writerow(['PERFORMANCE BY WEEKDAY'])
    writer.writerow(['Day', 'Trades', 'Total P/L', 'Avg P/L', 'Win Rate'])
    for item in data['by_weekday']:
        writer.writerow([
            item['weekday'],
            item['trades'],
            f"${item['total_pl']:.2f}",
            f"${item['avg_pl']:.2f}",
            f"{item['win_rate']:.2f}%"
        ])
    writer.writerow([])
    
    # Monthly Performance
    writer.writerow(['MONTHLY PERFORMANCE'])
    writer.writerow(['Month', 'Trades', 'Total P/L', 'Avg P/L', 'Win Rate'])
    for item in data['by_month']:
        writer.writerow([
            item['month'],
            item['trades'],
            f"${item['total_pl']:.2f}",
            f"${item['avg_pl']:.2f}",
            f"{item['win_rate']:.2f}%"
        ])
    
    return response
