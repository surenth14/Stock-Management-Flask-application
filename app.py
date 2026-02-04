
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Needed for session management

# In-memory storage for stock items (replace with a database for production)
stock_items = []
next_id = 1

# In-memory storage for users (replace with a database for production)
users = [
    {'id': 1, 'username': 'admin', 'password': 'password123', 'role': 'admin'},
    {'id': 2, 'username': 'user', 'password': 'password456', 'role': 'user'}
]

@app.route('/')
def index():
    if 'username' in session:
        return render_template('index.html', stock_items=stock_items, role=session.get('role'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = next((u for u in users if u['username'] == username and u['password'] == password), None)
        
        if user:
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('index'))
        else:
            return 'Invalid credentials'
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    session.pop('role', None)
    return redirect(url_for('login'))

# Routes for stock management (accessible based on role)
def requires_role(role):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'username' not in session or session.get('role') != role:
                return 'Unauthorized access', 403 # Forbidden
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/add', methods=['POST'])
# @requires_role('admin') # Uncomment to restrict to admin
def add_item():
    global next_id
    name = request.form['name']
    quantity = int(request.form['quantity'])
    price = float(request.form['price'])
    stock_items.append({'id': next_id, 'name': name, 'quantity': quantity, 'price': price})
    next_id += 1
    return redirect(url_for('index'))

@app.route('/update/<int:item_id>', methods=['GET', 'POST'])
# @requires_role('admin') # Uncomment to restrict to admin
def update_item(item_id):
    item = next((item for item in stock_items if item['id'] == item_id), None)
    if item is None:
        return "Item not found", 404

    if request.method == 'POST':
        item['name'] = request.form['name']
        item['quantity'] = int(request.form['quantity'])
        item['price'] = float(request.form['price'])
        return redirect(url_for('index'))
    
    return render_template('update.html', item=item)

@app.route('/delete/<int:item_id>')
# @requires_role('admin') # Uncomment to restrict to admin
def delete_item(item_id):
    global stock_items
    stock_items = [item for item in stock_items if item['id'] != item_id]
    return redirect(url_for('index'))

if __name__ == '__main__':
    # Import 'wraps' here if not globally imported
    from functools import wraps 
    app.run(debug=True)
