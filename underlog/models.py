from django.db import models
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import User
from django.utils.timezone import now

class useripaddress(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    ipaddress = models.GenericIPAddressField()
    timestamp = models.DateTimeField(default = now)
    def __str__(self):
        return f'{self.user} - {self.ipaddress} - {self.timestamp}'