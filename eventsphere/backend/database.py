from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid, bcrypt

db = SQLAlchemy()

# ─── MODELS ──────────────────────────────────────────────────

class User(db.Model):
    __tablename__ = 'users'
    id         = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name       = db.Column(db.String(100), nullable=False)
    email      = db.Column(db.String(120), unique=True, nullable=False)
    password   = db.Column(db.String(200), nullable=False)
    role       = db.Column(db.String(20), default='user')   # user | organizer | admin
    phone      = db.Column(db.String(20))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bookings   = db.relationship('Booking', backref='user', lazy=True)

    def to_dict(self):
        return {
            'id': self.id, 'name': self.name, 'email': self.email,
            'role': self.role, 'phone': self.phone,
            'created_at': self.created_at.isoformat()
        }


class Event(db.Model):
    __tablename__ = 'events'
    id           = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title        = db.Column(db.String(200), nullable=False)
    description  = db.Column(db.Text)
    category     = db.Column(db.String(50))
    date         = db.Column(db.String(50), nullable=False)
    time         = db.Column(db.String(20))
    venue        = db.Column(db.String(200))
    seats        = db.Column(db.Integer, default=100)
    booked       = db.Column(db.Integer, default=0)
    price        = db.Column(db.Float, default=0.0)
    badge        = db.Column(db.String(20), default='new')  # trending|live|new|sold-out
    image_url    = db.Column(db.String(500))
    status       = db.Column(db.String(20), default='pending')  # pending|active|cancelled
    organizer_id = db.Column(db.String(36), db.ForeignKey('users.id'))
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    bookings     = db.relationship('Booking', backref='event', lazy=True)

    def to_dict(self):
        seats_left = self.seats - self.booked
        return {
            'id': self.id, 'title': self.title, 'description': self.description,
            'category': self.category, 'date': self.date, 'time': self.time,
            'venue': self.venue, 'seats': self.seats, 'booked': self.booked,
            'seats_left': seats_left, 'price': self.price,
            'price_display': 'Free' if self.price == 0 else f'₹{int(self.price):,}',
            'badge': self.badge, 'image_url': self.image_url, 'status': self.status,
            'organizer_id': self.organizer_id,
            'created_at': self.created_at.isoformat(),
            'percent_full': round((self.booked / self.seats) * 100) if self.seats > 0 else 0
        }


class Booking(db.Model):
    __tablename__ = 'bookings'
    id         = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    ticket_id  = db.Column(db.String(20), unique=True, nullable=False)
    user_id    = db.Column(db.String(36), db.ForeignKey('users.id'), nullable=False)
    event_id   = db.Column(db.String(36), db.ForeignKey('events.id'), nullable=False)
    seats      = db.Column(db.Integer, default=1)
    seat_type  = db.Column(db.String(20), default='general')  # general | vip
    amount     = db.Column(db.Float, default=0.0)
    status     = db.Column(db.String(20), default='active')   # active|cancelled|pending
    booked_at  = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id, 'ticket_id': self.ticket_id,
            'user_id': self.user_id, 'event_id': self.event_id,
            'seats': self.seats, 'seat_type': self.seat_type,
            'amount': self.amount,
            'amount_display': f'₹{int(self.amount):,}',
            'status': self.status,
            'booked_at': self.booked_at.isoformat(),
            'user_name':  self.user.name  if self.user  else '',
            'event_title': self.event.title if self.event else '',
        }


# ─── SEED ────────────────────────────────────────────────────

