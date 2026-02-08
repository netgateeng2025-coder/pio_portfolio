from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path('', views.project_list, name='project_list'),
    path('project/<int:pk>/', views.project_detail, name='project_detail'),
    path('project/<int:pk>/update/', views.add_project_update, name='add_project_update'),
    path('project/<int:pk>/pdf/', views.project_pdf, name='project_pdf'),
    path('lan/', views.lan_projects, name='lan_projects'),
    path('cctv/', views.cctv_projects, name='cctv_projects'),
    path('projects-map/', views.projects_map, name='projects_map'),
    path('test-404/', views.test_404, name='test_404'),
    path('about/', views.about, name='about'),


    # Authentication
    path('login/', auth_views.LoginView.as_view(template_name='projects/account/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='login'), name='logout'),
]

# 404 handler should be set in main urls.py, not here!
# Do NOT put catch-all pattern here — it breaks static files, admin, media, etc.