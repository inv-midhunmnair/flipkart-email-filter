from django.urls import path
from .views import *

urlpatterns = [
    path('add-user/', AddUserView.as_view()),
    path('users/<int:id>/auth/google/', GoogleAuthInitView.as_view()),
    path('users/google/callback/', GoogleAuthCallbackView.as_view()),
    # path('users/<int:id>/emails/', FetchFlipkartEmailsView.as_view(), name='fetch_flipkart_emails'),
    # path("parse-flipkart-emails/", ParseFlipkartEmailsView.as_view(), name="parse-flipkart-emails"),,
    path('orders/',OrderListAPIView.as_view())
]