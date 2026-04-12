"""
Generate Test Data Script - Create synthetic test data
"""
import sys
import os
import json
import random
from datetime import datetime, timedelta

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.mood import Mood
from app.models.journal import Journal
from app.models.donation import Donation
from app.models.daily_checkin import DailyCheckin
from app.utils.logger import get_logger

logger = get_logger(__name__)

def generate_user_data(count=100):
    """Generate synthetic user data"""
    first_names = ['James', 'Lucy', 'David', 'Sarah', 'Michael', 'Esther', 'Kevin', 'Faith', 'Brian', 'Catherine']
    last_names = ['Kiprop', 'Ndirangu', 'Otieno', 'Mwende', 'Kariuki', 'Njeri', 'Omondi', 'Wambui', 'Kimani', 'Atieno']
    
    users = []
    for i in range(count):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        email = f"test_{i}_{first_name.lower()}.{last_name.lower()}@example.com"
        
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            is_verified=True,
            is_active=True
        )
        user.set_password('Test@123')
        users.append(user)
    
    return users

def generate_mood_data(users, days=30):
    """Generate synthetic mood data"""
    moods = []
    
    for user in users:
        for day in range(days):
            date = datetime.utcnow().date() - timedelta(days=day)
            
            # Simulate realistic mood patterns
            weekday = date.weekday()
            if weekday in [5, 6]:  # Weekend
                base_mood = random.randint(6, 9)
            elif weekday == 0:  # Monday
                base_mood = random.randint(3, 6)
            else:
                base_mood = random.randint(4, 7)
            
            mood = Mood(
                user_id=user.user_id,
                mood_date=date,
                overall_mood=base_mood,
                anxiety_level=random.randint(2, 8),
                stress_level=random.randint(2, 8),
                energy_level=random.randint(3, 9),
                notes=f"Test mood data for {date}",
                created_at=datetime.combine(date, datetime.min.time())
            )
            moods.append(mood)
    
    return moods

def generate_journal_data(users, count_per_user=10):
    """Generate synthetic journal data"""
    templates = [
        "Today was a good day. I felt happy and productive.",
        "Feeling anxious about work tomorrow. Need to relax.",
        "I'm grateful for my family and friends who support me.",
        "Had a difficult conversation today, but I handled it well.",
        "Feeling overwhelmed with everything going on.",
        "Practiced mindfulness today. It helped me feel calmer.",
        "I'm proud of myself for taking time to care for my mental health.",
        "Feeling sad and lonely. Wish I had someone to talk to.",
        "Today was challenging, but I got through it.",
        "I'm learning to be kinder to myself."
    ]
    
    journals = []
    
    for user in users:
        for i in range(count_per_user):
            days_ago = random.randint(1, 30)
            date = datetime.utcnow().date() - timedelta(days=days_ago)
            
            journal = Journal(
                user_id=user.user_id,
                title=f"Journal entry {i+1}",
                content=random.choice(templates),
                entry_type=random.choice(['personal', 'gratitude', 'reflection']),
                created_at=datetime.combine(date, datetime.min.time())
            )
            journals.append(journal)
    
    return journals

def generate_donation_data(users, count=100):
    """Generate synthetic donation data"""
    amounts = [100, 250, 500, 1000, 2000, 5000, 10000]
    purposes = ['general', 'crisis_support', 'operations', 'development']
    
    donations = []
    
    for _ in range(count):
        user = random.choice(users)
        amount = random.choice(amounts)
        
        donation = Donation(
            user_id=user.user_id,
            amount=amount,
            currency='KES',
            donation_type='one-time',
            purpose=random.choice(purposes),
            payment_status='completed',
            is_anonymous=random.choice([True, False])
        )
        donation.generate_donation_reference()
        donation.generate_receipt_number()
        donation.mark_completed()
        donations.append(donation)
    
    return donations

def generate_checkin_data(users, days=30):
    """Generate synthetic check-in data"""
    checkins = []
    
    for user in users:
        for day in range(days):
            date = datetime.utcnow().date() - timedelta(days=day)
            
            # Only 70% of days have check-ins
            if random.random() > 0.7:
                continue
            
            checkin = DailyCheckin(
                user_id=user.user_id,
                checkin_date=date,
                mood_rating=random.randint(3, 10),
                energy_level=random.randint(3, 10),
                anxiety_level=random.randint(2, 9),
                stress_level=random.randint(2, 9),
                sleep_quality=random.randint(3, 10),
                sleep_hours=random.uniform(5, 9),
                completed=True,
                created_at=datetime.combine(date, datetime.min.time())
            )
            checkins.append(checkin)
    
    return checkins

def save_to_json(data, filename):
    """Save data to JSON file"""
    output_dir = "test_data"
    os.makedirs(output_dir, exist_ok=True)
    
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2, default=str)
    
    print(f"Saved to: {filepath}")

def generate_all_test_data():
    """Generate all test data"""
    print("Generating test data...\n")
    
    # Generate users
    print("Generating users...")
    users = generate_user_data(100)
    user_data = [{
        'email': u.email,
        'first_name': u.first_name,
        'last_name': u.last_name,
        'is_active': u.is_active
    } for u in users]
    save_to_json(user_data, 'users.json')
    
    # Generate moods
    print("Generating moods...")
    moods = generate_mood_data(users[:50], 30)
    mood_data = [{
        'user_id': m.user_id,
        'mood_date': m.mood_date.isoformat(),
        'overall_mood': m.overall_mood,
        'anxiety_level': m.anxiety_level,
        'stress_level': m.stress_level
    } for m in moods]
    save_to_json(mood_data, 'moods.json')
    
    # Generate journals
    print("Generating journals...")
    journals = generate_journal_data(users[:50], 10)
    journal_data = [{
        'user_id': j.user_id,
        'title': j.title,
        'content': j.content,
        'entry_type': j.entry_type
    } for j in journals]
    save_to_json(journal_data, 'journals.json')
    
    # Generate donations
    print("Generating donations...")
    donations = generate_donation_data(users[:30], 100)
    donation_data = [{
        'user_id': d.user_id,
        'amount': float(d.amount),
        'purpose': d.purpose,
        'payment_status': d.payment_status
    } for d in donations]
    save_to_json(donation_data, 'donations.json')
    
    # Generate check-ins
    print("Generating check-ins...")
    checkins = generate_checkin_data(users[:50], 30)
    checkin_data = [{
        'user_id': c.user_id,
        'checkin_date': c.checkin_date.isoformat(),
        'mood_rating': c.mood_rating,
        'energy_level': c.energy_level
    } for c in checkins]
    save_to_json(checkin_data, 'checkins.json')
    
    print("\n" + "="*50)
    print(f"Generated:")
    print(f"  Users: {len(users)}")
    print(f"  Moods: {len(moods)}")
    print(f"  Journals: {len(journals)}")
    print(f"  Donations: {len(donations)}")
    print(f"  Check-ins: {len(checkins)}")
    print("\nTest data generation complete!")

if __name__ == '__main__':
    generate_all_test_data()