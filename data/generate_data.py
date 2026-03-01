"""
E-Commerce Synthetic Data Generator
=====================================
Generates realistic retail data simulating a DTC ecommerce brand.
Outputs 6 CSV files ready to load into Snowflake RAW schema.

Install dependencies:
    pip install faker pandas

Run:
    python generate_data.py

Output files (in ./output/):
    customers.csv
    products.csv
    orders.csv
    order_items.csv
    returns.csv
    ga4_events.csv
"""

import os
import random
import uuid
from datetime import datetime, timedelta

import pandas as pd
from faker import Faker

fake = Faker()
random.seed(42)
Faker.seed(42)

OUTPUT_DIR = "./output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ─────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────
NUM_CUSTOMERS   = 2_000
NUM_PRODUCTS    = 150
NUM_ORDERS      = 8_000
RETURN_RATE     = 0.08   # 8% of orders get a return
START_DATE      = datetime(2023, 1, 1)
END_DATE        = datetime(2024, 12, 31)

CHANNELS        = ["organic_search", "paid_search", "email", "social", "direct", "referral"]
CHANNEL_WEIGHTS = [0.30, 0.25, 0.20, 0.15, 0.07, 0.03]

REGIONS         = ["Northeast", "Southeast", "Midwest", "Southwest", "West", "International"]
REGION_WEIGHTS  = [0.20, 0.18, 0.20, 0.15, 0.20, 0.07]

CATEGORIES      = ["Apparel", "Footwear", "Accessories", "Home & Living", "Beauty"]
ORDER_STATUSES  = ["completed", "completed", "completed", "cancelled", "pending"]
RETURN_REASONS  = ["wrong_size", "defective", "not_as_described", "changed_mind", "arrived_late"]
DEVICES         = ["desktop", "mobile", "tablet"]
DEVICE_WEIGHTS  = [0.45, 0.45, 0.10]


