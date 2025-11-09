from django.urls import path
from . import views

app_name = 'observations'

urlpatterns = [
    path('', views.observation_list, name='observation_list'),
    path('create/', views.observation_create, name='observation_create'),
    path('<int:pk>/', views.observation_detail, name='observation_detail'),
    path('<int:pk>/edit/', views.observation_edit, name='observation_edit'),
    path('<int:pk>/delete/', views.observation_delete, name='observation_delete'),
    path('<int:pk>/add-event/', views.event_create, name='event_create'),
]
