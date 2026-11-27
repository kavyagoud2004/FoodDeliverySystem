from flask import Flask, render_template, request,redirect
from database.db_config import cursor, db
import mysql.connector

app = Flask(__name__)

# HOME PAGE
@app.route('/')
def home():
    return render_template('index.html')


# RESTAURANTS PAGE
@app.route('/restaurants')
def restaurants():

    query = "SELECT * FROM restaurants"
    cursor.execute(query)

    data = cursor.fetchall()

    return render_template('restaurants.html', restaurants=data)


# REGISTER PAGE
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        address = request.form['address']
        password = request.form['password']

        query = """
        INSERT INTO customers(name, email, phone, address, password)
        VALUES (%s, %s, %s, %s, %s)
        """

        values = (name, email, phone, address, password)

        cursor.execute(query, values)
        db.commit()

        return "Registration Successful"

    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        query = """
        SELECT * FROM customers
        WHERE email=%s AND password=%s
        """

        values = (email, password)

        cursor.execute(query, values)

        user = cursor.fetchone()

        if user:
            return "Login Successful"

        else:
            return "Invalid Email or Password"

    return render_template('login.html')

@app.route('/menu')
def menu():

    query = """
    SELECT food_items.food_id,
           food_items.food_name,
           food_items.price,
           food_items.category,
           restaurants.restaurant_name
    FROM food_items
    JOIN restaurants
    ON food_items.restaurant_id = restaurants.restaurant_id
    """

    cursor.execute(query)
    foods = cursor.fetchall()

    return render_template('menu.html', foods=foods)

@app.route('/add_to_cart/<int:food_id>/<int:customer_id>')
def add_to_cart(food_id, customer_id):

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Kavya@22",
        database="food_delivery_system"
    )

    cursor = connection.cursor()

    query = """
    INSERT INTO cart (customer_id, food_id, quantity)
    VALUES (%s, %s, %s)
    """

    values = (customer_id, food_id, 1)

    cursor.execute(query, values)

    connection.commit()

    connection.close()

    return redirect('/menu')


@app.route('/remove_from_cart/<int:cart_id>')
def remove_from_cart(cart_id):

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Kavya@22",
        database="food_delivery_system"
    )

    cursor = connection.cursor()

    query = "DELETE FROM cart WHERE cart_id = %s"

    cursor.execute(query, (cart_id,))

    connection.commit()

    connection.close()

    return redirect('/cart/1')
@app.route('/cart/<int:customer_id>')
def cart(customer_id):

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Kavya@22",
        database="food_delivery_system"
    )

    cursor = connection.cursor(dictionary=True)

    query = """
    SELECT cart.cart_id,
           food_items.food_name,
           food_items.price,
           cart.quantity
    FROM cart
    JOIN food_items
    ON cart.food_id = food_items.food_id
    WHERE cart.customer_id = %s
    """

    cursor.execute(query, (customer_id,))

    cart_items = cursor.fetchall()

    total_price = 0

    for item in cart_items:
        total_price += item['price'] * item['quantity']

    connection.close()

    return render_template(
        'cart.html',
        cart_items=cart_items,
        total_price=total_price,
        customer_id=customer_id
    )

@app.route('/place_order/<int:customer_id>', methods=['POST'])
def place_order(customer_id):

    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Kavya@22",
        database="food_delivery_system"
    )

    cursor = connection.cursor()

    cursor.execute("""
        SELECT SUM(f.price * c.quantity)
        FROM cart c
        JOIN food_items f
        ON c.food_id = f.food_id
        WHERE c.customer_id=%s
    """, (customer_id,))

    total = cursor.fetchone()[0]

    cursor.execute("""
        INSERT INTO orders(customer_id,total_amount)
        VALUES(%s,%s)
    """, (customer_id, total))

    cursor.execute(
        "DELETE FROM cart WHERE customer_id=%s",
        (customer_id,)
    )

    connection.commit()

    cursor.close()
    connection.close()

    return "Order Placed Successfully!"

if __name__ == '__main__':
    app.run(debug=True)