# app.py
from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from datetime import datetime
import uuid

app = Flask(__name__)
app.config.from_object('config.Config')
db = SQLAlchemy(app)
CORS(app)  # Restrict CORS to React frontend

# Import models after db is initialized to avoid circular import
from models.models import GroceryItem, Customer, Invoice, InvoiceItem

# Create database tables if they don't exist
with app.app_context():
    db.create_all()

@app.route('/api/grocery-items', methods=['GET'])
def get_grocery_items():
    try:
        items = GroceryItem.query.all()
        return jsonify([{
            'id': item.id,
            'name': item.name,
            'price': item.price,
            'stock': item.stock
        } for item in items])
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/invoices', methods=['POST'])
def create_invoice():
    try:
        data = request.json
        customer_data = data.get('customer')
        items_data = data.get('items')
        invoice_number = data.get('invoiceNumber')

        if not customer_data or not items_data or not invoice_number:
            return jsonify({'error': 'Missing required data'}), 400

        # Create customer
        customer = Customer(
            name=customer_data['name'],
            phone=customer_data['phone'],
            address=customer_data['address']
        )
        db.session.add(customer)
        db.session.flush()  # Get customer.id

        # Validate stock and calculate totals
        subtotal = 0
        for item_data in items_data:
            grocery_item = GroceryItem.query.get(item_data['id'])
            if not grocery_item:
                return jsonify({'error': f'Item {item_data["id"]} not found'}), 400
            if grocery_item.stock < item_data['quantity']:
                return jsonify({'error': f'Insufficient stock for {grocery_item.name}'}), 400
            subtotal += item_data['total']

        tax = subtotal * 0.18
        total = subtotal + tax

        # Create invoice
        invoice = Invoice(
            invoice_number=invoice_number,
            date=datetime.utcnow(),
            customer_id=customer.id,
            subtotal=subtotal,
            tax=tax,
            total=total
        )
        db.session.add(invoice)
        db.session.flush()  # Get invoice.id

        # Create invoice items and update stock
        for item_data in items_data:
            grocery_item = GroceryItem.query.get(item_data['id'])
            invoice_item = InvoiceItem(
                invoice_id=invoice.id,
                grocery_item_id=grocery_item.id,
                quantity=item_data['quantity'],
                price=grocery_item.price,
                total=item_data['total']
            )
            db.session.add(invoice_item)
            grocery_item.stock -= item_data['quantity']

        db.session.commit()

        return jsonify({
            'message': 'Invoice created successfully',
            'invoice_id': invoice.id,
            'invoice_number': invoice.invoice_number
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@app.route('/api/add-grocery-items-in-store', methods=['POST'])
def add_grocery_item_in_store():
    try:
        data = request.json
        name = data.get('name')
        price = data.get('price')
        stock = data.get('stock')

        # Validate input
        if not name or not isinstance(name, str) or len(name.strip()) == 0:
            return jsonify({'error': 'Name is required and must be a non-empty string'}), 400
        if not isinstance(price, (int, float)) or price <= 0:
            return jsonify({'error': 'Price must be a positive number'}), 400
        if not isinstance(stock, int) or stock < 0:
            return jsonify({'error': 'Stock must be a non-negative integer'}), 400

        # Check if item already exists
        existing_item = GroceryItem.query.filter_by(name=name.strip()).first()
        if existing_item:
            return jsonify({'error': f'Item "{name}" already exists'}), 400

        # Create new grocery item
        new_item = GroceryItem(
            name=name.strip(),
            price=float(price),
            stock=stock
        )
        db.session.add(new_item)
        db.session.commit()

        return jsonify({
            'message': 'Grocery item added successfully',
            'item': {
                'id': new_item.id,
                'name': new_item.name,
                'price': new_item.price,
                'stock': new_item.stock
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500



if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)