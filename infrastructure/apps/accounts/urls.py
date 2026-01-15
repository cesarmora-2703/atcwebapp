from django.urls import path
from .views import RegisterUserView, LoginUserView, RequestPasswordResetView

urlpatterns = [
    path('register/', RegisterUserView.as_view(), name='register'),
    path('login/', LoginUserView.as_view(), name='login'),
    path('password-reset/', RequestPasswordResetView.as_view(), name='password_reset'),
]
