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
    path('knowledge/books/<slug:slug>/', views.book_detail, name='book_detail'),
    path('knowledge/<slug:slug>/', views.article_detail, name='article_detail'),
    path('blog/', views.blog, name='blog'),
    path('about/', views.about, name='about'),
    path('contacts/', views.contacts, name='contacts'),
    path('application/', views.application, name='application'),
    path('privacy/', views.privacy, name='privacy'),
    path('pricing/', views.pricing, name='pricing'),
    path('price/', views.pricing, name='price'),
    path('prices/', views.pricing, name='prices'),
    path('cost/', views.pricing, name='cost'),
    path('terms/', views.pricing, name='terms'),
    path('pricing-and-terms/', views.pricing, name='pricing_and_terms'),
    path('stoimost/', views.pricing, name='stoimost'),
    path('stoimost-i-usloviya/', views.pricing, name='stoimost_i_usloviya'),
]
