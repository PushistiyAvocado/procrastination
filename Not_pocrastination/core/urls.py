from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('formats/', views.formats, name='formats'),
    path('online-work/', views.online_work, name='online_work'),
    path('individual-work/', views.individual_work, name='individual_work'),
    path('seminars/', views.seminars, name='seminars'),
    path('field-specialist/', views.field_specialist, name='field_specialist'),
    path('knowledge/', views.knowledge, name='knowledge'),
    path('knowledge/<slug:slug>/', views.article_detail, name='article_detail'),
    path('blog/', views.blog, name='blog'),
    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
    path('application/', views.application, name='application'),
    path('privacy/', views.privacy, name='privacy'),
]
