
from django.urls import path
from . import views

app_name = 'core'

from .views import CustomLoginView



urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('request-demo/', views.request_demo, name='request_demo'),
    path('generate-report/', views.generate_report_csv, name='generate_report'),
    path('api/notifications/', views.notifications_api, name='notifications_api'),
    path("login/", CustomLoginView.as_view(), name="login"),
     path("site/forms/", views.submit_site_report, name="form"),
     path("admin-dashboard/", views.admin_dashboard, name="admin_dashboard"),
     path("site/forms/", views.submit_site_report, name="submit_report"),
    path("report/<int:report_id>/download/", views.download_report_pdf, name="download_report"),
    
    path("manager/", views.manager_dashboard, name="manager_dashboard"),
    path("api/manager/reports/", views.manager_reports_api, name="manager_reports_api"),
    path("api/manager/reports/<int:report_id>/", views.manager_report_detail_api, name="manager_report_detail_api"),
    path("api/manager/reports/<int:report_id>/delete/", views.manager_report_delete, name="manager_report_delete"),
    path("reports/<int:report_id>/download/", views.manager_report_download, name="manager_report_download"),

    path("logout/", views.logout_view, name="logout"),
]
