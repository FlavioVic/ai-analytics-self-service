"""
Seed script — populates the database with realistic game store data.
Safe to run multiple times (idempotent).

Usage:
    docker compose exec api python scripts/seed_database.py
"""

import random
import sys
from datetime import date, datetime, timedelta, timezone

sys.path.insert(0, "/app")

from app.core.database import SessionLocal, create_tables
from app.models.category import Category
from app.models.customer import Customer
from app.models.order import Order
from app.models.order_item import OrderItem
from app.models.platform import Platform
from app.models.product import Product

SEED = 42
random.seed(SEED)

# ---------------------------------------------------------------------------
# Reference data
# ---------------------------------------------------------------------------

CATEGORIES = ["Ação", "RPG", "FPS", "Esportes", "Aventura", "Indie", "Estratégia", "Simulação"]

PLATFORMS = ["PC", "PlayStation 5", "Xbox Series X|S", "Nintendo Switch", "Steam"]

PRODUCTS = [
    ("Elden Ring", "RPG", 249.90, date(2022, 2, 25)),
    ("God of War Ragnarök", "Ação", 299.90, date(2022, 11, 9)),
    ("FIFA 24", "Esportes", 199.90, date(2023, 9, 29)),
    ("The Legend of Zelda: Tears of the Kingdom", "Aventura", 349.90, date(2023, 5, 12)),
    ("Call of Duty: Modern Warfare III", "FPS", 249.90, date(2023, 11, 10)),
    ("Hollow Knight: Silksong", "Indie", 69.90, date(2023, 6, 1)),
    ("Baldur's Gate 3", "RPG", 199.90, date(2023, 8, 3)),
    ("Forza Motorsport", "Esportes", 249.90, date(2023, 10, 10)),
    ("Alan Wake 2", "Aventura", 199.90, date(2023, 10, 27)),
    ("Cities: Skylines II", "Simulação", 149.90, date(2023, 10, 24)),
    ("Starfield", "RPG", 249.90, date(2023, 9, 6)),
    ("Hades II", "Indie", 89.90, date(2024, 5, 6)),
    ("Civilization VII", "Estratégia", 249.90, date(2025, 2, 11)),
    ("Tekken 8", "Ação", 249.90, date(2024, 1, 26)),
    ("Palworld", "Indie", 99.90, date(2024, 1, 19)),
    ("EA Sports FC 25", "Esportes", 219.90, date(2024, 9, 27)),
    ("Black Myth: Wukong", "Ação", 249.90, date(2024, 8, 20)),
    ("Dragon's Dogma 2", "RPG", 249.90, date(2024, 3, 22)),
    ("Helldivers 2", "FPS", 169.90, date(2024, 2, 8)),
    ("Stardew Valley", "Indie", 44.90, date(2016, 2, 26)),
]

REGIONS = ["Sul", "Sudeste", "Nordeste", "Norte", "Centro-Oeste"]
CITIES_BY_REGION = {
    "Sul": ["Porto Alegre", "Curitiba", "Florianópolis"],
    "Sudeste": ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Campinas"],
    "Nordeste": ["Salvador", "Recife", "Fortaleza", "Natal"],
    "Norte": ["Manaus", "Belém", "Porto Velho"],
    "Centro-Oeste": ["Brasília", "Goiânia", "Campo Grande"],
}
PAYMENT_METHODS = ["pix", "cartao_credito", "boleto", "carteira"]
STATUSES = ["completed", "completed", "completed", "completed", "cancelled", "refunded"]

FIRST_NAMES = [
    "Ana", "Bruno", "Carlos", "Diana", "Eduardo", "Fernanda", "Gabriel",
    "Helena", "Igor", "Julia", "Lucas", "Mariana", "Nicolas", "Olivia",
    "Pedro", "Rafaela", "Samuel", "Tatiana", "Vitor", "Yasmin",
]
LAST_NAMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Lima", "Pereira", "Costa",
    "Ferreira", "Rodrigues", "Alves", "Nascimento", "Martins", "Araújo",
    "Melo", "Barbosa", "Ribeiro", "Carvalho", "Gomes", "Rocha", "Dias",
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def get_or_create(db, model, **kwargs):
    instance = db.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False
    instance = model(**kwargs)
    db.add(instance)
    db.flush()
    return instance, True


