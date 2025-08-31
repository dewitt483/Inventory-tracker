# models.py
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import UniqueConstraint

db = SQLAlchemy()

class Device(db.Model):
    __tablename__ = "devices"
    id = db.Column(db.Integer, primary_key=True)               # DB id
    type = db.Column(db.String(50), nullable=False)            # "MacBook"
    location = db.Column(db.String(120), nullable=False)       # "Nashville Office"
    serial_number = db.Column(db.String(60), nullable=False)   # "GRP4RNXHXG"
    description = db.Column(db.Text, nullable=True)            # "16 in Pro w/ M2 Pro chip"
    redistributable = db.Column(db.Boolean, default=False)     # Yes/No -> True/False

    __table_args__ = (
        UniqueConstraint('serial_number', name='uq_devices_serial_number'),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "type": self.type,
            "location": self.location,
            "serial_number": self.serial_number,
            "description": self.description,
            "redistributable": "Yes" if self.redistributable else "No",
        }
