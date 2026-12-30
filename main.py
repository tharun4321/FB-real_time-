from fastapi import FastAPI
from datetime import datetime
import sqlite3

app = FastAPI()

DB_NAME = "foodbridge.db"


# Helper function to connect to SQLite
def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row  # Lets us access columns by name
    return conn


# Create tables and insert starter data on startup
def init_db():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_name TEXT NOT NULL,
            food_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            location TEXT NOT NULL,
            pickup_deadline TEXT NOT NULL,
            notes TEXT,
            status TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS food_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            food_id INTEGER NOT NULL,
            food_name TEXT NOT NULL,
            organization_name TEXT NOT NULL,
            contact TEXT NOT NULL,
            requested_quantity INTEGER NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (food_id) REFERENCES food_items (id)
        )
    """)

    # Insert starter data only if the table is completely empty
    cursor.execute("SELECT COUNT(*) FROM food_items")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            """
            INSERT INTO food_items (donor_name, food_name, quantity, location, pickup_deadline, notes, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                ("Hyderabad Food Kitchen", "Vegetable Rice", 50, "Kukatpally", "2026-12-26 18:00", "Vegetarian food", "Available"),
                ("Fresh Restaurant", "Chapati and Curry", 30, "Miyapur", "2026-12-26 19:00", "Freshly prepared", "Available"),
            ],
        )

    conn.commit()
    conn.close()


init_db()


# GET - Root endpoint
@app.get("/")
def root():
    return {"message": "Welcome to FoodBridge API"}


# GET - View all food donations
@app.get("/food")
def get_food():
    conn = get_db()
    rows = conn.execute("SELECT * FROM food_items").fetchall()
    conn.close()

    # Format as {id: {...}} to match frontend expectations
    result = {}
    for row in rows:
        result[row["id"]] = {
            "donor_name": row["donor_name"],
            "food_name": row["food_name"],
            "quantity": row["quantity"],
            "location": row["location"],
            "pickup_deadline": row["pickup_deadline"],
            "notes": row["notes"],
            "status": row["status"],
        }
    return result


# GET - View one food donation
@app.get("/food/{food_id}")
def get_one_food(food_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM food_items WHERE id = ?", (food_id,)).fetchone()
    conn.close()

    if row:
        return dict(row)

    return {"status": "error", "message": "Food donation not found"}


# POST - Add food donation
@app.post("/food")
def add_food(
    donor_name: str,
    food_name: str,
    quantity: int,
    location: str,
    pickup_deadline: str,
    notes: str = ""
):
    if quantity <= 0:
        return {"status": "error", "message": "Quantity must be greater than zero"}

    try:
        deadline = datetime.fromisoformat(pickup_deadline)
        if deadline <= datetime.now():
            return {"status": "error", "message": "Pickup deadline must be in the future"}
    except ValueError:
        return {"status": "error", "message": "Invalid pickup deadline"}

    conn = get_db()
    conn.execute(
        """
        INSERT INTO food_items (donor_name, food_name, quantity, location, pickup_deadline, notes, status)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (donor_name, food_name, quantity, location, pickup_deadline, notes, "Available"),
    )
    conn.commit()
    conn.close()

    return {"status": "success", "message": "Food donation added successfully"}


# POST - Request food
@app.post("/food/{food_id}/request")
def request_food(
    food_id: int,
    organization_name: str,
    contact: str,
    requested_quantity: int
):
    conn = get_db()
    food = conn.execute("SELECT * FROM food_items WHERE id = ?", (food_id,)).fetchone()

    if not food:
        conn.close()
        return {"status": "error", "message": "Food donation not found"}

    if food["status"] != "Available":
        conn.close()
        return {"status": "error", "message": "Food is not available"}

    if requested_quantity <= 0:
        conn.close()
        return {"status": "error", "message": "Invalid requested quantity"}

    if requested_quantity > food["quantity"]:
        conn.close()
        return {"status": "error", "message": "Requested quantity exceeds available food"}

    conn.execute(
        """
        INSERT INTO food_requests (food_id, food_name, organization_name, contact, requested_quantity, status)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (food_id, food["food_name"], organization_name, contact, requested_quantity, "Pending"),
    )
    conn.commit()
    conn.close()

    return {"status": "success", "message": "Food request submitted successfully"}


# GET - View all requests
@app.get("/requests")
def get_requests():
    conn = get_db()
    rows = conn.execute("SELECT * FROM food_requests").fetchall()
    conn.close()

    result = {}
    for row in rows:
        result[row["id"]] = {
            "food_id": row["food_id"],
            "food_name": row["food_name"],
            "organization_name": row["organization_name"],
            "contact": row["contact"],
            "requested_quantity": row["requested_quantity"],
            "status": row["status"],
        }
    return result


# PUT - Approve or reject food request
@app.put("/requests/{request_id}")
def update_request(request_id: int, status: str):
    conn = get_db()
    req = conn.execute("SELECT * FROM food_requests WHERE id = ?", (request_id,)).fetchone()

    if not req:
        conn.close()
        return {"status": "error", "message": "Request not found"}

    if req["status"] != "Pending":
        conn.close()
        return {"status": "error", "message": "Request already processed"}

    if status not in ["Approved", "Rejected"]:
        conn.close()
        return {"status": "error", "message": "Invalid request status"}

    if status == "Approved":
        food = conn.execute("SELECT * FROM food_items WHERE id = ?", (req["food_id"],)).fetchone()

        if not food or food["status"] != "Available":
            conn.close()
            return {"status": "error", "message": "Food is no longer available"}

        if req["requested_quantity"] > food["quantity"]:
            conn.close()
            return {"status": "error", "message": "Not enough food available"}

        new_quantity = food["quantity"] - req["requested_quantity"]
        new_food_status = "Reserved" if new_quantity == 0 else "Available"

        conn.execute(
            "UPDATE food_items SET quantity = ?, status = ? WHERE id = ?",
            (new_quantity, new_food_status, req["food_id"]),
        )

    conn.execute(
        "UPDATE food_requests SET status = ? WHERE id = ?",
        (status, request_id),
    )
    conn.commit()
    conn.close()

    return {"status": "success", "message": f"Request {status.lower()} successfully"}


# PUT - Mark food as collected
@app.put("/requests/{request_id}/collect")
def collect_food(request_id: int):
    conn = get_db()
    req = conn.execute("SELECT * FROM food_requests WHERE id = ?", (request_id,)).fetchone()

    if not req:
        conn.close()
        return {"status": "error", "message": "Request not found"}

    if req["status"] != "Approved":
        conn.close()
        return {"status": "error", "message": "Only approved requests can be collected"}

    conn.execute(
        "UPDATE food_requests SET status = ? WHERE id = ?",
        ("Collected", request_id),
    )
    conn.commit()
    conn.close()

    return {"status": "success", "message": "Food marked as collected successfully"}


# GET - Dashboard statistics
@app.get("/dashboard")
def dashboard():
    conn = get_db()

    total_donations = conn.execute("SELECT COUNT(*) FROM food_items").fetchone()[0]
    available_donations = conn.execute(
        "SELECT COUNT(*) FROM food_items WHERE status = 'Available'"
    ).fetchone()[0]
    total_requests = conn.execute("SELECT COUNT(*) FROM food_requests").fetchone()[0]
    approved_requests = conn.execute(
        "SELECT COUNT(*) FROM food_requests WHERE status IN ('Approved', 'Collected')"
    ).fetchone()[0]

    conn.close()

    return {
        "total_donations": total_donations,
        "available_donations": available_donations,
        "total_requests": total_requests,
        "approved_requests": approved_requests,
    }