def rand_date(start: date, end: date) -> datetime:
    delta = (end - start).days
    return datetime(
        *((start + timedelta(days=random.randint(0, delta))).timetuple()[:3]),
        tzinfo=timezone.utc,
    )


# ---------------------------------------------------------------------------
# Seed
# ---------------------------------------------------------------------------


def seed(db) -> None:
    print("Seeding categories...", end=" ")
    cats = {}
    for name in CATEGORIES:
        obj, _ = get_or_create(db, Category, name=name)
        cats[name] = obj
    db.flush()
    print(f"{len(cats)} categories.")

    print("Seeding platforms...", end=" ")
    plats = {}
    for name in PLATFORMS:
        obj, _ = get_or_create(db, Platform, name=name)
        plats[name] = obj
    db.flush()
    print(f"{len(plats)} platforms.")

    print("Seeding products...", end=" ")
    prods = []
    for name, cat_name, price, rel_date in PRODUCTS:
        obj, created = get_or_create(db, Product, name=name)
        if created:
            obj.price = price
            obj.category_id = cats[cat_name].id
            obj.release_date = rel_date
            obj.release_year = rel_date.year
        prods.append(obj)
    db.flush()
    print(f"{len(prods)} products.")

    print("Seeding customers...", end=" ")
    customers = []
    existing_emails = {e for (e,) in db.query(Customer.email).all()}
    for i in range(200):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        email = f"{first.lower()}.{last.lower()}{i}@example.com"
        if email in existing_emails:
            continue
        region = random.choice(REGIONS)
        city = random.choice(CITIES_BY_REGION[region])
        birth = date(random.randint(1975, 2004), random.randint(1, 12), random.randint(1, 28))
        c = Customer(
            first_name=first,
            last_name=last,
            email=email,
            birth_date=birth,
            region=region,
            city=city,
        )
        db.add(c)
        existing_emails.add(email)
        customers.append(c)
    db.flush()
    print(f"{len(customers)} customers.")

    if not customers:
        customers = db.query(Customer).all()

    print("Seeding orders and items...", end=" ")
    today = date.today()
    start_date = today - timedelta(days=730)
    order_count = 0
    item_count = 0

    for customer in customers:
        num_orders = random.choices([1, 2, 3, 4, 5, 8, 12], weights=[20, 25, 20, 15, 10, 7, 3])[0]
        for _ in range(num_orders):
            order_date = rand_date(start_date, today)
            status = random.choice(STATUSES)
            payment = random.choice(PAYMENT_METHODS)
            order = Order(
                customer_id=customer.id,
                order_date=order_date,
                status=status,
                payment_method=payment,
            )
            db.add(order)
            db.flush()

            total = 0.0
            num_items = random.choices([1, 2, 3], weights=[60, 30, 10])[0]
            chosen_products = random.sample(prods, min(num_items, len(prods)))
            plat_list = list(plats.values())
            for product in chosen_products:
                qty = random.choices([1, 2], weights=[90, 10])[0]
                price = product.price * random.uniform(0.85, 1.1)
                discount = random.choices([0, 5, 10, 15, 20, 30], weights=[50, 15, 15, 10, 7, 3])[0]
                platform = random.choice(plat_list)
                item = OrderItem(
                    order_id=order.id,
                    product_id=product.id,
                    platform_id=platform.id,
                    quantity=qty,
                    price_at_time_of_purchase=round(price, 2),
                    discount_percent=discount,
                    item_date=order_date,
                )
                db.add(item)
                total += qty * price * (1 - discount / 100)
                item_count += 1

            order.total_amount = round(total, 2)
            order_count += 1

    db.commit()
    print(f"{order_count} orders, {item_count} items.")
    print("Done.")


if __name__ == "__main__":
    create_tables()
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()