def init_db():
    db.create_all()

    # Only seed if empty
    if User.query.first():
        return

    # Seed users
    hashed_user  = bcrypt.hashpw(b'password123', bcrypt.gensalt()).decode()
    hashed_admin = bcrypt.hashpw(b'admin123',    bcrypt.gensalt()).decode()

    admin = User(id='u-admin', name='Admin User',       email='admin@eventsphere.com',
                 password=hashed_admin, role='admin',   phone='+91 99999 00000')
    user1 = User(id='u-001',   name='Keerthi Sharma',  email='keerthi@example.com',
                 password=hashed_user, role='user',     phone='+91 98765 43210')
    user2 = User(id='u-002',   name='Rahul Mehta',     email='rahul@example.com',
                 password=hashed_user, role='user',     phone='+91 91234 56789')
    organizer = User(id='u-org', name='Priya Organizer', email='organizer@example.com',
                     password=hashed_user, role='organizer', phone='+91 80000 11111')
    db.session.add_all([admin, user1, user2, organizer])

    # Seed events
    events_data = [
        Event(id='e-001', title='React & Next.js Masterclass', category='Technology',
              date='Nov 22, 2025', time='10:00 AM', venue='Online / Zoom',
              seats=200, booked=187, price=1299, badge='trending', status='active',
              organizer_id='u-org',
              description='A deep-dive into React and Next.js for modern web development.',
              image_url='https://images.unsplash.com/photo-1633356122544-f134324a6cee?w=600&q=80'),
        Event(id='e-002', title='Bangalore Jazz Festival', category='Music',
              date='Dec 5, 2025', time='06:00 PM', venue='Palace Grounds, Bengaluru',
              seats=3000, booked=1200, price=799, badge='live', status='active',
              organizer_id='u-org',
              description='An evening of soulful jazz performances by top artists.',
              image_url='https://images.unsplash.com/photo-1514320291840-2e0a9bf2a9ae?w=600&q=80'),
        Event(id='e-003', title='Startup India Summit', category='Business',
              date='Dec 12, 2025', time='09:00 AM', venue='NIMHANS Convention Centre',
              seats=1000, booked=320, price=2499, badge='new', status='active',
              organizer_id='u-org',
              description='Connect with top founders, investors, and startup ecosystems.',
              image_url='https://images.unsplash.com/photo-1475721027785-f74eccf877e2?w=600&q=80'),
        Event(id='e-004', title='Yoga & Mindfulness Retreat', category='Wellness',
              date='Nov 28, 2025', time='07:00 AM', venue='Isha Yoga Centre, Coimbatore',
              seats=80, booked=80, price=0, badge='sold-out', status='active',
              organizer_id='u-org',
              description='A rejuvenating retreat for body, mind, and soul.',
              image_url='https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=600&q=80'),
        Event(id='e-005', title='Data Science Bootcamp', category='Technology',
              date='Jan 10, 2026', time='10:00 AM', venue='IIM Bangalore',
              seats=150, booked=42, price=3999, badge='new', status='active',
              organizer_id='u-org',
              description='Intensive bootcamp covering ML, AI, and data analytics.',
              image_url='https://images.unsplash.com/photo-1551288049-bebda4e38f71?w=600&q=80'),
        Event(id='e-006', title='Stand-Up Comedy Night', category='Entertainment',
              date='Nov 30, 2025', time='07:30 PM', venue='The Comedy Factory, Mumbai',
              seats=300, booked=271, price=599, badge='trending', status='active',
              organizer_id='u-org',
              description='A night of laughs with India\'s top stand-up comedians.',
              image_url='https://images.unsplash.com/photo-1585699324551-f6c309eedeca?w=600&q=80'),
        Event(id='e-007', title='Global AI Summit 2025', category='Technology',
              date='Dec 15, 2025', time='09:00 AM', venue='Bharat Mandapam, Delhi',
              seats=5000, booked=3421, price=4999, badge='trending', status='pending',
              organizer_id='u-org',
              description='The biggest AI conference bringing global leaders together.',
              image_url='https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=600&q=80'),
        Event(id='e-008', title='Traditional Dance Festival', category='Arts',
              date='Jan 5, 2026', time='05:00 PM', venue='Chowdiah Memorial Hall, Bangalore',
              seats=500, booked=0, price=299, badge='new', status='pending',
              organizer_id='u-org',
              description='Celebrating India\'s rich classical dance heritage.',
              image_url='https://images.unsplash.com/photo-1504609773096-104ff2c73ba4?w=600&q=80'),
    ]
    db.session.add_all(events_data)

    # Seed bookings
    bookings_data = [
        Booking(id='b-001', ticket_id='EVT-7821', user_id='u-001', event_id='e-001',
                seats=1, seat_type='general', amount=1299, status='active'),
        Booking(id='b-002', ticket_id='EVT-7820', user_id='u-002', event_id='e-002',
                seats=2, seat_type='general', amount=1598, status='active'),
        Booking(id='b-003', ticket_id='EVT-7819', user_id='u-001', event_id='e-003',
                seats=1, seat_type='vip',     amount=4998, status='active'),
        Booking(id='b-004', ticket_id='EVT-7818', user_id='u-002', event_id='e-003',
                seats=1, seat_type='general', amount=2499, status='pending'),
        Booking(id='b-005', ticket_id='EVT-7817', user_id='u-001', event_id='e-006',
                seats=4, seat_type='general', amount=2396, status='cancelled'),
    ]
    db.session.add_all(bookings_data)
    db.session.commit()
    print("✅ Database seeded successfully!")
