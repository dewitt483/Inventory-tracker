# load_seed.py
import json, os
from flask import Flask
from db_setup import db, Device

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://inventory:inventory@localhost:5432/inventory"
)
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)

def norm_yes_no(v):
    return str(v).strip().lower() == "yes"

with app.app_context():
    db.create_all()
    with open("inventory.json") as f:
        rows = json.load(f)
    for r in rows:
        dev = Device(
            type=r["type"],
            location=r["location"],
            serial_number=r["serial_number"],
            description=r.get("description"),
            redistributable=norm_yes_no(r.get("redistributable", "No"))
        )
        db.session.add(dev)
    db.session.commit()
    print(f"Inserted {len(rows)} devices.")
