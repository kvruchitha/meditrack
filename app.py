from flask import Flask, render_template, request, redirect
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

def get_connection():
    return pymysql.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route('/')
def index():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT * FROM equipment")
    equipment = cur.fetchall()

    conn.close()

    return render_template("index.html", equipment=equipment)

@app.route('/add', methods=['GET', 'POST'])
def add_equipment():
    if request.method == 'POST':
        equipment_name = request.form['equipment_name']
        serial_number = request.form['serial_number']
        department = request.form['department']
        purchase_date = request.form['purchase_date']
        status = request.form['status']

        conn = get_connection()
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO equipment
        (equipment_name, serial_number, department, purchase_date, status)
        VALUES (%s,%s,%s,%s,%s)
        """, (
            equipment_name,
            serial_number,
            department,
            purchase_date,
            status
        ))

        conn.commit()
        conn.close()

        return redirect('/')

    return render_template('add_equipment.html')

@app.route('/dashboard')
def dashboard():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) total FROM equipment")
    total = cur.fetchone()

    cur.execute("""
        SELECT COUNT(*) active
        FROM equipment
        WHERE status='Active'
    """)
    active = cur.fetchone()

    cur.execute("""
        SELECT COUNT(*) maintenance
        FROM equipment
        WHERE status='Under Maintenance'
    """)
    maintenance = cur.fetchone()

    conn.close()

    return render_template(
        "dashboard.html",
        total=total,
        active=active,
        maintenance=maintenance
    )

if __name__ == "__main__":
    app.run(debug=True)