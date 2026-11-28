"""Create demo accounts and sample data. Safe to run more than once.

Run from the backend folder:   python -m scripts.seed_demo
The password is typed when the script runs. It is never stored in the repository.
"""

import getpass
import sys
from sqlmodel import Session, select
from app.auth.security import hash_password
from app.database import engine
from app.menu.models import MenuItem
from app.restaurants.models import Restaurant
from app.reviews.models import Review
from app.users.models import Role, User

USERS = [
    ("demo.admin1@example.com", "Demo Admin One", Role.ADMIN),
    ("demo.admin2@example.com", "Demo Admin Two", Role.ADMIN),
    ("demo.owner1@example.com", "Rahim Owner", Role.OWNER),
    ("demo.owner2@example.com", "Nusrat Owner", Role.OWNER),
    ("demo.customer1@example.com", "Karim Customer", Role.CUSTOMER),
    ("demo.customer2@example.com", "Salma Customer", Role.CUSTOMER),
    ("demo.customer3@example.com", "Tanvir Customer", Role.CUSTOMER),
]

RESTAURANTS = [
    {
        "owner": "demo.owner1@example.com",
        "name": "Kacchi Bhai",
        "area": "Mirpur",
        "cuisine": "Bangladeshi",
        "address": "Road 3, Mirpur 10, Dhaka",
        "description": "Famous for slow-cooked kacchi biryani.",
        "menu": [
            ("Kacchi Biryani", 350.0, "With borhani"),
            ("Chicken Roast", 120.0, None),
            ("Firni", 80.0, "Sweet rice pudding"),
        ],
    },
    {
        "owner": "demo.owner1@example.com",
        "name": "Dhaka Chowmein House",
        "area": "Dhanmondi",
        "cuisine": "Chinese",
        "address": "Road 27, Dhanmondi, Dhaka",
        "description": "Noodles and fried rice since 1998.",
        "menu": [
            ("Chicken Chowmein", 260.0, None),
            ("Fried Rice", 240.0, None),
            ("Sweet and Sour Soup", 180.0, None),
        ],
    },
    {
        "owner": "demo.owner2@example.com",
        "name": "Nusrat's Kitchen",
        "area": "Gulshan",
        "cuisine": "Home-style Bangladeshi",
        "address": "Road 12, Gulshan 1, Dhaka",
        "description": "Home-cooked bhuna, bhorta and fish curry.",
        "menu": [
            ("Beef Bhuna with Rice", 320.0, None),
            ("Hilsa Curry", 450.0, "Seasonal"),
            ("Mixed Bhorta Platter", 150.0, None),
        ],
    },
    {
        "owner": "demo.owner2@example.com",
        "name": "Pizza Corner",
        "area": "Banani",
        "cuisine": "Italian",
        "address": "Road 11, Banani, Dhaka",
        "description": "Wood-fired pizza and pasta.",
        "menu": [
            ("Margherita Pizza", 550.0, None),
            ("Chicken Alfredo Pasta", 480.0, None),
            ("Garlic Bread", 150.0, None),
        ],
    },
]

REVIEWS = [
    ("Kacchi Bhai", "demo.customer1@example.com", (5, 4, 4, 5, 5), "The best kacchi in Mirpur."),
    ("Kacchi Bhai", "demo.customer2@example.com", (4, 3, 3, 4, 4), "Good food, but crowded."),
    ("Dhaka Chowmein House", "demo.customer1@example.com", (4, 4, 5, 4, 4), None),
    ("Dhaka Chowmein House", "demo.customer3@example.com", (3, 3, 4, 3, 3), "Average noodles."),
    ("Nusrat's Kitchen", "demo.customer2@example.com", (5, 5, 5, 4, 5), "Tastes like home."),
    ("Nusrat's Kitchen", "demo.customer3@example.com", (5, 4, 5, 4, 5), "Lovely hilsa curry."),
    ("Pizza Corner", "demo.customer1@example.com", (4, 5, 5, 3, 4), "Great pizza, a bit pricey."),
]

def ask_password() -> str:
    password = getpass.getpass("Password for ALL demo accounts (8 to 128 characters): ")
    if not 8 <= len(password) <= 128:
        sys.exit("The password must have 8 to 128 characters.")
    if getpass.getpass("Type it again: ") != password:
        sys.exit("The passwords do not match.")
    return password

def seed(session: Session, password: str) -> None:
    users: dict[str, User] = {}
    new_users = 0
    for email, name, role in USERS:
        user = session.exec(select(User).where(User.email == email)).first()
        if user is None:
            user = User(
                email=email,
                name=name,
                password_hash=hash_password(password),
                role=role.value,
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            new_users += 1
        users[email] = user

    restaurants: dict[str, Restaurant] = {}
    new_restaurants = 0
    for data in RESTAURANTS:
        owner = users[data["owner"]]
        restaurant = session.exec(
            select(Restaurant).where(
                Restaurant.name == data["name"], Restaurant.owner_id == owner.id
            )
        ).first()
        if restaurant is None:
            restaurant = Restaurant(
                owner_id=owner.id,
                name=data["name"],
                area=data["area"],
                cuisine=data["cuisine"],
                address=data["address"],
                description=data["description"],
            )
            session.add(restaurant)
            session.commit()
            session.refresh(restaurant)
            for dish, price, note in data["menu"]:
                session.add(
                    MenuItem(
                        restaurant_id=restaurant.id,
                        name=dish,
                        price=price,
                        description=note,
                    )
                )
            session.commit()
            new_restaurants += 1
        restaurants[data["name"]] = restaurant

    new_reviews = 0
    for restaurant_name, email, scores, comment in REVIEWS:
        restaurant = restaurants[restaurant_name]
        user = users[email]
        existing = session.exec(
            select(Review).where(
                Review.restaurant_id == restaurant.id, Review.user_id == user.id
            )
        ).first()
        if existing is None:
            taste, atmosphere, cleanliness, price, service = scores
            session.add(
                Review(
                    restaurant_id=restaurant.id,
                    user_id=user.id,
                    taste=taste,
                    atmosphere=atmosphere,
                    cleanliness=cleanliness,
                    price=price,
                    service=service,
                    comment=comment,
                )
            )
            new_reviews += 1
    session.commit()

    print(
        f"Done. Created {new_users} users, {new_restaurants} restaurants "
        f"(with menus) and {new_reviews} reviews."
    )

def main() -> None:
    print(f"Database: {engine.url.render_as_string(hide_password=True)}")
    answer = input("Create the demo data in this database? Type yes to continue: ")
    if answer.strip().lower() != "yes":
        sys.exit("Cancelled.")
    password = ask_password()
    with Session(engine) as session:
        seed(session, password)

if __name__ == "__main__":
    main()
