# from rest_framework.decorators import api_view
# from rest_framework.response import Response
# from rest_framework import status
# from .models import Account
# from .models import Transaction
# from .serializers import AccountSerializer
# from .serializers import TransactionSerializer
# # -------------------------------
# # GET ALL ACCOUNTS / POST ACCOUNT
# # -------------------------------
# @api_view(['GET', 'POST'])
# def account_list(request):

#     if request.method == 'GET':
#         accounts = Account.objects.all()
#         serializer = AccountSerializer(accounts, many=True)
#         return Response(serializer.data)

#     if request.method == 'POST':
#         serializer = AccountSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=201)
#         return Response(serializer.errors, status=400)

# # @api_view(['GET'])
# # def transaction_detail(request):
# #     if request.method == 'GET':
# #         accounts = Transaction.objects.all()
# #         serializer = TransactionSerializer(accounts, many=True)
# #         return Response(serializer.data)
# @api_view(['GET'])
# def account_transactions(request,pk):
#     try:
#         account = Account.objects.get(account_number=pk)
#     except Account.DoesNotExist:
#         return Response({"error": "Account not found"}, status=404)

#     transactions = Transaction.objects.filter(account=account).order_by('-date')

#     serializer = TransactionSerializer(transactions, many=True)
#     return Response(serializer.data)

# # GET / PUT / PATCH / DELETE SINGLE
# # ------------------------------------
# @api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
# def account_detail(request, pk):

#     try:
#         account = Account.objects.get(account_number=pk)
#     except Account.DoesNotExist:
#         return Response({"error": "Account not found"}, status=404)

#     if request.method == 'GET':
#         serializer = AccountSerializer(account)
#         return Response(serializer.data)

#     if request.method == 'PUT':
#         serializer = AccountSerializer(account, data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=400)

#     if request.method == 'PATCH':
#         serializer = AccountSerializer(account, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=400)

#     if request.method == 'DELETE':
#         account.delete()
#         return Response({"message": "Account deleted"}, status=204)


# # -------------------------------
# # DEPOSIT
# # -------------------------------
# @api_view(['POST'])
# def deposit(request):
#     acc_no = request.data.get('account_number')
#     amount = request.data.get('amount')

#     if not acc_no or not amount:
#         return Response({"error": "account_number and amount required"}, status=400)

#     try:
#         account = Account.objects.get(account_number=acc_no)
#     except Account.DoesNotExist:
#         return Response({"error": "Account not found"}, status=404)

#     amount = int(amount)
#     account.balance += amount
#     account.save()

#     Transaction.objects.create(
#         account=account,
#         amount=amount,
#         transaction_type='DEPOSIT',
        
#     )

#     return Response({
#         "message": "Deposit successful",
#         "account_number": acc_no,
#         "balance": account.balance
#     })

# # -------------------------------
# # WITHDRAW
# # -------------------------------
# @api_view(['POST'])
# def withdraw(request):
#     acc_no = request.data.get('account_number')
#     amount = request.data.get('amount')

#     if not acc_no or not amount:
#         return Response({"error": "account_number and amount required"}, status=400)

#     try:
#         account = Account.objects.get(account_number=acc_no)
#     except Account.DoesNotExist:
#         return Response({"error": "Account not found"}, status=404)

#     amount = int(amount)
#     if account.balance < amount:
#         return Response({"error": "Insufficient balance"}, status=400)

#     account.balance -= amount
#     account.save()

    
#     Transaction.objects.create(
#         account=account,
#         amount=amount,
#         transaction_type='WITHDRAW',

#     )

#     return Response({
#         "message": "Withdraw successful",
#         "balance": account.balance
#     })
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

from .models import Account, Transaction
from .serializers import AccountSerializer, TransactionSerializer


# -------------------------------
# GET ALL ACCOUNTS / CREATE ACCOUNT
# -------------------------------
@api_view(['GET', 'POST'])
def account_list(request):

    if request.method == 'GET':
        accounts = Account.objects.all()
        serializer = AccountSerializer(accounts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    if request.method == 'POST':
        serializer = AccountSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ------------------------------------
# GET / PUT / PATCH / DELETE SINGLE ACCOUNT
# ------------------------------------
@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def account_detail(request, pk):

    try:
        account = Account.objects.get(account_number=pk)
    except Account.DoesNotExist:
        return Response(
            {"error": "Account not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    if request.method == 'GET':
        serializer = AccountSerializer(account)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # FULL UPDATE
    if request.method == 'PUT':
        serializer = AccountSerializer(account, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # PARTIAL UPDATE
    if request.method == 'PATCH':
        serializer = AccountSerializer(
            account,
            data=request.data,
            partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    if request.method == 'DELETE':
        account.delete()
        return Response(
            {"message": "Account deleted"},
            status=status.HTTP_204_NO_CONTENT
        )


# ------------------------------------
# GET ALL TRANSACTIONS OF AN ACCOUNT
# ------------------------------------
@api_view(['GET'])
def account_transactions(request, pk):
    try:
        account = Account.objects.get(account_number=pk)
    except Account.DoesNotExist:
        return Response(
            {"error": "Account not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    transactions = Transaction.objects.filter(
        account=account
    ).order_by('-date')

    serializer = TransactionSerializer(transactions, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# -------------------------------
# DEPOSIT
# -------------------------------
@api_view(['POST'])
def deposit(request):
    acc_no = request.data.get('account_number')
    amount = request.data.get('amount')

    if not acc_no or not amount:
        return Response(
            {"error": "account_number and amount required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        amount = int(amount)
    except ValueError:
        return Response(
            {"error": "Amount must be a number"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():
            account = Account.objects.select_for_update().get(
                account_number=acc_no
            )

            account.balance += amount
            account.save()

            Transaction.objects.create(
                account=account,
                amount=amount,
                transaction_type='DEPOSIT'
            )

    except Account.DoesNotExist:
        return Response(
            {"error": "Account not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    return Response(
        {
            "message": "Deposit successful",
            "account_number": acc_no,
            "balance": account.balance
        },
        status=status.HTTP_200_OK
    )


# -------------------------------
# WITHDRAW
# -------------------------------
@api_view(['POST'])
def withdraw(request):
    acc_no = request.data.get('account_number')
    amount = request.data.get('amount')

    if not acc_no or not amount:
        return Response(
            {"error": "account_number and amount required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        amount = int(amount)
    except ValueError:
        return Response(
            {"error": "Amount must be a number"},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        with transaction.atomic():
            account = Account.objects.select_for_update().get(
                account_number=acc_no
            )

            if account.balance < amount:
                return Response(
                    {"error": "Insufficient balance"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            account.balance -= amount
            account.save()

            Transaction.objects.create(
                account=account,
                amount=amount,
                transaction_type='WITHDRAW'
            )

    except Account.DoesNotExist:
        return Response(
            {"error": "Account not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    return Response(
        {
            "message": "Withdraw successful",
            "balance": account.balance
        },
        status=status.HTTP_200_OK
    )
