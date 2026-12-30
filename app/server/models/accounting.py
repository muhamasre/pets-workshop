from datetime import date
from . import db

class Customer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'phone': self.phone or '', 'address': self.address or ''}

class Supplier(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(40), nullable=True)
    address = db.Column(db.String(255), nullable=True)
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'phone': self.phone or '', 'address': self.address or ''}

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    thickness = db.Column(db.String(40), nullable=True)
    category = db.Column(db.String(80), nullable=True)
    cost_per_m2 = db.Column(db.Float, nullable=False, default=0)
    sell_per_m2 = db.Column(db.Float, nullable=False, default=0)
    stock_m2 = db.Column(db.Float, nullable=False, default=0)
    def to_dict(self):
        return {'id': self.id, 'name': self.name, 'thickness': self.thickness or '', 'category': self.category or '', 'cost_per_m2': float(self.cost_per_m2), 'sell_per_m2': float(self.sell_per_m2), 'stock_m2': float(self.stock_m2)}

class Invoice(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    number = db.Column(db.String(40), unique=True, nullable=False)
    type = db.Column(db.String(20), nullable=False)
    party_id = db.Column(db.Integer, nullable=True)
    party_name = db.Column(db.String(120), nullable=False)
    invoice_date = db.Column(db.Date, nullable=False, default=date.today)
    subtotal = db.Column(db.Float, nullable=False, default=0)
    discount = db.Column(db.Float, nullable=False, default=0)
    tax = db.Column(db.Float, nullable=False, default=0)
    total = db.Column(db.Float, nullable=False, default=0)
    paid = db.Column(db.Float, nullable=False, default=0)
    notes = db.Column(db.String(500), nullable=True)
    lines = db.relationship('InvoiceLine', backref='invoice', cascade='all, delete-orphan', lazy=True)
    def to_dict(self, include_lines=False):
        result = {'id': self.id, 'number': self.number, 'type': self.type, 'party_id': self.party_id, 'party_name': self.party_name, 'invoice_date': self.invoice_date.isoformat() if self.invoice_date else '', 'subtotal': float(self.subtotal), 'discount': float(self.discount), 'tax': float(self.tax), 'total': float(self.total), 'paid': float(self.paid), 'balance': float(max(0, self.total - self.paid)), 'notes': self.notes or ''}
        if include_lines:
            result['lines'] = [line.to_dict() for line in self.lines]
        return result

class InvoiceLine(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'), nullable=False)
    product_id = db.Column(db.Integer, nullable=True)
    description = db.Column(db.String(200), nullable=False)
    width_m = db.Column(db.Float, nullable=False, default=0)
    height_m = db.Column(db.Float, nullable=False, default=0)
    quantity = db.Column(db.Float, nullable=False, default=1)
    area_m2 = db.Column(db.Float, nullable=False, default=0)
    unit_price = db.Column(db.Float, nullable=False, default=0)
    line_total = db.Column(db.Float, nullable=False, default=0)
    def to_dict(self):
        return {'id': self.id, 'product_id': self.product_id, 'description': self.description, 'width_m': float(self.width_m), 'height_m': float(self.height_m), 'quantity': float(self.quantity), 'area_m2': float(self.area_m2), 'unit_price': float(self.unit_price), 'line_total': float(self.line_total)}

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(80), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    expense_date = db.Column(db.Date, nullable=False, default=date.today)
    def to_dict(self):
        return {'id': self.id, 'description': self.description, 'category': self.category, 'amount': float(self.amount), 'expense_date': self.expense_date.isoformat() if self.expense_date else ''}

class Payment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    party_type = db.Column(db.String(20), nullable=False)
    party_id = db.Column(db.Integer, nullable=True)
    party_name = db.Column(db.String(120), nullable=False)
    invoice_id = db.Column(db.Integer, db.ForeignKey('invoice.id'), nullable=True)
    amount = db.Column(db.Float, nullable=False)
    method = db.Column(db.String(40), nullable=False, default='نقدي')
    payment_date = db.Column(db.Date, nullable=False, default=date.today)
    note = db.Column(db.String(255), nullable=True)
    def to_dict(self):
        return {'id': self.id, 'party_type': self.party_type, 'party_id': self.party_id, 'party_name': self.party_name, 'invoice_id': self.invoice_id, 'amount': float(self.amount), 'method': self.method, 'payment_date': self.payment_date.isoformat() if self.payment_date else '', 'note': self.note or ''}
