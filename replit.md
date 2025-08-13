# Overview

This is an IoT Environmental Dashboard built with Flask that provides real-time monitoring and visualization of environmental sensor data. The system displays sensor readings like temperature, humidity, air quality, and CO2 levels through an interactive web interface with live charts and status indicators. It supports both real sensor data and simulation mode for testing and development purposes.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Architecture
- **Framework**: Flask web application with SQLAlchemy ORM for database operations
- **Database**: SQLite for development with configurable DATABASE_URL for production deployments
- **Models**: Three main entities - Sensor (device metadata), SensorReading (time-series data), and SensorThreshold (alert boundaries)
- **API Design**: RESTful endpoints for sensor data retrieval, historical queries, and settings management
- **Data Generation**: Built-in simulation mode that generates realistic sensor readings for testing without physical hardware

## Frontend Architecture
- **Template Engine**: Jinja2 templates with Bootstrap 5 for responsive UI components
- **Styling**: Dark theme implementation using Bootstrap with custom CSS for sensor cards and animations
- **JavaScript Architecture**: Object-oriented dashboard class handling real-time updates, chart management, and user interactions
- **Charts**: Chart.js integration for time-series visualization with multiple time period views (1 hour, 24 hours, 7 days)
- **Real-time Updates**: Auto-refresh mechanism with configurable intervals for live sensor monitoring

## Data Management
- **Time-series Storage**: Sensor readings stored with timestamps for historical analysis and trending
- **Status Monitoring**: Automatic threshold checking with normal/warning/critical status classification
- **Data Retention**: Historical data persistence for trend analysis and reporting capabilities

## User Interface Components
- **Sensor Cards**: Live status display with color-coded indicators and last update timestamps
- **Interactive Charts**: Multiple chart types showing historical trends with period selection
- **Settings Panel**: Threshold configuration and system mode management
- **Responsive Design**: Mobile-friendly layout that adapts to different screen sizes

# External Dependencies

## Core Framework Dependencies
- **Flask**: Web application framework with CORS support for API access
- **SQLAlchemy**: Database ORM with declarative base for model definitions
- **Werkzeug**: WSGI utilities including ProxyFix for deployment behind reverse proxies

## Frontend Libraries
- **Bootstrap 5**: CSS framework with dark theme support for consistent UI styling
- **Chart.js**: JavaScript charting library for real-time data visualization
- **Font Awesome**: Icon library for dashboard interface elements

## Development Tools
- **Flask-CORS**: Cross-origin resource sharing support for API endpoints
- **SQLite**: Default database for development with easy migration to PostgreSQL for production

## Browser APIs
- **JavaScript Fetch API**: For AJAX communication with backend REST endpoints
- **Local Storage**: For persisting user preferences like theme settings and refresh intervals