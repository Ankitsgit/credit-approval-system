# 🚀 Credit Approval System

A comprehensive Django REST Framework based Credit Approval System that evaluates loan eligibility using credit scores derived from historical loan data and business rules.

The system allows:
- Registering customers
- Calculating approved credit limits
- Checking loan eligibility
- Creating loans with compound EMI calculation
- Viewing loan information

The entire application is fully Dockerized with PostgreSQL and runs using a single Docker Compose command.

## ✨ Features
### Customer Management
- Register and manage customers with automatic approved limit calculation.

### Credit Score Calculation based on:
- Past loans paid on time
- Number of loans taken
- Loan activity in the current year
- Total loan approved volume

### Loan Eligibility Checking
- Evaluate loan requests with intelligent interest rate correction.

### Loan Creation
- Create loans with monthly EMI calculation using compound interest.

### Loan Viewing
- View individual loan details.
- View all loans for a customer.

### Background Data Ingestion
- Import customer and loan data from Excel files using a Django management command.

### Dockerized Setup
- Full Docker Compose setup with Django + PostgreSQL.

## 🛠 Tech Stack
| Component | Technologies |
| --- | --- |
| Backend | Django, Django REST Framework |
| Database | PostgreSQL |
| Data Processing | Pandas, openpyxl |
| Containerization | Docker & Docker Compose |

# ⚙️ Setup Instructions

## ✅ Prerequisites

- Docker
- Docker Compose
- Git

## ▶️ Installation & Running

### Clone the repository:
```bash
git clone https://github.com/<your-username>/credit-approval-system.git
dd credit-approval-system
```

### Build and start containers:
```bash
docker compose up --build
```

<!-- ### Apply migrations and load data:
```bash
docker compose exec web python manage.py migrate
docker compose exec web python manage.py load_data
docker compose exec web python manage.py createsuperuser
``` -->

# Access Services

