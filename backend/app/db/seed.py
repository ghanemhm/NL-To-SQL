"""
Seed the database with sample analytics datasets.
Run with: python -m app.db.seed
"""

import random
from datetime import date, timedelta

from sqlalchemy import text

from app.db.database import Base, engine

SEED_SQL = """
-- Sales dataset
CREATE TABLE IF NOT EXISTS sales (
    order_id    SERIAL PRIMARY KEY,
    customer    VARCHAR(100),
    product     VARCHAR(100),
    category    VARCHAR(50),
    amount      NUMERIC(10,2),
    quantity    INT,
    sale_date   DATE,
    region      VARCHAR(50)
);

-- Users dataset
CREATE TABLE IF NOT EXISTS users (
    user_id     SERIAL PRIMARY KEY,
    name        VARCHAR(100),
    email       VARCHAR(150),
    signup_date DATE,
    plan        VARCHAR(20),
    is_active   BOOLEAN,
    country     VARCHAR(50)
);

-- Marketing dataset
CREATE TABLE IF NOT EXISTS marketing (
    campaign_id     SERIAL PRIMARY KEY,
    campaign_name   VARCHAR(150),
    channel         VARCHAR(50),
    spend           NUMERIC(10,2),
    impressions     INT,
    clicks          INT,
    conversions     INT,
    start_date      DATE,
    end_date        DATE
);

-- Employees dataset
CREATE TABLE IF NOT EXISTS employees (
    employee_id     SERIAL PRIMARY KEY,
    name            VARCHAR(100),
    department      VARCHAR(50),
    job_title       VARCHAR(100),
    salary          NUMERIC(10,2),
    hire_date       DATE,
    is_active       BOOLEAN,
    performance     VARCHAR(20),
    manager         VARCHAR(100),
    location        VARCHAR(50)
);

-- Query history (app table)
CREATE TABLE IF NOT EXISTS query_history (
    id                  SERIAL PRIMARY KEY,
    question            TEXT NOT NULL,
    dataset             VARCHAR(100) NOT NULL,
    generated_sql       TEXT NOT NULL,
    explanation         TEXT,
    execution_time_ms   FLOAT,
    row_count           INT,
    chart_type          VARCHAR(50),
    created_at          TIMESTAMPTZ DEFAULT NOW()
);
"""

PRODUCTS = [
    ("Laptop Pro", "Electronics"),
    ("Wireless Mouse", "Electronics"),
    ("Standing Desk", "Furniture"),
    ("Ergonomic Chair", "Furniture"),
    ("Noise-Cancel Headphones", "Electronics"),
    ("Monitor 27\"", "Electronics"),
    ("Desk Lamp", "Office Supplies"),
    ("Notebook Set", "Office Supplies"),
    ("Webcam HD", "Electronics"),
    ("Keyboard Mechanical", "Electronics"),
]

REGIONS = ["North", "South", "East", "West", "Central"]
CUSTOMERS = [
    "Alice Johnson", "Bob Smith", "Carol White", "David Brown",
    "Eve Davis", "Frank Miller", "Grace Wilson", "Henry Moore",
    "Iris Taylor", "Jack Anderson", "Karen Thomas", "Leo Jackson",
]

CHANNELS = ["Google Ads", "Facebook", "LinkedIn", "Email", "Organic", "Twitter"]
PLANS = ["free", "starter", "pro", "enterprise"]
COUNTRIES = ["USA", "UK", "Canada", "Germany", "France", "Australia", "India", "Brazil"]

DEPARTMENTS = ["Engineering", "Sales", "Marketing", "HR", "Finance", "Operations", "Product", "Support"]
JOB_TITLES = {
    "Engineering": ["Software Engineer", "Senior Engineer", "Staff Engineer", "Engineering Manager"],
    "Sales": ["Sales Rep", "Account Executive", "Sales Manager", "VP of Sales"],
    "Marketing": ["Marketing Analyst", "Content Strategist", "Marketing Manager", "CMO"],
    "HR": ["HR Coordinator", "HR Manager", "Recruiter", "HR Director"],
    "Finance": ["Financial Analyst", "Accountant", "Finance Manager", "CFO"],
    "Operations": ["Operations Analyst", "Operations Manager", "COO", "Logistics Coordinator"],
    "Product": ["Product Manager", "Senior PM", "Director of Product", "CPO"],
    "Support": ["Support Agent", "Support Lead", "Customer Success Manager", "Support Director"],
}
PERFORMANCE_RATINGS = ["Exceptional", "Exceeds Expectations", "Meets Expectations", "Needs Improvement"]
LOCATIONS = ["New York", "San Francisco", "Austin", "Chicago", "Seattle", "Boston", "Remote"]
MANAGERS = [
    "Sarah Connor", "James Kirk", "Ellen Ripley", "Tony Stark",
    "Diana Prince", "Bruce Wayne", "Clark Kent", "Natasha Romanov",
]
EMPLOYEE_NAMES = [
    "Olivia Martin", "Liam Johnson", "Emma Williams", "Noah Brown", "Ava Jones",
    "Elijah Garcia", "Sophia Miller", "Lucas Davis", "Isabella Wilson", "Mason Moore",
    "Mia Taylor", "Ethan Anderson", "Charlotte Thomas", "Aiden Jackson", "Amelia White",
    "James Harris", "Harper Lewis", "Benjamin Clark", "Evelyn Robinson", "Alexander Walker",
    "Abigail Hall", "Michael Allen", "Emily Young", "Daniel Hernandez", "Elizabeth King",
    "Matthew Wright", "Sofia Lopez", "Jackson Hill", "Avery Scott", "Sebastian Green",
]


