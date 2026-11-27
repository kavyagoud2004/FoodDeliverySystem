import mysql.connector

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Kavya@22",
    database="food_delivery_system"
)

cursor = db.cursor()