from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("order/<int:machine_id>/", views.order_machine, name="order_machine"),
    path("order-success/", views.order_success, name="order_success"),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]