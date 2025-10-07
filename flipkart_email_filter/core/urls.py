from django.urls import path
from .views import *

urlpatterns = [
    path('add-user/', AddUserView.as_view()),
    path('users/<int:id>/auth/google/', GoogleAuthInitView.as_view()),
    path('users/google/callback/', GoogleAuthCallbackView.as_view())
]