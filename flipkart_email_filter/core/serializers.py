from rest_framework import serializers
from .models import User
from .validators import *

class UserSerializer(serializers.ModelSerializer):
    
    name = serializers.CharField(validators=[validate_name])
    email = serializers.EmailField(validators=[validate_email])
    
    class Meta:
        model = User
        fields = ['id','name','email']
        read_only_fields = ['id']
    
    def create(self, validated_data):
        return User.objects.create(**validated_data)

# serializers.py
from rest_framework import serializers
from .models import Order, Product

class ProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True) 

    class Meta:
        model = Order
        fields = '__all__'
