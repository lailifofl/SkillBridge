from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('profile/', views.profile_view, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    path('opportunities/', views.opportunities_view, name='opportunities'),
    path(
    'opportunities/<int:vacancy_id>/',
    views.job_detail_view,
    name='job_detail'
),
    path(
    'opportunities/<int:vacancy_id>/apply/',
    views.apply_job_view,
    name='apply_job'
),
    path(
    'my-applications/',
    views.my_applications_view,
    name='my_applications'
),
    path('company-profile/', views.company_profile_view, name='company_profile'),
    path('company-vacancies/', views.company_vacancies_view, name='company_vacancies'),
    path('company-vacancies/add/', views.add_vacancy_view, name='add_vacancy'),
    path('company-vacancies/<int:vacancy_id>/edit/', views.edit_vacancy_view, name='edit_vacancy'),
    path('company-vacancies/<int:vacancy_id>/delete/', views.delete_vacancy_view, name='delete_vacancy'),
    path('company-applicants/', views.company_applicants_view, name='company_applicants'),
    path(
    'company-applicants/<int:application_id>/update-status/',
    views.update_application_status_view,
    name='update_application_status'
),
    path(
    'company-applicants/<int:application_id>/detail/',
    views.applicant_detail_view,
    name='applicant_detail'
),
    path('notifications/', views.notifications_view, name='notifications'),
    path('training/', views.training_view, name='training'),
]