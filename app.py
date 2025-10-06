from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

# Initialize database
from models import init_db, get_db_connection
init_db()

# Home route
@app.route('/')
def index():
    conn = get_db_connection()
    
    # Get statistics for the dashboard
    total_products = conn.execute('SELECT COUNT(*) FROM Product').fetchone()[0]
    total_locations = conn.execute('SELECT COUNT(*) FROM Location').fetchone()[0]
    total_movements = conn.execute('SELECT COUNT(*) FROM ProductMovement').fetchone()[0]
    
    # Get recent movements
    recent_movements = conn.execute('''
        SELECT pm.*, p.name as product_name, 
               fl.name as from_location_name, 
               tl.name as to_location_name
        FROM ProductMovement pm
        LEFT JOIN Product p ON pm.product_id = p.product_id
        LEFT JOIN Location fl ON pm.from_location = fl.location_id
        LEFT JOIN Location tl ON pm.to_location = tl.location_id
        ORDER BY pm.timestamp DESC LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return render_template('base.html', 
                         total_products=total_products,
                         total_locations=total_locations,
                         total_movements=total_movements,
                         recent_movements=recent_movements)

# Product Management
@app.route('/products')
def products():
    conn = get_db_connection()
    products = conn.execute('SELECT * FROM Product ORDER BY product_id').fetchall()
    conn.close()
    return render_template('products.html', products=products)

@app.route('/add_product', methods=['POST'])
def add_product():
    product_id = request.form['product_id']
    name = request.form['name']
    description = request.form['description']
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Product (product_id, name, description) VALUES (?, ?, ?)',
                    (product_id, name, description))
        conn.commit()
        flash('Product added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Product ID already exists!', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('products'))

@app.route('/edit_product/<product_id>', methods=['POST'])
def edit_product(product_id):
    name = request.form['name']
    description = request.form['description']
    
    conn = get_db_connection()
    conn.execute('UPDATE Product SET name = ?, description = ? WHERE product_id = ?',
                (name, description, product_id))
    conn.commit()
    conn.close()
    
    flash('Product updated successfully!', 'success')
    return redirect(url_for('products'))

@app.route('/delete_product/<product_id>')
def delete_product(product_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Product WHERE product_id = ?', (product_id,))
    conn.commit()
    conn.close()
    
    flash('Product deleted successfully!', 'success')
    return redirect(url_for('products'))

# Location Management
@app.route('/locations')
def locations():
    conn = get_db_connection()
    locations = conn.execute('SELECT * FROM Location ORDER BY location_id').fetchall()
    conn.close()
    return render_template('locations.html', locations=locations)

@app.route('/add_location', methods=['POST'])
def add_location():
    location_id = request.form['location_id']
    name = request.form['name']
    address = request.form['address']
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO Location (location_id, name, address) VALUES (?, ?, ?)',
                    (location_id, name, address))
        conn.commit()
        flash('Location added successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Location ID already exists!', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('locations'))

@app.route('/edit_location/<location_id>', methods=['POST'])
def edit_location(location_id):
    name = request.form['name']
    address = request.form['address']
    
    conn = get_db_connection()
    conn.execute('UPDATE Location SET name = ?, address = ? WHERE location_id = ?',
                (name, address, location_id))
    conn.commit()
    conn.close()
    
    flash('Location updated successfully!', 'success')
    return redirect(url_for('locations'))

@app.route('/delete_location/<location_id>')
def delete_location(location_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Location WHERE location_id = ?', (location_id,))
    conn.commit()
    conn.close()
    
    flash('Location deleted successfully!', 'success')
    return redirect(url_for('locations'))

# Product Movement Management
@app.route('/movements')
def movements():
    conn = get_db_connection()
    movements = conn.execute('''
        SELECT pm.*, p.name as product_name, 
               fl.name as from_location_name, 
               tl.name as to_location_name
        FROM ProductMovement pm
        LEFT JOIN Product p ON pm.product_id = p.product_id
        LEFT JOIN Location fl ON pm.from_location = fl.location_id
        LEFT JOIN Location tl ON pm.to_location = tl.location_id
        ORDER BY pm.timestamp DESC
    ''').fetchall()
    
    products = conn.execute('SELECT * FROM Product').fetchall()
    locations = conn.execute('SELECT * FROM Location').fetchall()
    conn.close()
    
    return render_template('movements.html', 
                         movements=movements, 
                         products=products, 
                         locations=locations)

@app.route('/add_movement', methods=['POST'])
def add_movement():
    movement_id = str(uuid.uuid4())[:8]
    timestamp = datetime.now().isoformat()
    from_location = request.form['from_location'] or None
    to_location = request.form['to_location'] or None
    product_id = request.form['product_id']
    qty = int(request.form['qty'])
    
    # Validate that both from and to locations are not the same
    if from_location and to_location and from_location == to_location:
        flash('From and To locations cannot be the same!', 'error')
        return redirect(url_for('movements'))
    
    # Validate that at least one location is provided
    if not from_location and not to_location:
        flash('Either From Location or To Location must be provided!', 'error')
        return redirect(url_for('movements'))
    
    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO ProductMovement 
            (movement_id, timestamp, from_location, to_location, product_id, qty)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (movement_id, timestamp, from_location, to_location, product_id, qty))
        conn.commit()
        flash('Product movement added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding movement: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('movements'))

@app.route('/edit_movement/<movement_id>')
def edit_movement(movement_id):
    conn = get_db_connection()
    movement = conn.execute('''
        SELECT * FROM ProductMovement WHERE movement_id = ?
    ''', (movement_id,)).fetchone()
    
    products = conn.execute('SELECT * FROM Product').fetchall()
    locations = conn.execute('SELECT * FROM Location').fetchall()
    conn.close()
    
    return render_template('edit_movement.html', 
                         movement=movement, 
                         products=products, 
                         locations=locations)

@app.route('/update_movement/<movement_id>', methods=['POST'])
def update_movement(movement_id):
    from_location = request.form['from_location'] or None
    to_location = request.form['to_location'] or None
    product_id = request.form['product_id']
    qty = int(request.form['qty'])
    
    # Validate that both from and to locations are not the same
    if from_location and to_location and from_location == to_location:
        flash('From and To locations cannot be the same!', 'error')
        return redirect(url_for('edit_movement', movement_id=movement_id))
    
    # Validate that at least one location is provided
    if not from_location and not to_location:
        flash('Either From Location or To Location must be provided!', 'error')
        return redirect(url_for('edit_movement', movement_id=movement_id))
    
    conn = get_db_connection()
    try:
        conn.execute('''
            UPDATE ProductMovement 
            SET from_location = ?, to_location = ?, product_id = ?, qty = ?
            WHERE movement_id = ?
        ''', (from_location, to_location, product_id, qty, movement_id))
        conn.commit()
        flash('Product movement updated successfully!', 'success')
    except Exception as e:
        flash(f'Error updating movement: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('movements'))

@app.route('/delete_movement/<movement_id>')
def delete_movement(movement_id):
    conn = get_db_connection()
    conn.execute('DELETE FROM ProductMovement WHERE movement_id = ?', (movement_id,))
    conn.commit()
    conn.close()
    
    flash('Product movement deleted successfully!', 'success')
    return redirect(url_for('movements'))

# Balance Report
@app.route('/balance')
def balance():
    conn = get_db_connection()
    
    # Calculate balance by processing all movements
    balance_data = {}
    
    movements = conn.execute('''
        SELECT * FROM ProductMovement ORDER BY timestamp
    ''').fetchall()
    
    for movement in movements:
        product_id = movement['product_id']
        from_location = movement['from_location']
        to_location = movement['to_location']
        qty = movement['qty']
        
        # Remove from source location
        if from_location:
            key = (product_id, from_location)
            if key in balance_data:
                balance_data[key] -= qty
            else:
                balance_data[key] = -qty
        
        # Add to destination location
        if to_location:
            key = (product_id, to_location)
            if key in balance_data:
                balance_data[key] += qty
            else:
                balance_data[key] = qty
    
    # Prepare final balance data with product and location names
    final_balance = []
    for (product_id, location_id), quantity in balance_data.items():
        if quantity > 0:  # Only show positive quantities
            product = conn.execute('SELECT name FROM Product WHERE product_id = ?', 
                                 (product_id,)).fetchone()
            location = conn.execute('SELECT name FROM Location WHERE location_id = ?', 
                                  (location_id,)).fetchone()
            
            if product and location:
                final_balance.append({
                    'product_id': product_id,
                    'product_name': product['name'],
                    'location_id': location_id,
                    'location_name': location['name'],
                    'quantity': quantity
                })
    
    conn.close()
    
    return render_template('balance.html', balance_data=final_balance)

if __name__ == '__main__':
    app.run(debug=True)