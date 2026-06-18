from flask import Flask, render_template, request, redirect, flash
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "meditrack_secret_key"


# ---------------------------
# DATABASE CONNECTION
# ---------------------------
def get_connection():
    try:
        return pymysql.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME"),
            cursorclass=pymysql.cursors.DictCursor,
            charset="utf8mb4",
            connect_timeout=10
        )
    except Exception as e:
        print("❌ Database connection failed:", e)
        raise


# ---------------------------
# HOME PAGE (LIST EQUIPMENT)
# ---------------------------
@app.route('/')
def index():
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM equipment")
            equipment = cur.fetchall()
        return render_template("index.html", equipment=equipment)
    except Exception as e:
        print("❌ Error fetching equipment:", e)
        return "Database Error"
    finally:
        conn.close()


# ---------------------------
# ADD EQUIPMENT
# ---------------------------
@app.route('/add', methods=['GET', 'POST'])
def add_equipment():
    if request.method == 'POST':
        equipment_name = request.form['equipment_name']
        serial_number = request.form['serial_number']
        department = request.form['department']
        purchase_date = request.form['purchase_date']
        status = request.form['status']

        conn = get_connection()
        try:
            with conn.cursor() as cur:
                sql = """
                INSERT INTO equipment
                (equipment_name, serial_number, department, purchase_date, status)
                VALUES (%s, %s, %s, %s, %s)
                """
                cur.execute(sql, (
                    equipment_name,
                    serial_number,
                    department,
                    purchase_date,
                    status
                ))

            conn.commit()
            flash("Equipment added successfully!", "success")
            return redirect('/')

        except Exception as e:
            print("❌ Insert error:", e)
            flash("Error adding equipment", "danger")
            return redirect('/add')

        finally:
            conn.close()

    return render_template('add_equipment.html')


# ---------------------------
# DASHBOARD
# ---------------------------
@app.route('/dashboard')
def dashboard():
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute("SELECT COUNT(*) AS total FROM equipment")
            total = cur.fetchone()["total"]

            cur.execute("""
                SELECT COUNT(*) AS active
                FROM equipment
                WHERE status='Active'
            """)
            active = cur.fetchone()["active"]

            cur.execute("""
                SELECT COUNT(*) AS maintenance
                FROM equipment
                WHERE status='Under Maintenance'
            """)
            maintenance = cur.fetchone()["maintenance"]

        return render_template(
            "dashboard.html",
            total=total,
            active=active,
            maintenance=maintenance
        )

    except Exception as e:
        print("❌ Dashboard error:", e)
        return "Dashboard Error"

    finally:
        conn.close()


# ---------------------------
# RUN APP
# ---------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)