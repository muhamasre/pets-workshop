import os
from datetime import date
from flask import Flask, jsonify, request
from models import init_db, db, Customer, Supplier, Product, Invoice, InvoiceLine, Expense, Payment

base_dir = os.path.abspath(os.path.dirname(__file__))
app = Flask(__name__)
db_path = os.environ.get('DATABASE_PATH', os.path.join(base_dir, 'glass-accounting.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
init_db(app)

@app.after_request
def add_cors_headers(response):
    response.headers['Access-Control-Allow-Origin'] = '*'
    response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
    response.headers['Access-Control-Allow-Methods'] = 'GET,POST,PUT,DELETE,OPTIONS'
    return response


def parse_date(value):
    if not value:
        return date.today()
    return date.fromisoformat(value)


def crud_list(model):
    return jsonify([item.to_dict() for item in model.query.order_by(model.id.desc()).all()])


def seed_demo_data():
    if Customer.query.count() or Product.query.count():
        return
    customers = [Customer(name='مؤسسة النور للواجهات', phone='0501234567', address='الرياض'), Customer(name='شركة الديار للمقاولات', phone='0557654321', address='جدة')]
    suppliers = [Supplier(name='مصنع الزجاج الوطني', phone='0112345678', address='الدمام'), Supplier(name='المورد المتحدة', phone='0119876543', address='الرياض')]
    products = [Product(name='زجاج شفاف 6 مم', thickness='6 مم', category='زجاج شفاف', cost_per_m2=85, sell_per_m2=110, stock_m2=320), Product(name='زجاج عاكس فضي 8 مم', thickness='8 مم', category='زجاج عاكس', cost_per_m2=145, sell_per_m2=185, stock_m2=180), Product(name='زجاج سكريت أزرق', thickness='10 مم', category='زجاج ملون', cost_per_m2=170, sell_per_m2=220, stock_m2=95)]
    db.session.add_all(customers + suppliers + products)
    db.session.flush()
    invoice = Invoice(number='INV-1001', type='sale', party_id=customers[0].id, party_name=customers[0].name, invoice_date=date.today(), subtotal=660, discount=0, tax=99, total=759, paid=400)
    db.session.add(invoice)
    db.session.flush()
    db.session.add(InvoiceLine(invoice_id=invoice.id, product_id=products[0].id, description='زجاج شفاف 6 مم', width_m=1.5, height_m=2.0, quantity=2, area_m2=6.0, unit_price=110, line_total=660))
    db.session.add_all([Expense(description='إيجار الورشة', category='تشغيل', amount=1800, expense_date=date.today()), Expense(description='قطع وأدوات', category='مصروفات', amount=320, expense_date=date.today())])
    db.session.commit()

with app.app_context():
    seed_demo_data()


@app.route('/api/health')
def health():
    return jsonify({'status': 'ok'})

@app.route('/api/customers', methods=['GET', 'POST'])
def customers():
    if request.method == 'GET':
        return crud_list(Customer)
    data = request.get_json() or {}
    if not str(data.get('name', '')).strip():
        return jsonify({'error': 'اسم العميل مطلوب'}), 400
    item = Customer(name=data['name'].strip(), phone=str(data.get('phone', '')).strip(), address=str(data.get('address', '')).strip())
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201

@app.route('/api/customers/<int:item_id>', methods=['PUT', 'DELETE'])
def customer_detail(item_id):
    item = Customer.query.get_or_404(item_id)
    if request.method == 'DELETE':
        db.session.delete(item)
        db.session.commit()
        return jsonify({'ok': True})
    data = request.get_json() or {}
    item.name = data.get('name', item.name).strip()
    item.phone = str(data.get('phone', item.phone or '')).strip()
    item.address = str(data.get('address', item.address or '')).strip()
    db.session.commit()
    return jsonify(item.to_dict())

@app.route('/api/suppliers', methods=['GET', 'POST'])
def suppliers():
    if request.method == 'GET':
        return crud_list(Supplier)
    data = request.get_json() or {}
    if not str(data.get('name', '')).strip():
        return jsonify({'error': 'اسم المورد مطلوب'}), 400
    item = Supplier(name=data['name'].strip(), phone=str(data.get('phone', '')).strip(), address=str(data.get('address', '')).strip())
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201

@app.route('/api/suppliers/<int:item_id>', methods=['PUT', 'DELETE'])
def supplier_detail(item_id):
    item = Supplier.query.get_or_404(item_id)
    if request.method == 'DELETE':
        db.session.delete(item)
        db.session.commit()
        return jsonify({'ok': True})
    data = request.get_json() or {}
    item.name = data.get('name', item.name).strip()
    item.phone = str(data.get('phone', item.phone or '')).strip()
    item.address = str(data.get('address', item.address or '')).strip()
    db.session.commit()
    return jsonify(item.to_dict())

@app.route('/api/products', methods=['GET', 'POST'])
def products():
    if request.method == 'GET':
        return crud_list(Product)
    data = request.get_json() or {}
    if not str(data.get('name', '')).strip():
        return jsonify({'error': 'اسم الصنف مطلوب'}), 400
    item = Product(name=data['name'].strip(), thickness=str(data.get('thickness', '')).strip(), category=str(data.get('category', '')).strip(), cost_per_m2=float(data.get('cost_per_m2', 0) or 0), sell_per_m2=float(data.get('sell_per_m2', 0) or 0), stock_m2=float(data.get('stock_m2', 0) or 0))
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201

@app.route('/api/products/<int:item_id>', methods=['PUT', 'DELETE'])
def product_detail(item_id):
    item = Product.query.get_or_404(item_id)
    if request.method == 'DELETE':
        db.session.delete(item)
        db.session.commit()
        return jsonify({'ok': True})
    data = request.get_json() or {}
    item.name = data.get('name', item.name).strip()
    item.thickness = str(data.get('thickness', item.thickness or '')).strip()
    item.category = str(data.get('category', item.category or '')).strip()
    item.cost_per_m2 = float(data.get('cost_per_m2', item.cost_per_m2) or 0)
    item.sell_per_m2 = float(data.get('sell_per_m2', item.sell_per_m2) or 0)
    item.stock_m2 = float(data.get('stock_m2', item.stock_m2) or 0)
    db.session.commit()
    return jsonify(item.to_dict())

@app.route('/api/calculate-area', methods=['POST'])
def calculate_area():
    data = request.get_json() or {}
    width = float(data.get('width_m', 0) or 0)
    height = float(data.get('height_m', 0) or 0)
    quantity = float(data.get('quantity', 1) or 1)
    unit_price = float(data.get('unit_price', 0) or 0)
    area = round(width * height * quantity, 4)
    return jsonify({'area_m2': area, 'line_total': round(area * unit_price, 2)})

@app.route('/api/invoices', methods=['GET', 'POST'])
def invoices():
    if request.method == 'GET':
        return jsonify([invoice.to_dict(True) for invoice in Invoice.query.order_by(Invoice.id.desc()).all()])
    data = request.get_json() or {}
    invoice_type = data.get('type', 'sale')
    party_name = str(data.get('party_name', '')).strip()
    if not party_name:
        return jsonify({'error': 'طرف الفاتورة مطلوب'}), 400
    number = str(data.get('number', '')).strip() or ('INV-' + str(Invoice.query.count() + 1001))
    if Invoice.query.filter_by(number=number).first():
        return jsonify({'error': 'رقم الفاتورة مستخدم'}), 400
    subtotal = 0.0
    invoice = Invoice(number=number, type=invoice_type, party_id=data.get('party_id'), party_name=party_name, invoice_date=parse_date(data.get('invoice_date')), discount=float(data.get('discount', 0) or 0), tax=float(data.get('tax', 0) or 0), paid=float(data.get('paid', 0) or 0), notes=str(data.get('notes', '')).strip())
    db.session.add(invoice)
    db.session.flush()
    for raw in data.get('lines', []):
        width = float(raw.get('width_m', 0) or 0)
        height = float(raw.get('height_m', 0) or 0)
        quantity = float(raw.get('quantity', 1) or 1)
        unit_price = float(raw.get('unit_price', 0) or 0)
        area = round(width * height * quantity, 4)
        line_total = round(area * unit_price, 2)
        subtotal += line_total
        db.session.add(InvoiceLine(invoice_id=invoice.id, product_id=raw.get('product_id'), description=str(raw.get('description', '')).strip() or 'صنف زجاج', width_m=width, height_m=height, quantity=quantity, area_m2=area, unit_price=unit_price, line_total=line_total))
        product = db.session.get(Product, raw.get('product_id')) if raw.get('product_id') else None
        if product:
            product.stock_m2 = max(0, product.stock_m2 - area) if invoice_type == 'sale' else product.stock_m2 + area
    invoice.subtotal = round(subtotal, 2)
    invoice.total = round(subtotal - invoice.discount + invoice.tax, 2)
    invoice.paid = min(invoice.paid, invoice.total)
    db.session.commit()
    return jsonify(invoice.to_dict(True)), 201

@app.route('/api/invoices/<int:item_id>', methods=['GET', 'DELETE'])
def invoice_detail(item_id):
    invoice = Invoice.query.get_or_404(item_id)
    if request.method == 'DELETE':
        db.session.delete(invoice)
        db.session.commit()
        return jsonify({'ok': True})
    return jsonify(invoice.to_dict(True))

@app.route('/api/expenses', methods=['GET', 'POST'])
def expenses():
    if request.method == 'GET':
        return jsonify([item.to_dict() for item in Expense.query.order_by(Expense.id.desc()).all()])
    data = request.get_json() or {}
    if not str(data.get('description', '')).strip():
        return jsonify({'error': 'وصف المصروف مطلوب'}), 400
    item = Expense(description=data['description'].strip(), category=str(data.get('category', 'عام')).strip(), amount=float(data.get('amount', 0) or 0), expense_date=parse_date(data.get('expense_date')))
    db.session.add(item)
    db.session.commit()
    return jsonify(item.to_dict()), 201

@app.route('/api/expenses/<int:item_id>', methods=['DELETE'])
def expense_detail(item_id):
    item = Expense.query.get_or_404(item_id)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'ok': True})

