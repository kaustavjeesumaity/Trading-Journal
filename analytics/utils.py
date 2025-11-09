"""Utility functions for analytics calculations"""
from django.db.models import Sum, Avg, Count, Q, F, Max, Min
from django.utils import timezone
from decimal import Decimal
from datetime import timedelta
import math


class TradingAnalytics:
    """Calculate advanced trading metrics and statistics"""
    
    def __init__(self, user, start_date=None, end_date=None, account=None):
        """
        Initialize analytics calculator
        
        Args:
            user: User object
            start_date: Filter trades from this date (optional)
            end_date: Filter trades to this date (optional)
            account: Filter by trading account (optional)
        """
        self.user = user
        self.start_date = start_date
        self.end_date = end_date
        self.account = account
    
    def get_trades_queryset(self):
        """Get filtered trades queryset"""
        from trades.models import Trade
        
        trades = Trade.objects.filter(user=self.user)
        
        if self.account:
            trades = trades.filter(account=self.account)
        
        if self.start_date:
            trades = trades.filter(entry_date__gte=self.start_date)
        
        if self.end_date:
            trades = trades.filter(entry_date__lte=self.end_date)
        
        return trades.select_related('account')
    
    def get_basic_stats(self):
        """Calculate basic trading statistics"""
        trades = self.get_trades_queryset()
        
        total_trades = trades.count()
        if total_trades == 0:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'breakeven_trades': 0,
                'win_rate': 0,
                'total_profit': 0,
                'total_loss': 0,
                'net_profit': 0,
                'average_win': 0,
                'average_loss': 0,
                'largest_win': 0,
                'largest_loss': 0,
                'profit_factor': 0,
                'average_trade': 0,
                'average_r_multiple': 0,
                'total_r_multiple': 0,
            }
        
        winning_trades = trades.filter(net_profit_loss__gt=0)
        losing_trades = trades.filter(net_profit_loss__lt=0)
        breakeven_trades = trades.filter(net_profit_loss=0)
        
        total_profit = float(winning_trades.aggregate(Sum('net_profit_loss'))['net_profit_loss__sum'] or 0)
        total_loss = abs(float(losing_trades.aggregate(Sum('net_profit_loss'))['net_profit_loss__sum'] or 0))
        net_profit = total_profit - total_loss
        
        win_count = winning_trades.count()
        loss_count = losing_trades.count()
        
        # Calculate R-multiple statistics
        r_multiples = []
        for trade in trades:
            r_mult = trade.calculate_r_multiple()
            if r_mult is not None:
                r_multiples.append(r_mult)
        
        average_r = sum(r_multiples) / len(r_multiples) if r_multiples else 0
        total_r = sum(r_multiples) if r_multiples else 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': win_count,
            'losing_trades': loss_count,
            'breakeven_trades': breakeven_trades.count(),
            'win_rate': (win_count / total_trades * 100) if total_trades > 0 else 0,
            'total_profit': total_profit,
            'total_loss': total_loss,
            'net_profit': net_profit,
            'average_win': (total_profit / win_count) if win_count > 0 else 0,
            'average_loss': (total_loss / loss_count) if loss_count > 0 else 0,
            'largest_win': float(winning_trades.aggregate(Max('net_profit_loss'))['net_profit_loss__max'] or 0),
            'largest_loss': float(losing_trades.aggregate(Min('net_profit_loss'))['net_profit_loss__min'] or 0),
            'profit_factor': (total_profit / total_loss) if total_loss > 0 else 0,
            'average_trade': (net_profit / total_trades) if total_trades > 0 else 0,
            'average_r_multiple': float(average_r),
            'total_r_multiple': float(total_r),
        }
    
    def get_expectancy(self):
        """
        Calculate expectancy (average amount you can expect to win per trade)
        Formula: (Win% × Average Win) - (Loss% × Average Loss)
        """
        stats = self.get_basic_stats()
        
        if stats['total_trades'] == 0:
            return 0
        
        win_rate = stats['win_rate'] / 100
        loss_rate = 1 - win_rate
        
        expectancy = (win_rate * stats['average_win']) - (loss_rate * stats['average_loss'])
        return float(expectancy)
    
    def get_sharpe_ratio(self, risk_free_rate=0.02):
        """
        Calculate Sharpe Ratio (risk-adjusted return)
        Formula: (Average Return - Risk Free Rate) / Standard Deviation of Returns
        
        Args:
            risk_free_rate: Annual risk-free rate (default 2% = 0.02)
        """
        trades = self.get_trades_queryset()
        
        if trades.count() < 2:
            return 0
        
        # Get all P/L values and convert to float
        returns = [float(r) for r in trades.values_list('net_profit_loss', flat=True) if r is not None]
        
        if not returns:
            return 0
        
        # Calculate average return
        avg_return = sum(returns) / len(returns)
        
        # Calculate standard deviation
        variance = sum((r - avg_return) ** 2 for r in returns) / len(returns)
        std_dev = math.sqrt(variance)
        
        if std_dev == 0:
            return 0
        
        # Annualized Sharpe Ratio (assuming daily trading)
        sharpe = (avg_return - (risk_free_rate / 252)) / std_dev
        return float(sharpe * math.sqrt(252))  # Annualize
    
    def get_max_drawdown(self):
        """
        Calculate maximum drawdown (largest peak-to-trough decline)
        Returns: {
            'max_drawdown': float,
            'max_drawdown_percent': float,
            'current_drawdown': float,
            'current_drawdown_percent': float
        }
        """
        trades = self.get_trades_queryset().order_by('exit_date')
        
        if not trades.exists():
            return {
                'max_drawdown': 0,
                'max_drawdown_percent': 0,
                'current_drawdown': 0,
                'current_drawdown_percent': 0,
            }
        
        # Calculate cumulative P/L
        cumulative_pl = []
        running_total = 0
        
        for trade in trades:
            running_total += float(trade.net_profit_loss or 0)
            cumulative_pl.append(running_total)
        
        if not cumulative_pl:
            return {
                'max_drawdown': 0,
                'max_drawdown_percent': 0,
                'current_drawdown': 0,
                'current_drawdown_percent': 0,
            }
        
        # Calculate drawdowns
        max_drawdown = 0
        max_drawdown_percent = 0
        peak = cumulative_pl[0]
        
        for value in cumulative_pl:
            if value > peak:
                peak = value
            
            drawdown = peak - value
            if drawdown > max_drawdown:
                max_drawdown = drawdown
                if peak != 0:
                    max_drawdown_percent = (drawdown / abs(peak)) * 100
        
        # Current drawdown
        current_peak = max(cumulative_pl)
        current_value = cumulative_pl[-1]
        current_drawdown = current_peak - current_value
        current_drawdown_percent = (current_drawdown / abs(current_peak) * 100) if current_peak != 0 else 0
        
        return {
            'max_drawdown': float(max_drawdown),
            'max_drawdown_percent': float(max_drawdown_percent),
            'current_drawdown': float(current_drawdown),
            'current_drawdown_percent': float(current_drawdown_percent),
        }
    
    def get_equity_curve(self):
        """
        Get equity curve data for charting
        Returns: List of {'date': date, 'balance': float, 'profit_loss': float}
        """
        trades = self.get_trades_queryset().order_by('exit_date')
        
        equity_data = []
        running_balance = 0
        
        for trade in trades:
            running_balance += float(trade.net_profit_loss or 0)
            equity_data.append({
                'date': trade.exit_date.strftime('%Y-%m-%d') if trade.exit_date else trade.entry_date.strftime('%Y-%m-%d'),
                'balance': running_balance,
                'profit_loss': float(trade.net_profit_loss or 0),
                'symbol': trade.symbol,
            })
        
        return equity_data
    
    def get_performance_by_symbol(self):
        """Get performance breakdown by trading symbol"""
        trades = self.get_trades_queryset()
        
        symbols = trades.values('symbol').annotate(
            trade_count=Count('id'),
            total_pl=Sum('net_profit_loss'),
            avg_pl=Avg('net_profit_loss'),
            win_count=Count('id', filter=Q(net_profit_loss__gt=0)),
            loss_count=Count('id', filter=Q(net_profit_loss__lt=0)),
        ).order_by('-total_pl')
        
        result = []
        for symbol in symbols:
            total_trades = symbol['trade_count']
            win_rate = (symbol['win_count'] / total_trades * 100) if total_trades > 0 else 0
            
            result.append({
                'symbol': symbol['symbol'],
                'trades': total_trades,
                'total_pl': float(symbol['total_pl'] or 0),
                'avg_pl': float(symbol['avg_pl'] or 0),
                'wins': symbol['win_count'],
                'losses': symbol['loss_count'],
                'win_rate': win_rate,
            })
        
        return result
    
    def get_performance_by_weekday(self):
        """Get performance breakdown by day of week"""
        from django.db.models.functions import ExtractWeekDay
        
        trades = self.get_trades_queryset()
        
        weekdays = trades.annotate(
            weekday=ExtractWeekDay('entry_date')
        ).values('weekday').annotate(
            trade_count=Count('id'),
            total_pl=Sum('net_profit_loss'),
            avg_pl=Avg('net_profit_loss'),
            win_count=Count('id', filter=Q(net_profit_loss__gt=0)),
        ).order_by('weekday')
        
        day_names = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday']
        
        result = []
        for day in weekdays:
            total_trades = day['trade_count']
            win_rate = (day['win_count'] / total_trades * 100) if total_trades > 0 else 0
            
            result.append({
                'weekday': day_names[day['weekday'] - 1],
                'trades': total_trades,
                'total_pl': float(day['total_pl'] or 0),
                'avg_pl': float(day['avg_pl'] or 0),
                'win_rate': win_rate,
            })
        
        return result
    
    def get_performance_by_hour(self):
        """Get performance breakdown by hour of day"""
        from django.db.models.functions import ExtractHour
        
        trades = self.get_trades_queryset()
        
        hours = trades.annotate(
            hour=ExtractHour('entry_date')
        ).values('hour').annotate(
            trade_count=Count('id'),
            total_pl=Sum('net_profit_loss'),
            avg_pl=Avg('net_profit_loss'),
            win_count=Count('id', filter=Q(net_profit_loss__gt=0)),
        ).order_by('hour')
        
        result = []
        for hour in hours:
            total_trades = hour['trade_count']
            win_rate = (hour['win_count'] / total_trades * 100) if total_trades > 0 else 0
            
            result.append({
                'hour': hour['hour'],
                'trades': total_trades,
                'total_pl': float(hour['total_pl'] or 0),
                'avg_pl': float(hour['avg_pl'] or 0),
                'win_rate': win_rate,
            })
        
        return result
    
    def get_monthly_performance(self):
        """Get performance breakdown by month"""
        from django.db.models.functions import TruncMonth
        
        trades = self.get_trades_queryset()
        
        months = trades.annotate(
            month=TruncMonth('entry_date')
        ).values('month').annotate(
            trade_count=Count('id'),
            total_pl=Sum('net_profit_loss'),
            avg_pl=Avg('net_profit_loss'),
            win_count=Count('id', filter=Q(net_profit_loss__gt=0)),
        ).order_by('month')
        
        result = []
        for month in months:
            total_trades = month['trade_count']
            win_rate = (month['win_count'] / total_trades * 100) if total_trades > 0 else 0
            
            result.append({
                'month': month['month'].strftime('%Y-%m'),
                'trades': total_trades,
                'total_pl': float(month['total_pl'] or 0),
                'avg_pl': float(month['avg_pl'] or 0),
                'win_rate': win_rate,
            })
        
        return result
    
    def get_all_analytics(self):
        """Get all analytics data in one call"""
        return {
            'basic_stats': self.get_basic_stats(),
            'expectancy': self.get_expectancy(),
            'sharpe_ratio': self.get_sharpe_ratio(),
            'drawdown': self.get_max_drawdown(),
            'equity_curve': self.get_equity_curve(),
            'by_symbol': self.get_performance_by_symbol(),
            'by_weekday': self.get_performance_by_weekday(),
            'by_hour': self.get_performance_by_hour(),
            'by_month': self.get_monthly_performance(),
        }
