from django.urls import path
from . import views

app_name = 'leave'

urlpatterns = [
    path('', views.leave_list, name='list'),
    path('apply/', views.leave_create, name='apply'),
    path('<int:pk>/', views.leave_detail, name='detail'),
    path('<int:pk>/approve/', views.leave_approve, name='approve'),
]
