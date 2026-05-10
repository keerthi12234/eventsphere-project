import uuid, random
from flask import Blueprint, request, jsonify
from database import db, Booking, Event
from middleware.auth_middleware import token_required

bookings_bp = Blueprint('bookings', __name__)


def _generate_ticket_id():
    """Generate unique ticket ID like EVT-7821"""
    while True:
        ticket_id = f'EVT-{random.randint(1000, 9999)}'
        if not Booking.query.filter_by(ticket_id=ticket_id).first():
            return ticket_id


@bookings_bp.route('/', methods=['POST'])
@token_required
def create_booking(current_user):
    """POST /api/bookings/  — book tickets for an event"""
    data = request.get_json()
    event_id  = data.get('event_id')
    seats     = int(data.get('seats', 1))
    seat_type = data.get('seat_type', 'general')   # general | vip

    if not event_id:
        return jsonify({'error': 'event_id is required'}), 400
    if seats < 1 or seats > 10:
        return jsonify({'error': 'Seats must be between 1 and 10'}), 400

    event = Event.query.get(event_id)
    if not event:
        return jsonify({'error': 'Event not found'}), 404
    if event.status != 'active':
        return jsonify({'error': 'Event is not available for booking'}), 400

    # ── Validate seat availability ──────────────────────────
    seats_left = event.seats - event.booked
    if seats_left <= 0:
        return jsonify({'error': 'Event is sold out'}), 400
    if seats > seats_left:
        return jsonify({'error': f'Only {seats_left} seat(s) left'}), 400

    # ── Calculate amount ────────────────────────────────────
    base_price = event.price
    if seat_type == 'vip':
        base_price = event.price * 2
    amount = base_price * seats + (25 if base_price > 0 else 0)   # platform fee

    # ── Generate unique ticket ID ────────────────────────────
    ticket_id = _generate_ticket_id()

    # ── Store booking ────────────────────────────────────────
    booking = Booking(
        id        = str(uuid.uuid4()),
        ticket_id = ticket_id,
        user_id   = current_user.id,
        event_id  = event_id,
        seats     = seats,
        seat_type = seat_type,
        amount    = amount,
        status    = 'active'
    )
    event.booked += seats  # update seat count

    # Update badge if sold out
    if event.booked >= event.seats:
        event.badge = 'sold-out'

    db.session.add(booking)
    db.session.commit()

    return jsonify({
        'message': 'Booking confirmed! Ticket sent to your email.',
        'booking': booking.to_dict()
    }), 201


@bookings_bp.route('/my', methods=['GET'])
@token_required
def my_bookings(current_user):
    """GET /api/bookings/my  — logged-in user's bookings"""
    bookings = Booking.query.filter_by(user_id=current_user.id)\
                            .order_by(Booking.booked_at.desc()).all()
    return jsonify({'bookings': [b.to_dict() for b in bookings], 'count': len(bookings)})


@bookings_bp.route('/<booking_id>', methods=['GET'])
@token_required
def get_booking(current_user, booking_id):
    """GET /api/bookings/<id>  — fetch a single booking (owner or admin)"""
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    return jsonify({'booking': booking.to_dict()})


@bookings_bp.route('/<booking_id>/cancel', methods=['POST'])
@token_required
def cancel_booking(current_user, booking_id):
    """POST /api/bookings/<id>/cancel  — cancel a booking"""
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    if booking.status == 'cancelled':
        return jsonify({'error': 'Booking already cancelled'}), 400

    event = Event.query.get(booking.event_id)
    booking.status = 'cancelled'
    if event:
        event.booked = max(0, event.booked - booking.seats)
        if event.badge == 'sold-out' and event.booked < event.seats:
            event.badge = 'trending'
    db.session.commit()
    return jsonify({'message': 'Booking cancelled successfully', 'booking': booking.to_dict()})


@bookings_bp.route('/ticket/<ticket_id>', methods=['GET'])
@token_required
def get_by_ticket(current_user, ticket_id):
    """GET /api/bookings/ticket/<ticket_id>  — lookup by ticket ID"""
    booking = Booking.query.filter_by(ticket_id=ticket_id).first()
    if not booking:
        return jsonify({'error': 'Ticket not found'}), 404
    if booking.user_id != current_user.id and current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    return jsonify({'booking': booking.to_dict()})
