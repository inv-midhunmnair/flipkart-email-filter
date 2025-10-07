from .models import User
from rest_framework.response import Response
from rest_framework import status,serializers

def validate_email(email):

    if User.objects.filter(email=email):
        return Response({"error":"email already exists"},status=status.HTTP_400_BAD_REQUEST)

def validate_name(name):
    
    test_name = name.strip()
    if not all(c.isalpha() or c.isspace() for c in test_name):
        raise serializers.ValidationError("Name can only contain letters and spaces.")
    if len(name)<3:
       return Response({"error":"Name should be greater than 3 characters"},status=status.HTTP_400_BAD_REQUEST)
    
   