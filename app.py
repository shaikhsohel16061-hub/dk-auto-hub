from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)

app.secret_key = "DK_AUTO_HUB_SECRET"

DB_NAME = "dk_auto_hub.db"

UPLOAD_FOLDER = "static/uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==================================
# CREATE TABLES
# ==================================

def create_tables():

    conn = sqlite3.connect(DB_NAME)

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        mobile TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS sell_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        seller_name TEXT,
        seller_mobile TEXT,

        car_model TEXT,
        reg_year TEXT,
        location TEXT,

        description TEXT,

        asking_price TEXT,
        final_price TEXT,

        photo_name TEXT,

        status TEXT DEFAULT 'Pending'
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        source TEXT,

        seller_name TEXT,
        seller_mobile TEXT,

        car_model TEXT,
        reg_year TEXT,
        location TEXT,

        description TEXT,

        selling_price TEXT,

        photo_name TEXT,

        status TEXT DEFAULT 'Published'
    )
    """)
    cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicle_photos (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    request_id INTEGER,

    file_name TEXT

)
""")

    conn.commit()
    conn.close()


create_tables()


# ==================================
# LOGIN
# ==================================

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        name = request.form["name"]
        mobile = request.form["mobile"]

        conn = sqlite3.connect(DB_NAME)

        conn.execute(
            """
            INSERT INTO users
            (name, mobile)
            VALUES (?, ?)
            """,
            (name, mobile)
        )

        conn.commit()
        conn.close()

        session["name"] = name
        session["mobile"] = mobile

        return redirect("/home")

    return render_template("login.html")


# ==================================
# HOME
# ==================================

@app.route("/home")
def home():
    return render_template("home.html")


# ==================================
# BUY
# ==================================

@app.route("/buy")
def buy():
    return render_template("buy.html")


@app.route("/cars")
def cars():

    conn = sqlite3.connect(DB_NAME)

    vehicles = conn.execute(
        """
        SELECT *
        FROM inventory
        WHERE status='Published'
        """
    ).fetchall()

    conn.close()

    return render_template(
        "cars.html",
        vehicles=vehicles
    )


# ==================================
# SELL
# ==================================

@app.route("/sell", methods=["GET", "POST"])
def sell():

    if request.method == "POST":

        photo = request.files["photo"]

        photo_name = ""

        if photo and photo.filename:

            photo_name = photo.filename

            photo.save(
                os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    photo_name
                )
            )

        conn = sqlite3.connect(DB_NAME)

        conn.execute(
            """
            INSERT INTO sell_requests
            (
                seller_name,
                seller_mobile,
                car_model,
                reg_year,
                location,
                description,
                asking_price,
                final_price,
                photo_name
            )
            VALUES
            (
                ?,?,?,?,?,?,?,?,?
            )
            """,
            (
                session.get("name"),
                session.get("mobile"),
                request.form["car_model"],
                request.form["reg_year"],
                request.form["location"],
                request.form["description"],
                request.form["asking_price"],
                request.form["final_price"],
                photo_name
            )
        )

        conn.commit()
        conn.close()

        return redirect("/home")

    return render_template("sell.html")


# ==================================
# ADMIN LOGIN
# ==================================

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        if (
            email.strip().lower() == "shaikhsohel16061@gmail.com"
            and
            password.strip() == "Tech@46615"
        ):

            session["admin"] = True

            return redirect("/admin")

    return render_template("admin_login.html")


# ==================================
# # ==================================
# REVIEW VEHICLE
# ==================================

@app.route("/review/<int:req_id>", methods=["GET", "POST"])
def review(req_id):

    if not session.get("admin"):
        return redirect("/admin-login")

    conn = sqlite3.connect(DB_NAME)

    if request.method == "POST":

        action = request.form.get("action")

        # Upload Additional Photo
        if action == "upload":

            photo = request.files.get("extra_photo")

            if photo and photo.filename:

                photo.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        photo.filename
                    )
                )

                conn.execute(
                    """
                    INSERT INTO vehicle_photos
                    (
                        request_id,
                        file_name
                    )
                    VALUES (?,?)
                    """,
                    (
                        req_id,
                        photo.filename
                    )
                )

                conn.commit()

        # Save Vehicle Changes
        else:

            conn.execute(
                """
                UPDATE sell_requests
                SET
                    car_model=?,
                    reg_year=?,
                    location=?,
                    description=?,
                    final_price=?
                WHERE id=?
                """,
                (
                    request.form["car_model"],
                    request.form["reg_year"],
                    request.form["location"],
                    request.form["description"],
                    request.form["selling_price"],
                    req_id
                )
            )

            conn.commit()

    vehicle = conn.execute(
        """
        SELECT *
        FROM sell_requests
        WHERE id=?
        """,
        (req_id,)
    ).fetchone()

    extra_photos = conn.execute(
        """
        SELECT *
        FROM vehicle_photos
        WHERE request_id=?
        """,
        (req_id,)
    ).fetchall()

    conn.close()

    return render_template(
        "review.html",
        vehicle=vehicle,
        extra_photos=extra_photos
    )
# ==================================
# APPROVE REQUEST
# ==================================

