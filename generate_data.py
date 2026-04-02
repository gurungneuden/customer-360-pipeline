import pandas as pd
import random
from faker import Faker
from datetime import datetime, timedelta

fake = Faker()
random.seed(42)

num_customers = 100
num_products = 30
num_orders = 500
num_payments = 500

categories = ["Electronics", "Clothing", "Home", "Beauty", "Books"]
payment_methods = ["Card", "PayPal", "Cash"]
payment_statuses = ["Paid", "Pending", "Failed"]

customers = []
for i in range(1, num_customers + 1):
    customers.append({
        "customer_id": i,
        "customer_name": fake.name(),
        "city": fake.city(),
        "state": fake.state(),
        "signup_date": fake.date_between(start_date="-2y", end_date="today")
    })

products = []
for i in range(1, num_products + 1):
    products.append({
        "product_id": i,
        "product_name": f"Product_{i}",
        "category": random.choice(categories),
        "price": round(random.uniform(10, 500), 2)
    })

orders = []
for i in range(1, num_orders + 1):
    order_date = fake.date_between(start_date="-1y", end_date="today")
    orders.append({
        "order_id": i,
        "customer_id": random.randint(1, num_customers),
        "product_id": random.randint(1, num_products),
        "order_date": order_date,
        "quantity": random.randint(1, 5)
    })

payments = []
for i in range(1, num_payments + 1):
    payments.append({
        "payment_id": i,
        "order_id": i,
        "payment_method": random.choice(payment_methods),
        "payment_status": random.choice(payment_statuses)
    })

pd.DataFrame(customers).to_csv("data/customers.csv", index=False)
pd.DataFrame(products).to_csv("data/products.csv", index=False)
pd.DataFrame(orders).to_csv("data/orders.csv", index=False)
pd.DataFrame(payments).to_csv("data/payments.csv", index=False)

print("CSV files generated successfully in the data folder.")