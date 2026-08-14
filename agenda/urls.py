# agenda/urls.py
from django.urls import path
from . import views, api

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('kalender/', views.kalender_view, name='kalender'),
    
    path('api/ekstrak-pdf/', api.api_ekstrak_pdf, name='api_ekstrak_pdf'),
    path('api/simpan-agenda/', api.api_simpan_agenda, name='api_simpan_agenda'),
    path('api/edit-agenda/<int:id>/', api.api_edit_agenda, name='api_edit_agenda'),
    path('api/hapus-agenda/<int:id>/', api.api_hapus_agenda, name='api_hapus_agenda'),
]