from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path("map/", views.map_view, name="map_view"),
    path('register/tourist/', views.tourist_register, name='tourist_register'),
    path('register/driver/', views.driver_register, name='driver_register'),
    path('login/', views.user_login, name='login'),
   #path('profile/update/', views.update_driver_profile, name='update_driver_profile'),
    path("bookings/", views.user_booking, name="user_booking"),
    path("driver/<int:driver_id>/", views.driver_profile, name="driver_profile"),
    path("driver-bookings/", views.driver_booking, name="driver_booking"),
    path("logout/", views.user_logout, name="logout"),
     path("get-coordinates/", views.get_coordinates, name="get_coordinates"),
   path('confirm-booking/', views.confirm_booking, name='confirm_booking'),
   path("driver/dashboard/", views.driver_dashboard, name="driver_dashboard"),
   path("redirect/", views.post_login_redirect, name="post_login_redirect"),
   path('create-job-card/', views.create_job_card, name='create_job_card'),
   path('book-driver/<int:driver_id>/', views.book_driver, name='book_driver'),
  path('booking-confirmation/<int:booking_id>/', views.booking_confirmation, name='booking_confirmation'),
  path('booking/update/<int:booking_id>/', views.update_booking_status, name='update_booking_status'),



]