def random_date(start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


# ─────────────────────────────────────────
# 1. CUSTOMERS
# ─────────────────────────────────────────
print("Generating customers...")

customers = []
for _ in range(NUM_CUSTOMERS):
    acquired = random_date(START_DATE, END_DATE)
    customers.append({
        "customer_id":        str(uuid.uuid4()),
        "first_name":         fake.first_name(),
        "last_name":          fake.last_name(),
        "email":              fake.email(),
        "region":             random.choices(REGIONS, REGION_WEIGHTS)[0],
        "acquisition_channel":random.choices(CHANNELS, CHANNEL_WEIGHTS)[0],
        "acquisition_date":   acquired.date(),
        "is_email_subscribed":random.choices([True, False], [0.65, 0.35])[0],
        "created_at":         acquired,
    })

customers_df = pd.DataFrame(customers)
customers_df.to_csv(f"{OUTPUT_DIR}/customers.csv", index=False)
print(f"  ✓ {len(customers_df)} customers")


# ─────────────────────────────────────────
# 2. PRODUCTS
# ─────────────────────────────────────────
print("Generating products...")

adjectives = ["Classic", "Premium", "Essential", "Signature", "Limited", "Everyday", "Pro", "Luxe"]
nouns = {
    "Apparel":      ["Tee", "Hoodie", "Jogger", "Jacket", "Sweater", "Tank"],
    "Footwear":     ["Sneaker", "Boot", "Sandal", "Loafer", "Runner", "Slide"],
    "Accessories":  ["Cap", "Bag", "Belt", "Wallet", "Scarf", "Watch"],
    "Home & Living":["Candle", "Mug", "Throw", "Pillow", "Frame", "Tray"],
    "Beauty":       ["Serum", "Moisturizer", "Cleanser", "Toner", "Balm", "Mist"],
}

products = []
for i in range(NUM_PRODUCTS):
    category = random.choice(CATEGORIES)
    name = f"{random.choice(adjectives)} {random.choice(nouns[category])}"
    cost  = round(random.uniform(8, 80), 2)
    price = round(cost * random.uniform(2.0, 4.5), 2)
    products.append({
        "product_id":   str(uuid.uuid4()),
        "sku":          f"SKU-{str(i+1).zfill(4)}",
        "product_name": name,
        "category":     category,
        "cost_usd":     cost,
        "price_usd":    price,
        "is_active":    random.choices([True, False], [0.90, 0.10])[0],
        "launched_at":  random_date(START_DATE - timedelta(days=365), START_DATE).date(),
    })

products_df = pd.DataFrame(products)
products_df.to_csv(f"{OUTPUT_DIR}/products.csv", index=False)
print(f"  ✓ {len(products_df)} products")


# ─────────────────────────────────────────
# 3. ORDERS + ORDER ITEMS
# ─────────────────────────────────────────
print("Generating orders and order items...")

customer_ids = customers_df["customer_id"].tolist()
product_rows = products_df.to_dict("records")

orders      = []
order_items = []

for _ in range(NUM_ORDERS):
    order_id    = str(uuid.uuid4())
    customer_id = random.choice(customer_ids)
    order_date  = random_date(START_DATE, END_DATE)
    channel     = random.choices(CHANNELS, CHANNEL_WEIGHTS)[0]
    status      = random.choice(ORDER_STATUSES)
    num_items   = random.choices([1, 2, 3, 4, 5], [0.40, 0.30, 0.15, 0.10, 0.05])[0]

    items          = random.sample(product_rows, min(num_items, len(product_rows)))
    order_subtotal = 0.0
    discount_pct   = random.choices([0, 0.10, 0.15, 0.20], [0.60, 0.20, 0.12, 0.08])[0]

    for product in items:
        qty        = random.randint(1, 3)
        unit_price = product["price_usd"]
        line_total = round(unit_price * qty, 2)
        order_subtotal += line_total

        order_items.append({
            "order_item_id": str(uuid.uuid4()),
            "order_id":      order_id,
            "product_id":    product["product_id"],
            "quantity":      qty,
            "unit_price_usd":unit_price,
            "line_total_usd":line_total,
        })

    discount_amount = round(order_subtotal * discount_pct, 2)
    order_revenue   = round(order_subtotal - discount_amount, 2)

    orders.append({
        "order_id":        order_id,
        "customer_id":     customer_id,
        "order_date":      order_date.date(),
        "order_status":    status,
        "channel":         channel,
        "subtotal_usd":    round(order_subtotal, 2),
        "discount_usd":    discount_amount,
        "order_revenue_usd": order_revenue,
        "created_at":      order_date,
    })

orders_df      = pd.DataFrame(orders)
order_items_df = pd.DataFrame(order_items)

orders_df.to_csv(f"{OUTPUT_DIR}/orders.csv", index=False)
order_items_df.to_csv(f"{OUTPUT_DIR}/order_items.csv", index=False)
print(f"  ✓ {len(orders_df)} orders")
print(f"  ✓ {len(order_items_df)} order items")


# ─────────────────────────────────────────
# 4. RETURNS
# ─────────────────────────────────────────
print("Generating returns...")

completed_orders = orders_df[orders_df["order_status"] == "completed"]["order_id"].tolist()
num_returns      = int(len(completed_orders) * RETURN_RATE)
returned_orders  = random.sample(completed_orders, num_returns)

returns = []
for order_id in returned_orders:
    order       = orders_df[orders_df["order_id"] == order_id].iloc[0]
    return_date = datetime.strptime(str(order["order_date"]), "%Y-%m-%d") + timedelta(days=random.randint(3, 30))
    refund_pct  = random.choices([1.0, 0.5], [0.80, 0.20])[0]  # full or partial refund

    returns.append({
        "return_id":      str(uuid.uuid4()),
        "order_id":       order_id,
        "customer_id":    order["customer_id"],
        "return_date":    return_date.date(),
        "return_reason":  random.choice(RETURN_REASONS),
        "refund_usd":     round(order["order_revenue_usd"] * refund_pct, 2),
        "is_full_refund": refund_pct == 1.0,
    })

returns_df = pd.DataFrame(returns)
returns_df.to_csv(f"{OUTPUT_DIR}/returns.csv", index=False)
print(f"  ✓ {len(returns_df)} returns")


# ─────────────────────────────────────────
# 5. GA4 EVENTS
# ─────────────────────────────────────────
print("Generating GA4 events...")

EVENT_TYPES = ["session_start", "page_view", "view_item", "add_to_cart", "begin_checkout", "purchase"]

ga4_events = []
# Generate ~15,000 sessions, some of which convert to purchases
NUM_SESSIONS = 15_000

for _ in range(NUM_SESSIONS):
    session_id  = str(uuid.uuid4())
    user_id     = random.choices(
        customer_ids + [None] * 500,  # mix of known + anonymous
        k=1
    )[0]
    session_start = random_date(START_DATE, END_DATE)
    channel       = random.choices(CHANNELS, CHANNEL_WEIGHTS)[0]
    device        = random.choices(DEVICES, DEVICE_WEIGHTS)[0]
    converts      = random.random() < 0.035  # ~3.5% conversion rate

    # Always fire session_start + some page_views
    events_in_session = ["session_start"]
    num_pageviews = random.randint(1, 8)
    events_in_session += ["page_view"] * num_pageviews

    # Some users view items
    if random.random() > 0.4:
        events_in_session.append("view_item")

    # Some add to cart
    if random.random() > 0.6:
        events_in_session.append("add_to_cart")

    # Some begin checkout
    if random.random() > 0.75:
        events_in_session.append("begin_checkout")

    # Converters get a purchase event
    if converts:
        events_in_session.append("purchase")

    for i, event_type in enumerate(events_in_session):
        event_time = session_start + timedelta(seconds=random.randint(i * 10, i * 60))
        product    = random.choice(product_rows) if event_type in ("view_item", "add_to_cart", "purchase") else None

        ga4_events.append({
            "event_id":        str(uuid.uuid4()),
            "session_id":      session_id,
            "user_id":         user_id,
            "event_name":      event_type,
            "event_timestamp": event_time,
            "channel":         channel,
            "device_category": device,
            "product_id":      product["product_id"] if product else None,
            "event_revenue":   product["price_usd"] if event_type == "purchase" and product else None,
        })

ga4_df = pd.DataFrame(ga4_events)
ga4_df.to_csv(f"{OUTPUT_DIR}/ga4_events.csv", index=False)
print(f"  ✓ {len(ga4_df)} GA4 events across {NUM_SESSIONS} sessions")


# ─────────────────────────────────────────
# SUMMARY
# ─────────────────────────────────────────
print("\n✅ All files generated in ./output/")
print(f"   customers.csv    → {len(customers_df):,} rows")
print(f"   products.csv     → {len(products_df):,} rows")
print(f"   orders.csv       → {len(orders_df):,} rows")
print(f"   order_items.csv  → {len(order_items_df):,} rows")
print(f"   returns.csv      → {len(returns_df):,} rows")
print(f"   ga4_events.csv   → {len(ga4_df):,} rows")
print("\nNext step: Load these CSVs into Snowflake RAW schema.")
print("See setup_snowflake.sql for the full Snowflake setup.")