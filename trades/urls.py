from django.urls import path
from . import views

app_name = 'trades'

urlpatterns = [
    path('', views.trade_list, name='trade_list'),
    path('create/', views.trade_create, name='trade_create'),
    path('<int:pk>/', views.trade_detail, name='trade_detail'),
    path('<int:pk>/edit/', views.trade_edit, name='trade_edit'),
    path('<int:pk>/delete/', views.trade_delete, name='trade_delete'),
    path('export/csv/', views.export_trades_csv, name='export_csv'),
]
