from django.urls import path
from . import views

app_name = 'study_materials'

urlpatterns = [
    path('', views.material_list, name='list'),
    path('upload/', views.material_upload, name='upload'),
    path('<int:pk>/', views.material_detail, name='detail'),
    path('<int:pk>/download/', views.material_download, name='download'),
    path('<int:pk>/delete/', views.material_delete, name='delete'),
]
