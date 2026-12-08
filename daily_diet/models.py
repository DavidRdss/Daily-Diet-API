from datetime import datetime, timezone

from .extensions import db


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Meal(db.Model):
    __tablename__ = "meals"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False, default="")
    date_time = db.Column(db.DateTime, nullable=False, index=True)
    in_diet = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    def to_dict(self):
        def iso(value):
            return value.replace(tzinfo=timezone.utc).isoformat().replace("+00:00", "Z")

        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "date_time": iso(self.date_time),
            "in_diet": self.in_diet,
            "created_at": iso(self.created_at),
            "updated_at": iso(self.updated_at),
        }