- **API Base:** [http://localhost:8000](http://localhost:8000)
- **Admin Panel:** [http://localhost:8000/admin](http://localhost:8000/admin)

# 📌 API Endpoints

## 1. Register Customer

**POST** `/api/register`

### Request Body

```json
{
  "first_name": "John",
  "last_name": "Doe",
  "age": 30,
  "monthly_income": 50000,
  "phone_number": "1234567890"
}
```

### Response (201 Created)

```json
{
  "customer_id": 1,
  "name": "John Doe",
  "age": 30,
  "monthly_income": 50000,
  "approved_limit": 1800000,
  "phone_number": "1234567890"
}
```

## 2. Check Loan Eligibility

**POST** `/api/check-eligibility`

### Request Body

```json
{
  "customer_id": 1,
  "loan_amount": 500000,
  "interest_rate": 10,
  "tenure": 12
}
```

### Response (200 OK)

```json
{
  "customer_id": 1,
  "approval": true,
  "interest_rate": 10,
  "corrected_interest_rate":12,
}

```

## 3️⃣ Create Loan

**POST** `/api/create-loan`

### Request Body
```json
{
  "customer_id": 1,
  "loan_amount": 500000,
  "interest_rate": 10,
  "tenure": 12
}
```

### Response (200 OK)
```json
{
  "loan_id": 1,
  "customer_id": 1,
  "loan_approved": true,
  "monthly_installment": 43084.5
}
```

---

## 4️⃣ View Loan Details

**GET** `/api/view-loan/<loan_id>`

### Response
```json
{
  "loan_id": 1,
  "customer": {
    "id": 1,
    "first_name": "John",
    "last_name": "Doe",
    "phone_number": "1234567890",
    "age": 30
  },
  "loan_amount": 500000,
  "interest_rate": 12,
  "monthly_installment": 43084.5,
  "tenure": 12
}
```

---

# 5️⃣ View Customer Loans

**GET /api/view-loans/&lt;customer_id&gt;**

## Response

```json
[
  {
    "loan_id": 1,
    "loan_amount": 500000,
    "interest_rate": 12,
    "monthly_installment": 43084.5,
    "repayments_left": 12
  }
]
```

# Credit Score Calculation

The credit score (out of 100) is calculated based on:

## Past Loans Paid On Time (max 30 points)
- Ratio of completed loans to total loans

## Number of Loans Taken (max 20 points)
- Encourages multiple successful loan relationships

## Loan Activity in Current Year (max 25 points)
- Recent loan activity indicates active credit usage

## Loan Approved Volume (max 25 points)
- Total loan amount normalized against approved limit
- **Special case:** If sum of current loans > approved limit, score = 0

# Loan Approval Rules
| Credit Score | Condition | Action |
|--------------|------------|---------|
| > 50 | Any interest rate | Approve |
| 30-50 | Interest rate ≥ 12% | Approve |
| 30-50 | Interest rate < 12% | Approve with corrected rate 12% |
| 10-30 | Interest rate ≥ 16% | Approve |
| 10-30 | Interest rate < 16% | Approve with corrected rate 16% |
| ≤ 10 | Any condition | Reject |
|-| Monthly EMI > 50% of salary | Reject |

# Database Models

## Customer
- `customer_id`: Primary key
- `first_name`: Customer's first name
- `last_name`: Customer's last name
- `age`: Age (minimum 18)
- `phone_number`: Unique phone number
- `monthly_salary`: Monthly income
- `approved_limit`: Approved credit limit (`36 * monthly_salary`, rounded to nearest lakh)
- `current_debt`: Current outstanding debt
- `created_at`: Creation timestamp
- `updated_at`: Last update timestamp

## Loan
- `loan_id`: Primary key
- `customer`: Foreign key to Customer
- `loan_amount`: Principal amount
- `interest_rate`: Annual interest rate (%)
- `tenure`: Loan duration in months
- `monthly_installment`: EMI calculated amount
- `emis_paid_on_time`: Number of on-time EMI payments
- `emis_paid`: Total EMIs paid
- `start_date`: Loan start date
- `end_date`: Loan end date
- `is_active`: Whether loan is active
't`
- `is_approved` : Whether loan was approved 
 -`created_at` : Creation timestamp 
 -`updated_at` : Last update timestamp

# Background Tasks

## Data Ingestion

Two Excel files are provided for initializing the system with historical data:

- `customer_data.xlsx` → Customer information
- `loan_data.xlsx` → Historical loan data

These files are ingested using a custom Django management command powered by pandas and openpyxl.

### Run inside Docker:
```bash
docker compose exec web python manage.py load_data
```

This command inserts customers and loans into PostgreSQL and makes them available via APIs and the Admin panel.

## Error Handling

All API endpoints include proper error handling with meaningful error messages and HTTP status codes:
- **400 Bad Request** → Invalid input data
- **404 Not Found** → Resource not found
- **500 Internal Server Error** → Server-side errors

### Example error response:
```json
{
  "error": "Customer not found"
}
```

# Development

## Running Tests
```bash
docker compose exec web python manage.py test
```

## Django Admin

Access the admin panel at:

[http://localhost:8000/admin](http://localhost:8000/admin)

Create a superuser:

```bash
docker compose exec web python manage.py createsuperuser
```

## Database Migrations

Create migrations:

```bash
docker compose exec web python manage.py makemigrations
```

Apply migrations:

```bash
docker compose exec web python manage.py migrate
```


# 🚀 Production Considerations

**Before deploying to production:**

- Update `SECRET_KEY` in settings
- Set `DEBUG = False`
- Configure proper `ALLOWED_HOSTS`
- Use environment variables for sensitive data
- Enable SSL / HTTPS
- Configure proper logging
- Use a production server like Gunicorn
- Add monitoring and alerting

# 🗂 File Structure

```
credit_system/
├── core/
│   ├── services/
│   ├── management/commands/load_data.py
│   ├── models.py
│   ├── serializers.py
│   ├── views.py
│   │   └── tests.py
├── credit_system/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── customer_data.xlsx
├── loan_data.xlsx
├── manage.py
└── README.md
```

# 👨‍💻 Author

Ankit Shukla

## ✅ Status

Dockerized, tested, production-ready backend system for credit approval.
