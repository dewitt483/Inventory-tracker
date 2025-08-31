from flask import Flask, render_template, request, redirect, url_for, abort, session
import os, json, uuid
from db_setup import db, Device
import random


app = Flask(__name__,  static_folder="../static", template_folder="../templates")
app.config["UPLOAD_FOLDER"] = "../static/images"
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5MB max size
INVENTORY_JSON_PATH = "inventory.json"
app.secret_key = "supersecretkey"  # 🔐 Use a secure key in production!
# Use your actual DB URL here
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://inventory:inventory@localhost:5432/inventory"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "password123"  # In production, use hashing & env variables

def create_tables():
    db.create_all()

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin"))
        return render_template("login.html", error="Invalid credentials")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("login"))


@app.route("/")
def index():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))
    
    else: 
        return redirect(url_for("admin"))
    


@app.route("/admin", methods=["GET", "POST"])
def admin():
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))

    # Handle search and redistributable filter
    search_query = request.args.get("search", "").strip()
    redistributable_filter = request.args.get("redistributable", "both")

    query = Device.query

    if search_query:
        query = query.filter(Device.serial_number.ilike(f"%{search_query}%"))

    if redistributable_filter == "true":
        query = query.filter(Device.redistributable.is_(True))
    elif redistributable_filter == "false":
        query = query.filter(Device.redistributable.is_(False))
    # If "both", no filter applied

    devices = query.order_by(Device.id.desc()).all()

    if request.method == "POST":
        id_num = random.randint(100000, 999999)
        dev_type = request.form.get("alt")
        location = request.form.get("location")
        serial = request.form.get("serial_number")
        desc = request.form.get("description")
        redist = request.form.get("redistributable")
        is_redistributable = (str(redist).strip().lower() == "yes")

        d = Device(
            id=id_num,
            type=dev_type,
            location=location,
            serial_number=serial,
            description=desc,
            redistributable=is_redistributable
        )
        db.session.add(d)
        db.session.commit()
        return redirect(url_for("admin"))

    return render_template(
        "admin.html",
        devices=devices,
        search_query=search_query,
        redistributable_filter=redistributable_filter
    )


@app.route("/edit/<int:device_id>", methods=["GET", "POST"])
def edit_device(device_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))
    device = Device.query.get_or_404(device_id)
    if request.method == "POST":
        device.type = request.form.get("alt")
        device.location = request.form.get("location")
        device.serial_number = request.form.get("serial_number")
        device.description = request.form.get("description")
        redist = request.form.get("redistributable")
        device.redistributable = (str(redist).strip().lower() == "yes")
        db.session.commit()
        return redirect(url_for("admin"))
    return render_template("edit_device.html", device=device)


@app.route("/delete/<int:device_id>", methods=["POST"], endpoint="delete_device")
def delete_device(device_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("login"))
    device = Device.query.get_or_404(device_id)
    db.session.delete(device)
    db.session.commit()
    return redirect(url_for("admin"))



@app.route("/email-template", methods=["GET", "POST"])
def email_template():
    email_html = ""
    preset_image_url = url_for('static', filename='images/atlas_image.jpg')
    if request.method == "POST":
        name = request.form.get("name")
        username = request.form.get("device")
        password = request.form.get("serial")
        requester = request.form.get("location")

        email_html = f"""
<p>{name} &ndash;</p>
<p>{requester} requested access for you into the CarSaver EECU Upgrade Platform.</p>
<p>I&rsquo;ve provided the link below along with your initial password.<br>
You can change your password from the login page by clicking the <b>Forgot Your Password</b> link.</p>
<p>
    <a href="https://atlas.carsaver.com/login" target="_blank">https://atlas.carsaver.com/login</a><br>
    Username: <b>{username}</b><br>
    Password: <b>{password}</b>
</p>
<img src="{preset_image_url}" alt="Image" style="max-width:300px; margin:16px 0;">
<p>Thank you!</p>
"""
    return render_template("email_template.html", email_html=email_html)


if __name__ == "__main__":
    with app.app_context():
        create_tables()
    app.run(debug=True)