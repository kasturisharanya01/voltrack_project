from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    
    
    path('dashboard/', views.dashboard, name='dashboard'),
    path('add-appliance/', views.add_appliance, name='add_appliance'),
    path('edit-appliance/<int:appliance_id>/', views.edit_appliance, name='edit_appliance'),
    path('delete-appliance/<int:appliance_id>/', views.delete_appliance, name='delete_appliance'),
    path('suggest-watts/', views.suggest_watts, name='suggest_watts'),
    
    path('analysis/', views.analysis, name='analysis'),
    path('tips/', views.tips, name='tips'),
    
    path('report/', views.report, name='report'),
    path('report/download/', views.download_report, name='download_report'),
]