def seed():
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        conn.execute(text(SEED_SQL))
        conn.commit()

        # Check if already seeded
        count = conn.execute(text("SELECT COUNT(*) FROM sales")).scalar()
        if count and count > 0:
            print(f"Already seeded ({count} sales rows). Skipping.")
            return

        print("Seeding sales...")
        base_date = date(2024, 1, 1)
        sales_rows = []
        for i in range(500):
            product, category = random.choice(PRODUCTS)
            sale_date = base_date + timedelta(days=random.randint(0, 364))
            qty = random.randint(1, 10)
            price = round(random.uniform(20, 1500), 2)
            sales_rows.append({
                "customer": random.choice(CUSTOMERS),
                "product": product,
                "category": category,
                "amount": round(price * qty, 2),
                "quantity": qty,
                "sale_date": sale_date,
                "region": random.choice(REGIONS),
            })
        conn.execute(
            text(
                "INSERT INTO sales (customer,product,category,amount,quantity,sale_date,region)"
                " VALUES (:customer,:product,:category,:amount,:quantity,:sale_date,:region)"
            ),
            sales_rows,
        )

        print("Seeding users...")
        users_rows = []
        for i in range(200):
            signup = date(2023, 1, 1) + timedelta(days=random.randint(0, 729))
            users_rows.append({
                "name": random.choice(CUSTOMERS) + f" #{i}",
                "email": f"user{i}@example.com",
                "signup_date": signup,
                "plan": random.choice(PLANS),
                "is_active": random.random() > 0.2,
                "country": random.choice(COUNTRIES),
            })
        conn.execute(
            text(
                "INSERT INTO users (name,email,signup_date,plan,is_active,country)"
                " VALUES (:name,:email,:signup_date,:plan,:is_active,:country)"
            ),
            users_rows,
        )

        print("Seeding marketing...")
        campaigns = [
            "Q1 Launch", "Spring Sale", "Summer Push", "Back to School",
            "Q3 Growth", "Holiday Season", "Year End", "Brand Awareness",
            "Retargeting", "New Product", "Loyalty Drive", "Email Blast",
        ]
        marketing_rows = []
        for i, name in enumerate(campaigns):
            start = date(2024, 1, 1) + timedelta(days=i * 28)
            end = start + timedelta(days=random.randint(7, 30))
            impressions = random.randint(10000, 500000)
            clicks = int(impressions * random.uniform(0.01, 0.08))
            conversions = int(clicks * random.uniform(0.02, 0.15))
            marketing_rows.append({
                "campaign_name": name,
                "channel": random.choice(CHANNELS),
                "spend": round(random.uniform(500, 15000), 2),
                "impressions": impressions,
                "clicks": clicks,
                "conversions": conversions,
                "start_date": start,
                "end_date": end,
            })
        conn.execute(
            text(
                "INSERT INTO marketing"
                " (campaign_name,channel,spend,impressions,clicks,conversions,start_date,end_date)"
                " VALUES (:campaign_name,:channel,:spend,:impressions,:clicks,:conversions,:start_date,:end_date)"
            ),
            marketing_rows,
        )

        print("Seeding employees...")
        employee_rows = []
        for i in range(300):
            dept = random.choice(DEPARTMENTS)
            hire = date(2018, 1, 1) + timedelta(days=random.randint(0, 365 * 6))
            base_salary = {
                "Engineering": 110000, "Sales": 80000, "Marketing": 75000,
                "HR": 70000, "Finance": 85000, "Operations": 72000,
                "Product": 105000, "Support": 60000,
            }[dept]
            salary = round(base_salary * random.uniform(0.8, 1.5), 2)
            employee_rows.append({
                "name": random.choice(EMPLOYEE_NAMES) + f" #{i}",
                "department": dept,
                "job_title": random.choice(JOB_TITLES[dept]),
                "salary": salary,
                "hire_date": hire,
                "is_active": random.random() > 0.15,
                "performance": random.choice(PERFORMANCE_RATINGS),
                "manager": random.choice(MANAGERS),
                "location": random.choice(LOCATIONS),
            })
        conn.execute(
            text(
                "INSERT INTO employees"
                " (name,department,job_title,salary,hire_date,is_active,performance,manager,location)"
                " VALUES (:name,:department,:job_title,:salary,:hire_date,:is_active,:performance,:manager,:location)"
            ),
            employee_rows,
        )

        conn.commit()
        print("Seed complete.")


if __name__ == "__main__":
    seed()
