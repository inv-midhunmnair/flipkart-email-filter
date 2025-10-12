from django.db import models

class User(models.Model):
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    is_google_authenticated = models.BooleanField(default=False)
    google_access_token = models.CharField(null=True)
    google_refresh_token = models.CharField(null=True)
    last_mail_checked = models.DateTimeField(null=True)

    def __str__(self):
        return self.email

class Order(models.Model):
    user = models.ForeignKey(User,on_delete=models.CASCADE)
    order_id = models.CharField(max_length=200)
    ordered_date = models.DateField(null=True,blank=True)
    total_amount = models.FloatField(null=True)
    mail_type = models.CharField(50)

    
    def __str__(self):
        return self.order_id

class Product(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE,related_name="products")
    product_name = models.CharField(max_length=300)
    price = models.FloatField()
    quantity = models.IntegerField()
    seller = models.CharField(max_length=300,null=True)
    status = models.CharField(50,default="confirmed")
    expected_delivery_date = models.DateField(null=True,blank=True)
    actual_delivery_date = models.DateField(null=True,blank=True)

    
    def __str__(self):
        return self.product_name
