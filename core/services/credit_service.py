from datetime import datetime

def calculate_credit_score(customer):
    loans = customer.loans.all()

    if not loans.exists():
        return 70

    score = 50

    on_time_emis = sum(l.emis_paid_on_time for l in loans)
    score += min(on_time_emis, 20)

    score += min(loans.count() * 5, 20)

    current_year = datetime.now().year
    active_this_year = loans.filter(start_date__year=current_year).count()
    score += min(active_this_year * 5, 10)

    total_volume = sum(l.loan_amount for l in loans)
    if total_volume > customer.approved_limit:
        return 0

    return min(score, 100)
