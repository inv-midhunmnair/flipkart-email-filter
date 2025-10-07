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
