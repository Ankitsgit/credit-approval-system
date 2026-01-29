from django.shortcuts import render
from datetime import date, timedelta

from core.services.emi_service import calculate_emi
from core.services.credit_service import calculate_credit_score

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import Customer, Loan


class RegisterAPIView(APIView):
    def post(self, request):
        data = request.data

        try:
            salary = float(data.get("monthly_income"))
        except:
            return Response({"error": "monthly_income required"}, status=400)

        phone = data.get("phone_number")

        if Customer.objects.filter(phone_number=phone).exists():
            return Response({"error": "Customer already exists"}, status=400)

        approved_limit = round((36 * salary) / 100000) * 100000

        customer = Customer.objects.create(
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            phone_number=phone,
            age=int(data.get("age")),
            monthly_salary=salary,
            approved_limit=approved_limit,
        )

        return Response({
            "customer_id": customer.id,
            "name": f"{customer.first_name} {customer.last_name}",
            "age": customer.age,
            "monthly_income": salary,
            "approved_limit": approved_limit,
            "phone_number": customer.phone_number
        }, status=status.HTTP_201_CREATED)


class CheckEligibilityAPIView(APIView):
    def post(self, request):
        data = request.data

        customer_id = data.get("customer_id")
        loan_amount = float(data.get("loan_amount"))
        interest_rate = float(data.get("interest_rate"))
        tenure = int(data.get("tenure"))

        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=404)

        credit_score = calculate_credit_score(customer)

        total_current_emi = sum(l.monthly_installment for l in customer.loans.filter(is_active=True))

        if total_current_emi > 0.5 * customer.monthly_salary:
            return Response({
                "customer_id": customer.id,
                "approval": False,
                "interest_rate": interest_rate,
                "corrected_interest_rate": interest_rate,
                "tenure": tenure,
                "monthly_installment": 0
            })

        approval = True
        corrected_rate = interest_rate

        if credit_score > 50:
            pass
        elif 50 >= credit_score > 30:
            corrected_rate = max(interest_rate, 12)
        elif 30 >= credit_score > 10:
            corrected_rate = max(interest_rate, 16)
        else:
            approval = False

        emi = calculate_emi(loan_amount, corrected_rate, tenure)

        return Response({
            "customer_id": customer.id,
            "approval": approval,
            "interest_rate": interest_rate,
            "corrected_interest_rate": corrected_rate,
            "tenure": tenure,
            "monthly_installment": emi
        })


class CreateLoanAPIView(APIView):
    def post(self, request):
        data = request.data

        customer_id = data.get("customer_id")
        loan_amount = float(data.get("loan_amount"))
        interest_rate = float(data.get("interest_rate"))
        tenure = int(data.get("tenure"))

        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=404)

        credit_score = calculate_credit_score(customer)

        total_current_emi = sum(l.monthly_installment for l in customer.loans.filter(is_active=True))

        if total_current_emi > 0.5 * customer.monthly_salary:
            return Response({
                "loan_id": None,
                "customer_id": customer.id,
                "loan_approved": False,
                "message": "EMI burden too high"
            })

        approval = True
        corrected_rate = interest_rate

        if credit_score > 50:
            pass
        elif 50 >= credit_score > 30:
            corrected_rate = max(interest_rate, 12)
        elif 30 >= credit_score > 10:
            corrected_rate = max(interest_rate, 16)
        else:
            approval = False

        if not approval:
            return Response({
                "loan_id": None,
                "customer_id": customer.id,
                "loan_approved": False,
                "message": "Low credit score"
            })

        emi = calculate_emi(loan_amount, corrected_rate, tenure)

        start = date.today()
        end = start + timedelta(days=30 * tenure)

        loan = Loan.objects.create(
            customer=customer,
            loan_amount=loan_amount,
            tenure=tenure,
            interest_rate=corrected_rate,
            monthly_installment=emi,
            start_date=start,
            end_date=end,
        )

        customer.current_debt += loan_amount
        customer.save()

        return Response({
            "loan_id": loan.id,
            "customer_id": customer.id,
            "loan_approved": True,
            "message": "Loan approved",
            "monthly_installment": emi
        })


class ViewLoanAPIView(APIView):
    def get(self, request, loan_id):
        
        # print("Requested loan_id:", loan_id)
        # print("All loan IDs:", list(Loan.objects.values_list('id', flat=True)))


        try:
            loan = Loan.objects.select_related("customer").get(id=loan_id)
        except Loan.DoesNotExist:

            print("Loan not found!")
            return Response({"error": "Loan not found"}, status=404)

        customer = loan.customer

        return Response({
            "loan_id": loan.id,
            "customer": {
                "id": customer.id,
                "first_name": customer.first_name,
                "last_name": customer.last_name,
                "phone_number": customer.phone_number,
                "age": customer.age,
            },
            "loan_amount": loan.loan_amount,
            "interest_rate": loan.interest_rate,
            "monthly_installment": loan.monthly_installment,
            "tenure": loan.tenure,
        })


class ViewLoansByCustomerAPIView(APIView):
    def get(self, request, customer_id):
        try:
            customer = Customer.objects.get(id=customer_id)
        except Customer.DoesNotExist:
            return Response({"error": "Customer not found"}, status=404)

        loans = customer.loans.filter(is_active=True)

        response = []

        for loan in loans:
            repayments_left = loan.tenure - loan.emis_paid_on_time

            response.append({
                "loan_id": loan.id,
                "loan_amount": loan.loan_amount,
                "interest_rate": loan.interest_rate,
                "monthly_installment": loan.monthly_installment,
                "repayments_left": repayments_left,
            })

        return Response(response)
