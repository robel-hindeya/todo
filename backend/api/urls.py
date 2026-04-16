from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from .views import MeAvatarView, MeView, SignupView, SyncView, TokenView

urlpatterns = [
  path('auth/signup', SignupView.as_view()),
  path('auth/token', TokenView.as_view()),
  path('auth/token/refresh', TokenRefreshView.as_view()),
  path('me', MeView.as_view()),
  path('me/avatar', MeAvatarView.as_view()),
  path('sync', SyncView.as_view()),
]

