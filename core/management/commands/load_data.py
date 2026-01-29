from django.core.management.base import BaseCommand
import pandas as pd
from django.db import connection
from core.models import Customer, Loan


class Command(BaseCommand):
    help = "Load customers and loans from excel"

    def handle(self, *args, **kwargs):
        self.stdout.write("Loading customers...")
        self.load_customers()

        self.stdout.write("Loading loans...")
        self.load_loans()

        self.stdout.write("Resetting sequences...")
        self.reset_sequences()

        self.stdout.write(self.style.SUCCESS("Data loaded successfully"))

    def load_customers(self):
        df = pd.read_excel("customer_data.xlsx")

        # normalize columns
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        for _, row in df.iterrows():
            Customer.objects.update_or_create(
                id=int(row["customer_id"]),
                defaults={
                    "first_name": row["first_name"],
                    "last_name": row["last_name"],
                    "phone_number": str(row["phone_number"]),
                    "age": int(row["age"]),
                    "monthly_salary": float(row["monthly_salary"]),
                    "approved_limit": float(row["approved_limit"]),
                    "current_debt": 0,
                }
            )

    def load_loans(self):
        df = pd.read_excel("loan_data.xlsx")

        # normalize columns
        df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")

        for _, row in df.iterrows():
            customer = Customer.objects.get(id=int(row["customer_id"]))

            Loan.objects.update_or_create(
                id=int(row["loan_id"]),
                defaults={
                    "customer": customer,
                    "loan_amount": float(row["loan_amount"]),
                    "tenure": int(row["tenure"]),
                    "interest_rate": float(row["interest_rate"]),
                    "monthly_installment": float(row["monthly_payment"]),
                    "emis_paid_on_time": int(row["emis_paid_on_time"]),
                    "start_date": pd.to_datetime(row["date_of_approval"]).date(),
                    "end_date": pd.to_datetime(row["end_date"]).date(),
                    "is_active": True,
                }
            )

    def reset_sequences(self):
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT setval(pg_get_serial_sequence('core_customer','id'), "
                "COALESCE(MAX(id),1)) FROM core_customer;"
            )
            cursor.execute(
                "SELECT setval(pg_get_serial_sequence('core_loan','id'), "
                "COALESCE(MAX(id),1)) FROM core_loan;"
            )
