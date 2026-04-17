from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from .views import SignUpView, SyncView, TodosView

urlpatterns = [
  path("auth/signup", SignUpView.as_view()),
  path("auth/token", TokenObtainPairView.as_view()),
  path("auth/token/refresh", TokenRefreshView.as_view()),
  path("sync", SyncView.as_view()),
  path("todos/", TodosView.as_view()),
]
