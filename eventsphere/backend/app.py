from flask import Flask, send_from_directory
from flask_cors import CORS
from database import db, init_db
from routes.auth import auth_bp
from routes.events import events_bp
from routes.bookings import bookings_bp
from routes.admin import admin_bp

app = Flask(
    __name__,
    static_folder="../frontend",
    static_url_path=""
)
app.config['SECRET_KEY'] = 'eventsphere-secret-key-2025'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///eventsphere.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app, supports_credentials=True)
db.init_app(app)

# Register blueprints
app.register_blueprint(auth_bp,     url_prefix='/api/auth')
app.register_blueprint(events_bp,   url_prefix='/api/events')
app.register_blueprint(bookings_bp, url_prefix='/api/bookings')
app.register_blueprint(admin_bp,    url_prefix='/api/admin')

@app.route('/')
def home():
    return send_from_directory(app.static_folder, "index.html")
if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
