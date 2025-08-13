import random
import json
from datetime import datetime, timedelta
from flask import render_template, jsonify, request, redirect, url_for, flash
from app import app, db
from models import Sensor, SensorReading, SensorThreshold, AppSettings
from sqlalchemy import and_, desc

# Initialize default sensors and settings
def initialize_data():
    # Check if sensors already exist
    if Sensor.query.count() == 0:
        # Create default sensors
        default_sensors = [
            {'id': 'temp-01', 'name': 'Living Room Temperature', 'type': 'temperature', 'unit': '°C', 'location': 'Living Room'},
            {'id': 'temp-02', 'name': 'Bedroom Temperature', 'type': 'temperature', 'unit': '°C', 'location': 'Bedroom'},
            {'id': 'humid-01', 'name': 'Living Room Humidity', 'type': 'humidity', 'unit': '%', 'location': 'Living Room'},
            {'id': 'humid-02', 'name': 'Bedroom Humidity', 'type': 'humidity', 'unit': '%', 'location': 'Bedroom'},
            {'id': 'air-01', 'name': 'Indoor Air Quality', 'type': 'air_quality', 'unit': 'AQI', 'location': 'Living Room'},
            {'id': 'co2-01', 'name': 'CO2 Level', 'type': 'co2', 'unit': 'ppm', 'location': 'Living Room'}
        ]
        
        for sensor_data in default_sensors:
            sensor = Sensor(**sensor_data)
            db.session.add(sensor)
        
        # Create default thresholds
        default_thresholds = [
            {'sensor_type': 'temperature', 'min_value': 16.0, 'max_value': 30.0, 'warning_min': 18.0, 'warning_max': 28.0},
            {'sensor_type': 'humidity', 'min_value': 30.0, 'max_value': 80.0, 'warning_min': 40.0, 'warning_max': 70.0},
            {'sensor_type': 'air_quality', 'min_value': 0.0, 'max_value': 150.0, 'warning_min': 0.0, 'warning_max': 100.0},
            {'sensor_type': 'co2', 'min_value': 0.0, 'max_value': 1500.0, 'warning_min': 0.0, 'warning_max': 1000.0}
        ]
        
        for threshold_data in default_thresholds:
            threshold = SensorThreshold(**threshold_data)
            db.session.add(threshold)
        
        # Set simulation mode to True by default
        simulation_setting = AppSettings()
        simulation_setting.key = 'simulation_mode'
        simulation_setting.value = 'true'
        db.session.add(simulation_setting)
        
        db.session.commit()

def generate_sensor_reading(sensor, simulation_mode=True):
    """Generate a sensor reading based on sensor type"""
    if simulation_mode:
        if sensor.type == 'temperature':
            value = round(random.uniform(18.0, 28.0), 1)
        elif sensor.type == 'humidity':
            value = round(random.uniform(35.0, 75.0), 1)
        elif sensor.type == 'air_quality':
            value = round(random.uniform(20.0, 120.0), 1)
        elif sensor.type == 'co2':
            value = round(random.uniform(400.0, 1200.0), 1)
        else:
            value = round(random.uniform(0.0, 100.0), 1)
    else:
        # In real mode, we would get actual sensor data
        # For now, return None to indicate no data available
        return None
    
    # Determine status based on thresholds
    threshold = SensorThreshold.query.filter_by(sensor_type=sensor.type).first()
    status = 'normal'
    
    if threshold:
        if value < threshold.min_value or value > threshold.max_value:
            status = 'critical'
        elif value < threshold.warning_min or value > threshold.warning_max:
            status = 'warning'
    
    reading = SensorReading()
    reading.sensor_id = sensor.id
    reading.value = value
    reading.status = status
    reading.timestamp = datetime.utcnow()
    return reading

def get_simulation_mode():
    """Get current simulation mode setting"""
    setting = AppSettings.query.filter_by(key='simulation_mode').first()
    return setting.value.lower() == 'true' if setting else True

# Web Routes
@app.route('/')
def dashboard():
    return render_template('dashboard.html')

@app.route('/history')
def history():
    return render_template('history.html')

@app.route('/settings')
def settings():
    return render_template('settings.html')

