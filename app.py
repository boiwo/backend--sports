from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
from models import db, User, Match, Stadium, Ticket, Team, MatchStatistic, Booking
from datetime import timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sports.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['JWT_SECRET_KEY'] = 'supersecretkey'

db.init_app(app)
jwt = JWTManager(app)

@app.route('/')
def home():
    return {'message': 'Sports Backend is running'}

# 🧑‍💻 AUTHENTICATION

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username exists'}), 400
    user = User(username=data['username'], is_admin=data.get('is_admin', False))
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User registered successfully'})

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['username']).first()
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    token = create_access_token(identity={'id': user.id, 'is_admin': user.is_admin}, expires_delta=timedelta(days=1))
    return jsonify({'access_token': token})

# 👮‍♂️ Decorator for admin
def admin_required(fn):
    @jwt_required()
    def wrapper(*args, **kwargs):
        user = get_jwt_identity()
        if not user['is_admin']:
            return jsonify({'error': 'Admin access required'}), 403
        return fn(*args, **kwargs)
    wrapper.__name__ = fn.__name__
    return wrapper

# 🏟️ STADIUMS

@app.route('/api/stadiums', methods=['GET'])
def get_stadiums():
    stadiums = Stadium.query.all()
    return jsonify([{
        'id': s.id,
        'name': s.name,
        'location': s.location,
        'capacity': s.capacity
    } for s in stadiums])

@app.route('/api/stadiums', methods=['POST'])
@admin_required
def create_stadium():
    data = request.json
    stadium = Stadium(**data)
    db.session.add(stadium)
    db.session.commit()
    return jsonify({'message': 'Stadium created', 'id': stadium.id})

# 🏆 MATCHES

@app.route('/api/matches', methods=['GET'])
def get_matches():
    status = request.args.get('status')
    query = Match.query
    if status:
        query = query.filter_by(status=status)
    matches = query.all()
    return jsonify([{
        'id': m.id,
        'teams': f"{m.team_a} vs {m.team_b}",
        'date': m.date,
        'stadium': m.stadium.name,
        'status': m.status,
        'score': m.live_score
    } for m in matches])

@app.route('/api/matches', methods=['POST'])
@admin_required
def create_match():
    data = request.json
    match = Match(**data)
    db.session.add(match)
    db.session.commit()
    return jsonify({'message': 'Match created', 'id': match.id})

@app.route('/api/matches/<int:id>', methods=['GET'])
def get_match(id):
    match = Match.query.get_or_404(id)
    return jsonify({
        'id': match.id,
        'teams': f"{match.team_a} vs {match.team_b}",
        'date': match.date,
        'stadium': match.stadium.name,
        'status': match.status,
        'score': match.live_score
    })

@app.route('/api/matches/<int:id>/live-score', methods=['PATCH'])
@admin_required
def update_score(id):
    match = Match.query.get_or_404(id)
    match.live_score = request.json.get('live_score', match.live_score)
    db.session.commit()
    return jsonify({'message': 'Live score updated'})

# 🧾 TICKETS

@app.route('/api/tickets/book', methods=['POST'])
@jwt_required()
def book_ticket():
    user = get_jwt_identity()
    data = request.json
    booking = Booking(user_id=user['id'], match_id=data['match_id'])
    db.session.add(booking)
    db.session.flush()
    ticket = Ticket(booking_id=booking.id, seat_number=data.get('seat_number'))
    db.session.add(ticket)
    db.session.commit()
    return jsonify({'message': 'Ticket booked', 'ticket_id': ticket.id})

@app.route('/api/tickets/bookings', methods=['GET'])
@jwt_required()
def user_bookings():
    user = get_jwt_identity()
    bookings = Booking.query.filter_by(user_id=user['id']).all()
    return jsonify([{
        'id': b.id,
        'match_id': b.match_id,
        'status': b.status
    } for b in bookings])

@app.route('/api/tickets/bookings/<int:id>', methods=['GET'])
@jwt_required()
def get_booking(id):
    booking = Booking.query.get_or_404(id)
    return jsonify({
        'id': booking.id,
        'tickets': [{'id': t.id, 'seat': t.seat_number, 'status': t.status} for t in booking.tickets],
        'status': booking.status
    })

@app.route('/api/tickets/bookings/<int:id>/cancel', methods=['PATCH'])
@jwt_required()
def cancel_booking(id):
    booking = Booking.query.get_or_404(id)
    booking.status = 'cancelled'
    for ticket in booking.tickets:
        ticket.status = 'cancelled'
    db.session.commit()
    return jsonify({'message': 'Booking cancelled'})

# 🏳️ TEAMS

@app.route('/api/teams', methods=['GET'])
def get_teams():
    teams = Team.query.all()
    return jsonify([{
        'id': t.id,
        'name': t.name,
        'coach': t.coach,
        'founded': t.founded
    } for t in teams])

@app.route('/api/teams', methods=['POST'])
@admin_required
def create_team():
    data = request.json
    team = Team(**data)
    db.session.add(team)
    db.session.commit()
    return jsonify({'message': 'Team created', 'id': team.id})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
