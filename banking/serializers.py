from rest_framework import serializers
from .models import Account, Transaction

class AccountSerializer(serializers.ModelSerializer):
    class Meta:
        model = Account
        fields = '__all__'

class TransactionSerializer(serializers.ModelSerializer):
    account_number = serializers.SerializerMethodField()
    class Meta:
        model = Transaction
        fields = '__all__'
    def get_account_number(self,obj):
        return obj.account.account_number
