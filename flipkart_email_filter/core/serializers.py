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
        fields = ['product_name', 'price', 'quantity']

class OrderSerializer(serializers.ModelSerializer):
    products = ProductSerializer(many=True) 

    class Meta:
        model = Order
        fields = ['order_id', 'status', 'ordered_date', 'expected_delivery_date', 'total_amount', 'seller', 'products']
