import uuid
from flask import Blueprint, request, jsonify
from database import db, Event
from middleware.auth_middleware import token_required, admin_required

events_bp = Blueprint('events', __name__)


@events_bp.route('/', methods=['GET'])
def get_events():
    """GET /api/events/  — public, supports filtering"""
    category = request.args.get('category')
    status   = request.args.get('status', 'active')
    search   = request.args.get('search', '').strip()
    free_only = request.args.get('free') == 'true'

    query = Event.query
    if status:
        query = query.filter_by(status=status)
    if category and category.lower() != 'all':
        query = query.filter(Event.category.ilike(f'%{category}%'))
    if search:
        query = query.filter(
            Event.title.ilike(f'%{search}%') |
            Event.venue.ilike(f'%{search}%') |
            Event.category.ilike(f'%{search}%')
        )
    if free_only:
        query = query.filter(Event.price == 0)

    events = query.order_by(Event.created_at.desc()).all()
    return jsonify({'events': [e.to_dict() for e in events], 'count': len(events)})


@events_bp.route('/<event_id>', methods=['GET'])
def get_event(event_id):
    """GET /api/events/<id>  — public"""
    event = Event.query.get_or_404(event_id)
    return jsonify({'event': event.to_dict()})


@events_bp.route('/', methods=['POST'])
@token_required
def create_event(current_user):
    """POST /api/events/  — organizer or admin"""
    if current_user.role not in ('organizer', 'admin'):
        return jsonify({'error': 'Organizer or Admin access required'}), 403

    data = request.get_json()
    required = ['title', 'date', 'venue', 'seats']
    for field in required:
        if not data.get(field):
            return jsonify({'error': f'{field} is required'}), 400

    # Admin-created events go live immediately; organizer events need approval
    status = 'active' if current_user.role == 'admin' else 'pending'

    event = Event(
        id           = str(uuid.uuid4()),
        title        = data['title'].strip(),
        description  = data.get('description', ''),
        category     = data.get('category', 'General'),
        date         = data['date'],
        time         = data.get('time', 'TBD'),
        venue        = data['venue'].strip(),
        seats        = int(data['seats']),
        price        = float(data.get('price', 0)),
        badge        = data.get('badge', 'new'),
        image_url    = data.get('image_url', ''),
        status       = status,
        organizer_id = current_user.id
    )
    db.session.add(event)
    db.session.commit()
    return jsonify({'message': 'Event created', 'event': event.to_dict()}), 201


@events_bp.route('/<event_id>', methods=['PUT'])
@token_required
def update_event(current_user, event_id):
    """PUT /api/events/<id>  — owner or admin"""
    event = Event.query.get_or_404(event_id)

    if current_user.role != 'admin' and event.organizer_id != current_user.id:
        return jsonify({'error': 'Permission denied'}), 403

    data = request.get_json()
    fields = ['title', 'description', 'category', 'date', 'time', 'venue',
              'seats', 'price', 'badge', 'image_url']
    for field in fields:
        if field in data:
            setattr(event, field, data[field])

    db.session.commit()
    return jsonify({'message': 'Event updated', 'event': event.to_dict()})


@events_bp.route('/<event_id>', methods=['DELETE'])
@token_required
def delete_event(current_user, event_id):
    """DELETE /api/events/<id>  — owner or admin"""
    event = Event.query.get_or_404(event_id)
    if current_user.role != 'admin' and event.organizer_id != current_user.id:
        return jsonify({'error': 'Permission denied'}), 403

    db.session.delete(event)
    db.session.commit()
    return jsonify({'message': 'Event deleted'})


@events_bp.route('/categories/list', methods=['GET'])
def get_categories():
    """GET /api/events/categories/list  — distinct categories"""
    cats = db.session.query(Event.category).distinct().all()
    return jsonify({'categories': [c[0] for c in cats if c[0]]})
