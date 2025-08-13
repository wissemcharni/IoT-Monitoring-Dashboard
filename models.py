from app import db
from datetime import datetime
from sqlalchemy import func

class Sensor(db.Model):
    id = db.Column(db.String(50), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # temperature, humidity, air_quality, etc.
    unit = db.Column(db.String(20), nullable=False)  # °C, %, ppm, etc.
    location = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to readings
    readings = db.relationship('SensorReading', backref='sensor', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        latest_reading = SensorReading.query.filter_by(sensor_id=self.id).order_by(SensorReading.timestamp.desc()).first()
        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'unit': self.unit,
            'location': self.location,
            'is_active': self.is_active,
            'latest_reading': latest_reading.to_dict() if latest_reading else None
        }

class SensorReading(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sensor_id = db.Column(db.String(50), db.ForeignKey('sensor.id'), nullable=False)
    value = db.Column(db.Float, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='normal')  # normal, warning, critical
    
    def to_dict(self):
        return {
            'id': self.id,
            'sensor_id': self.sensor_id,
            'value': self.value,
            'timestamp': self.timestamp.isoformat() + 'Z',
            'status': self.status
        }

class SensorThreshold(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sensor_type = db.Column(db.String(50), nullable=False, unique=True)
    min_value = db.Column(db.Float)
    max_value = db.Column(db.Float)
    warning_min = db.Column(db.Float)
    warning_max = db.Column(db.Float)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'sensor_type': self.sensor_type,
            'min_value': self.min_value,
            'max_value': self.max_value,
            'warning_min': self.warning_min,
            'warning_max': self.warning_max,
            'updated_at': self.updated_at.isoformat() + 'Z'
        }

class AppSettings(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(50), nullable=False, unique=True)
    value = db.Column(db.String(200))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'key': self.key,
            'value': self.value,
            'updated_at': self.updated_at.isoformat() + 'Z'
        }