@app.route("/approve/<int:req_id>")
def approve(req_id):

    if not session.get("admin"):
        return redirect("/admin-login")

    conn = sqlite3.connect(DB_NAME)

    vehicle = conn.execute(
        """
        SELECT *
        FROM sell_requests
        WHERE id=?
        """,
        (req_id,)
    ).fetchone()

    if vehicle:

        conn.execute(
            """
            INSERT INTO inventory
            (
                source,
                seller_name,
                seller_mobile,
                car_model,
                reg_year,
                location,
                description,
                selling_price,
                photo_name,
                status
            )
            VALUES
            (
                ?,?,?,?,?,?,?,?,?,?
            )
            """,
            (
                "Seller",
                vehicle[1],
                vehicle[2],
                vehicle[3],
                vehicle[4],
                vehicle[5],
                vehicle[6],
                vehicle[8],
                vehicle[9],
                "Published"
            )
        )

        conn.execute(
            """
            UPDATE sell_requests
            SET status='Approved'
            WHERE id=?
            """,
            (req_id,)
        )

        conn.commit()

    conn.close()

    return redirect("/inventory")
# ==================================
# DELETE SELL REQUEST
# ==================================

@app.route("/delete/<int:req_id>")
def delete_listing(req_id):

    if not session.get("admin"):
        return redirect("/admin-login")

    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """
        DELETE FROM sell_requests
        WHERE id=?
        """,
        (req_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/admin")


# ==================================
# ADMIN DASHBOARD
# ==================================

@app.route("/admin")
def admin():

    if not session.get("admin"):
        return redirect("/admin-login")

    conn = sqlite3.connect(DB_NAME)

    users = conn.execute(
        "SELECT * FROM users"
    ).fetchall()

    sell_requests = conn.execute(
        "SELECT * FROM sell_requests"
    ).fetchall()

    conn.close()

    html = f"""
    <html>
    <body style="font-family:Arial;padding:20px;">

    <h1>DK AUTO HUB ADMIN PANEL</h1>

    <h2>Total Users: {len(users)}</h2>

    <h2>Total Sell Requests: {len(sell_requests)}</h2>

    <a href="/inventory">View Inventory</a>

    <hr>
    """

    for row in sell_requests:

        photo_html = ""

        if row[9]:

            photo_html = f"""
            <img
            src="/static/uploads/{row[9]}"
            width="300">
            """

        html += f"""
        <div style="
            border:1px solid #ccc;
            padding:20px;
            margin-bottom:20px;
        ">

        <h3>Seller Details</h3>

        <b>Seller Name:</b> {row[1]}<br><br>

        <b>Mobile Number:</b> {row[2]}<br><br>

        <h3>Vehicle Details</h3>

        <b>Car Model:</b> {row[3]}<br><br>

        <b>Year:</b> {row[4]}<br><br>

        <b>Location:</b> {row[5]}<br><br>

        <b>Description:</b> {row[6]}<br><br>

        <b>Asking Price:</b> ₹{row[7]}<br><br>

        <b>Final Price:</b> ₹{row[8]}<br><br>

        <b>Status:</b> {row[10]}<br><br>

        <a href="/review/{row[0]}">
        <button style="
            background:orange;
            color:white;
            padding:10px;
            border:none;
            margin-right:10px;">
            REVIEW
        </button>
        </a>

        <a href="/approve/{row[0]}">
        <button style="
            background:green;
            color:white;
            padding:10px;
            border:none;">
            RELEASE FOR SALE
        </button>
        </a>
        <a href="/delete/{row[0]}">

<button style="
background:red;
color:white;
padding:10px;
border:none;
margin-left:10px;">

DELETE LISTING

</button>

</a>

        <br><br>

        {photo_html}

        </div>
        """

    html += """
    </body>
    </html>
    """

    return html

# ==================================
# DELETE INVENTORY VEHICLE
# ==================================

@app.route("/delete-inventory/<int:vehicle_id>")
def delete_inventory(vehicle_id):

    if not session.get("admin"):
        return redirect("/admin-login")

    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        """
        DELETE FROM inventory
        WHERE id=?
        """,
        (vehicle_id,)
    )

    conn.commit()
    conn.close()

    return redirect("/inventory")
# ==================================
# INVENTORY
# ==================================

@app.route("/inventory")
def inventory():

    if not session.get("admin"):
        return redirect("/admin-login")

    conn = sqlite3.connect(DB_NAME)

    vehicles = conn.execute(
        "SELECT * FROM inventory"
    ).fetchall()

    conn.close()

    html = """
    <h1>LIVE INVENTORY</h1>
    <hr>
    """

    for row in vehicles:

        html += f"""
<h3>{row[4]}</h3>

<img
src="/static/uploads/{row[9]}"
width="300">

<br><br>

<b>Seller:</b> {row[2]}<br>

<b>Price:</b> ₹{row[8]}<br>

<b>Year:</b> {row[5]}<br>

<b>Location:</b> {row[6]}<br>

<b>Status:</b> {row[10]}<br>
<a href="/delete-inventory/{row[0]}">

<button style="
background:red;
color:white;
padding:8px;
border:none;
margin-top:10px;">

DELETE VEHICLE

</button>

</a>

<br><br>


<hr>
"""

    return html


# ==================================
# LOGOUT
# ==================================

@app.route("/logout")
def logout():

    session.clear()

    return redirect("/")


# ==================================
# RUN APP
# ==================================

if __name__ == "__main__":
    app.run(debug=True)
