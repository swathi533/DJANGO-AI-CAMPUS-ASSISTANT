from django.urls import path
from . import views

app_name = 'lost_found'

urlpatterns = [
    path('', views.lost_found_list, name='list'),
    path('report-lost/', views.report_lost, name='report_lost'),
    path('report-found/', views.report_found, name='report_found'),
    path('lost/<int:pk>/', views.lost_item_detail, name='lost_detail'),
    path('found/<int:pk>/', views.found_item_detail, name='found_detail'),
    path('claim/<str:item_type>/<int:pk>/', views.mark_as_claimed, name='mark_claimed'),
]
