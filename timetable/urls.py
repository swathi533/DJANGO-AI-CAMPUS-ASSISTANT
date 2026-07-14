from django.urls import path
from . import views

app_name = 'timetable'

urlpatterns = [
    path('', views.timetable_list, name='list'),
    path('create/', views.timetable_create, name='create'),
    path('edit/<int:pk>/', views.timetable_edit, name='edit'),
    path('delete/<int:pk>/', views.timetable_delete, name='delete'),
]
