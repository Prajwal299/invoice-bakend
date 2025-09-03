# models/seed.py
from ..app import app, db
from .models import GroceryItem

with app.app_context():
    db.create_all()
    if GroceryItem.query.count() == 0:
        items = [
            GroceryItem(name="Rice (1kg)", price=60, stock=20),
            GroceryItem(name="Wheat Flour (1kg)", price=50, stock=15),
            GroceryItem(name="Sugar (1kg)", price=40, stock=25),
            GroceryItem(name="Milk (1L)", price=30, stock=30),
            GroceryItem(name="Eggs (6 pack)", price=45, stock=10),
            GroceryItem(name="Oil (1L)", price=120, stock=12),
        ]
        db.session.bulk_save_objects(items)
        db.session.commit()
    print("Database seeded!")