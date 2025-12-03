from django.urls import path
from . import views


app_name = 'booking'


urlpatterns = [
    path('', views.index, name='index'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('search/', views.search_trains, name='search'),
    path('train/<int:train_id>/', views.train_detail, name='train_detail'),
    path('seat/<int:train_class_id>/', views.seat_selection, name='seat_selection'),
    path('passenger/<int:train_class_id>/', views.passenger_details, name='passenger_details'),
    path('payment/<int:booking_id>/', views.payment_page, name='payment'),
    path('payment/success/<int:booking_id>/', views.payment_success, name='payment_success'),
    path('ticket/<uuid:booking_id>/', views.ticket_view, name='ticket'),
]