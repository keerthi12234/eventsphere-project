from flask import Blueprint, request, jsonify
from database import db, User, Event, Booking
from middleware.auth_middleware import admin_required

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard(current_user):
    """GET /api/admin/dashboard  — summary stats"""
    total_users    = User.query.count()
    total_events   = Event.query.count()
    active_events  = Event.query.filter_by(status='active').count()
    pending_events = Event.query.filter_by(status='pending').count()
    total_bookings = Booking.query.count()
    active_bookings = Booking.query.filter_by(status='active').count()

    # Total revenue from active bookings
    revenue_result = db.session.query(db.func.sum(Booking.amount))\
                               .filter_by(status='active').scalar()
    total_revenue = revenue_result or 0

    return jsonify({
        'stats': {
            'total_users':     total_users,
            'total_events':    total_events,
            'active_events':   active_events,
            'pending_events':  pending_events,
            'total_bookings':  total_bookings,
            'active_bookings': active_bookings,
            'total_revenue':   total_revenue,
            'revenue_display': f'₹{int(total_revenue):,}'
        }
    })


# ─── USERS ───────────────────────────────────────────────────

@admin_bp.route('/users', methods=['GET'])
@admin_required
def get_all_users(current_user):
    """GET /api/admin/users"""
    users = User.query.order_by(User.created_at.desc()).all()
    return jsonify({'users': [u.to_dict() for u in users], 'count': len(users)})


@admin_bp.route('/users/<user_id>', methods=['DELETE'])
@admin_required
def delete_user(current_user, user_id):
    """DELETE /api/admin/users/<id>"""
    if user_id == current_user.id:
        return jsonify({'error': 'Cannot delete yourself'}), 400
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': f'User {user.name} deleted'})


@admin_bp.route('/users/<user_id>/role', methods=['PUT'])
@admin_required
def change_user_role(current_user, user_id):
    """PUT /api/admin/users/<id>/role  — change user role"""
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    new_role = data.get('role')
    if new_role not in ('user', 'organizer', 'admin'):
        return jsonify({'error': 'Invalid role'}), 400
    user.role = new_role
    db.session.commit()
    return jsonify({'message': f'Role updated to {new_role}', 'user': user.to_dict()})


# ─── EVENTS ──────────────────────────────────────────────────

@admin_bp.route('/events', methods=['GET'])
@admin_required
def get_all_events(current_user):
    """GET /api/admin/events  — all events regardless of status"""
    events = Event.query.order_by(Event.created_at.desc()).all()
    return jsonify({'events': [e.to_dict() for e in events], 'count': len(events)})


@admin_bp.route('/events/<event_id>/approve', methods=['POST'])
@admin_required
def approve_event(current_user, event_id):
    """POST /api/admin/events/<id>/approve"""
    event = Event.query.get_or_404(event_id)
    if event.status == 'active':
        return jsonify({'error': 'Event is already active'}), 400
    event.status = 'active'
    db.session.commit()
    return jsonify({'message': f'Event "{event.title}" approved and is now live', 'event': event.to_dict()})


@admin_bp.route('/events/<event_id>/reject', methods=['POST'])
@admin_required
def reject_event(current_user, event_id):
    """POST /api/admin/events/<id>/reject"""
    event = Event.query.get_or_404(event_id)
    event.status = 'cancelled'
    db.session.commit()
    return jsonify({'message': f'Event "{event.title}" rejected', 'event': event.to_dict()})


# ─── BOOKINGS ────────────────────────────────────────────────

@admin_bp.route('/bookings', methods=['GET'])
@admin_required
def get_all_bookings(current_user):
    """GET /api/admin/bookings  — all bookings"""
    bookings = Booking.query.order_by(Booking.booked_at.desc()).all()
    return jsonify({'bookings': [b.to_dict() for b in bookings], 'count': len(bookings)})
