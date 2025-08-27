from models import db, Stadium, Team, Match
from app import app

with app.app_context():
    db.drop_all()
    db.create_all()

    # Add stadiums
    stadiums = [
        Stadium(name='Talanta Stadium', location='Nairobi, Kenya', capacity=62000),
        Stadium(name='Moi Sports Centre Kasarani', location='Nairobi, Kenya', capacity=60000),
        Stadium(name='Benjamin Mkapa Stadium', location='Dodoma, Tanzania', capacity=60000),
        Stadium(name='Nyayo Stadium', location='Nairobi, Kenya', capacity=60000),
    ]
    db.session.add_all(stadiums)
    db.session.commit()

    # Add teams as countries only
    countries = [
        Team(name='Kenya'),
        Team(name='Zambia'),
        Team(name='Madagascar'),
        Team(name='DRC Congo'),
        Team(name='Uganda'),
        Team(name='Algeria'),
        Team(name='Malawi'),
        Team(name='Morocco'),
        Team(name='Nigeria')
    ]
    db.session.add_all(countries)
    db.session.commit()

    # Add matches using country names as teams
    m1 = Match(team_a='Kenya', team_b='Uganda', date='2025-09-01', stadium_id=2)  # Moi Sports Centre Kasarani
    m2 = Match(team_a='Zambia', team_b='DRC Congo', date='2025-09-10', stadium_id=3)  # Benjamin Mkapa Stadium
    m3 = Match(team_a='Algeria', team_b='Morocco', date='2025-09-15', stadium_id=4)  # Nyayo Stadium
    m4 = Match(team_a='Madagascar', team_b='Nigeria', date='2025-09-20', stadium_id=1)  # Talanta Stadium

    db.session.add_all([m1, m2, m3, m4])
    db.session.commit()

    print("✅ Seed data with countries as teams inserted successfully.")
