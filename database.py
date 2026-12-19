
import os
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default="Active")

    stages = db.relationship(
        "VisitStage",
        backref="patient",
        cascade="all, delete-orphan",
        order_by="VisitStage.sequence"
    )


class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(250))
    average_duration = db.Column(db.Integer, default=10)
    capacity = db.Column(db.Integer, default=1)
    active = db.Column(db.Boolean, default=True)


class VisitStage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(
        db.Integer, db.ForeignKey("patient.id"), nullable=False
    )
    service_id = db.Column(
        db.Integer, db.ForeignKey("service.id"), nullable=False
    )
    sequence = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default="Waiting")
    assigned_counter = db.Column(db.String(50))
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    estimated_wait = db.Column(db.Integer, default=0)

    service = db.relationship("Service")


def initialize_database(app):
    os.makedirs(os.path.join(BASE_DIR, "database"), exist_ok=True)

    app.config["SQLALCHEMY_DATABASE_URI"] = (
        "sqlite:///" + os.path.join(BASE_DIR, "database", "queueease.db")
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()