# API Routes
@app.route('/api/sensors/latest')
def get_latest_sensors():
    """Get latest sensor readings"""
    simulation_mode = get_simulation_mode()
    sensors = Sensor.query.filter_by(is_active=True).all()
    result = []
    
    for sensor in sensors:
        if simulation_mode:
            # Generate new reading for simulation
            reading = generate_sensor_reading(sensor, simulation_mode=True)
            if reading:
                db.session.add(reading)
                
                # Clean up old readings (keep only last 1000 per sensor)
                old_readings = SensorReading.query.filter_by(sensor_id=sensor.id)\
                    .order_by(desc(SensorReading.timestamp))\
                    .offset(1000).all()
                for old_reading in old_readings:
                    db.session.delete(old_reading)
        else:
            # Get latest actual reading
            reading = SensorReading.query.filter_by(sensor_id=sensor.id)\
                .order_by(desc(SensorReading.timestamp)).first()
        
        if reading:
            sensor_data = {
                'id': sensor.id,
                'name': sensor.name,
                'type': sensor.type,
                'value': reading.value,
                'unit': sensor.unit,
                'timestamp': reading.timestamp.isoformat() + 'Z',
                'status': reading.status,
                'location': sensor.location
            }
            result.append(sensor_data)
    
    if simulation_mode:
        db.session.commit()
    
    return jsonify(result)

@app.route('/api/sensors/history/<sensor_id>')
def get_sensor_history(sensor_id):
    """Get historical data for a specific sensor"""
    period = request.args.get('period', '1h')
    
    # Calculate time range
    now = datetime.utcnow()
    if period == '1h':
        start_time = now - timedelta(hours=1)
    elif period == '24h':
        start_time = now - timedelta(days=1)
    elif period == '7d':
        start_time = now - timedelta(days=7)
    else:
        start_time = now - timedelta(hours=1)
    
    readings = SensorReading.query.filter(
        and_(
            SensorReading.sensor_id == sensor_id,
            SensorReading.timestamp >= start_time
        )
    ).order_by(SensorReading.timestamp).all()
    
    result = [{'timestamp': r.timestamp.isoformat() + 'Z', 'value': r.value} for r in readings]
    return jsonify(result)

@app.route('/api/sensors/all')
def get_all_sensors():
    """Get all sensors with their latest readings"""
    sensors = Sensor.query.all()
    result = []
    
    for sensor in sensors:
        latest_reading = SensorReading.query.filter_by(sensor_id=sensor.id)\
            .order_by(desc(SensorReading.timestamp)).first()
        
        sensor_data = {
            'id': sensor.id,
            'name': sensor.name,
            'type': sensor.type,
            'unit': sensor.unit,
            'location': sensor.location,
            'is_active': sensor.is_active,
            'latest_value': latest_reading.value if latest_reading else None,
            'latest_timestamp': latest_reading.timestamp.isoformat() + 'Z' if latest_reading else None,
            'status': latest_reading.status if latest_reading else 'unknown'
        }
        result.append(sensor_data)
    
    return jsonify(result)

@app.route('/api/settings/thresholds', methods=['GET', 'POST'])
def manage_thresholds():
    """Get or update sensor thresholds"""
    if request.method == 'GET':
        thresholds = SensorThreshold.query.all()
        return jsonify([t.to_dict() for t in thresholds])
    
    elif request.method == 'POST':
        data = request.get_json()
        sensor_type = data.get('sensor_type')
        
        threshold = SensorThreshold.query.filter_by(sensor_type=sensor_type).first()
        if not threshold:
            threshold = SensorThreshold()
            threshold.sensor_type = sensor_type
            db.session.add(threshold)
        
        threshold.min_value = data.get('min_value')
        threshold.max_value = data.get('max_value')
        threshold.warning_min = data.get('warning_min')
        threshold.warning_max = data.get('warning_max')
        threshold.updated_at = datetime.utcnow()
        
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Thresholds updated successfully'})

@app.route('/api/simulation/toggle', methods=['POST'])
def toggle_simulation():
    """Toggle simulation mode"""
    setting = AppSettings.query.filter_by(key='simulation_mode').first()
    if not setting:
        setting = AppSettings()
        setting.key = 'simulation_mode'
        setting.value = 'true'
        db.session.add(setting)
    
    # Toggle the value
    current_value = setting.value.lower() == 'true'
    setting.value = 'false' if current_value else 'true'
    setting.updated_at = datetime.utcnow()
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'simulation_mode': setting.value.lower() == 'true',
        'message': f"Simulation mode {'enabled' if setting.value.lower() == 'true' else 'disabled'}"
    })

@app.route('/api/simulation/status')
def get_simulation_status():
    """Get current simulation mode status"""
    simulation_mode = get_simulation_mode()
    return jsonify({
        'simulation_mode': simulation_mode,
        'mode_text': 'Simulated Data' if simulation_mode else 'Real-time Data'
    })

@app.route('/api/status')
def api_status():
    """API health check"""
    return jsonify({
        'status': 'online',
        'timestamp': datetime.utcnow().isoformat() + 'Z',
        'sensors_count': Sensor.query.count(),
        'readings_count': SensorReading.query.count()
    })
