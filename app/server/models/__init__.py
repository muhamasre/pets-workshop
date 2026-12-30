from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from .breed import Breed
from .dog import Dog
from .accounting import Customer, Supplier, Product, Invoice, InvoiceLine, Expense, Payment

def init_db(app):
    db.init_app(app)
    with app.app_context():
        db.create_all()
