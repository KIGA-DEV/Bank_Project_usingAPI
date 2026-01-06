from django.db import models
import uuid

class Account(models.Model):
    account_number = models.CharField(max_length=12, unique=True, default=uuid.uuid4)
    name = models.CharField(max_length=100)
    balance = models.FloatField(default=0)
    #created_at=models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Transaction(models.Model):
  
    account = models.ForeignKey(Account, on_delete=models.CASCADE) 
    amount = models.FloatField()
    transaction_type = models.CharField(max_length=10)  # deposit / withdraw
    date = models.DateTimeField(auto_now_add=True)