@app.route('/api/payments', methods=['GET', 'POST'])
def payments():
    if request.method == 'GET':
        return jsonify([item.to_dict() for item in Payment.query.order_by(Payment.id.desc()).all()])
    data = request.get_json() or {}
    amount = float(data.get('amount', 0) or 0)
    party_name = str(data.get('party_name', '')).strip()
    if amount <= 0 or not party_name:
        return jsonify({'error': 'أدخل الطرف والمبلغ بشكل صحيح'}), 400
    item = Payment(party_type=str(data.get('party_type', 'customer')), party_id=data.get('party_id'), party_name=party_name, invoice_id=data.get('invoice_id'), amount=amount, method=str(data.get('method', 'نقدي')), payment_date=parse_date(data.get('payment_date')), note=str(data.get('note', '')).strip())
    db.session.add(item)
    invoice = db.session.get(Invoice, data.get('invoice_id')) if data.get('invoice_id') else None
    if invoice:
        if amount > invoice.total - invoice.paid:
            db.session.rollback()
            return jsonify({'error': 'المبلغ يتجاوز الرصيد المتبقي للفاتورة'}), 400
        invoice.paid += amount
    db.session.commit()
    return jsonify(item.to_dict()), 201

@app.route('/api/payments/<int:item_id>', methods=['DELETE'])
def payment_detail(item_id):
    item = Payment.query.get_or_404(item_id)
    invoice = db.session.get(Invoice, item.invoice_id) if item.invoice_id else None
    if invoice:
        invoice.paid = max(0, invoice.paid - item.amount)
    db.session.delete(item)
    db.session.commit()
    return jsonify({'ok': True})

@app.route('/api/dashboard')
def dashboard():
    sales = Invoice.query.filter_by(type='sale').all()
    purchases = Invoice.query.filter_by(type='purchase').all()
    sales_total = sum(item.total for item in sales)
    purchase_total = sum(item.total for item in purchases)
    expenses = sum(item.amount for item in Expense.query.all())
    receivables = sum(max(0, item.total - item.paid) for item in sales)
    payables = sum(max(0, item.total - item.paid) for item in purchases)
    payments = sum(item.amount for item in Payment.query.all())
    area = sum(line.area_m2 for line in InvoiceLine.query.join(Invoice).filter(Invoice.type == 'sale').all())
    return jsonify({'sales': round(sales_total, 2), 'purchases': round(purchase_total, 2), 'expenses': round(expenses, 2), 'receivables': round(receivables, 2), 'payables': round(payables, 2), 'payments': round(payments, 2), 'sales_area_m2': round(area, 2), 'customers': Customer.query.count(), 'suppliers': Supplier.query.count(), 'products': Product.query.count(), 'recent_invoices': [item.to_dict() for item in Invoice.query.order_by(Invoice.id.desc()).limit(5).all()]})

if __name__ == '__main__':
    app.run(debug=True, port=5100)
