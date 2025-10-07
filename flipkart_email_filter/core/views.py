from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import UserSerializer
from .models import User
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from django.shortcuts import redirect
import urllib.parse
import os
from decouple import config
from datetime import datetime, timedelta
from .models import User
import requests
       
class AddUserView(APIView):
    """
    API endpoint for adding a new user with name and email
    """
    def post(self, request):
        serializer = UserSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": f"User {serializer.validated_data['name']} created successfully"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self,request):
        users = User.objects.all()
        serializer = UserSerializer(users,many=True)
        
        return Response(serializer.data)

class GoogleAuthInitView(APIView):
    """
    API Endpoint for initiating the google authentication and returning the link
    """
    def get(self, request, id):
        
        GOOGLE_CLIENT_ID = config('GOOGLE_CLIENT_ID')
        GOOGLE_REDIRECT_URI = config('GOOGLE_REDIRECT_URI')
        GOOGLE_SCOPE = config('GOOGLE_SCOPE')
        
        params = {
            "client_id": GOOGLE_CLIENT_ID,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "response_type": "code",
            "scope": GOOGLE_SCOPE,
            "access_type": "offline",
            "prompt": "consent",
            "state": str(id)
        }
        url = "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)
        return redirect(url)

class GoogleAuthCallbackView(APIView):
    """
    API Endpoint for getting the tokens by exchanging the code and data
    """
    def get(self, request):
        
        GOOGLE_CLIENT_SECRET = config('GOOGLE_CLIENT_SECRET')
        GOOGLE_TOKEN_URL = config('GOOGLE_TOKEN_URL')
        GOOGLE_CLIENT_ID = config('GOOGLE_CLIENT_ID')
        GOOGLE_REDIRECT_URI = config('GOOGLE_REDIRECT_URI')
        
        code = request.GET.get("code")
        user_id = request.GET.get("state")

        data = {
            "code": code,
            "client_id": GOOGLE_CLIENT_ID,
            "client_secret": GOOGLE_CLIENT_SECRET,
            "redirect_uri": GOOGLE_REDIRECT_URI,
            "grant_type": "authorization_code",
        }

        response = requests.post(GOOGLE_TOKEN_URL, data=data)
        
        if response.status_code != 200:
            return Response({"error": "Failed to get token"}, status=400)

        tokens = response.json()
        access_token = tokens.get("access_token")
        refresh_token = tokens.get("refresh_token")

        user = User.objects.get(id=user_id)
        user.is_google_authenticated = True
        user.google_access_token = access_token
        user.google_refresh_token = refresh_token

        user.save()

        return Response({"success": True, "message": "Google OAuth completed"})