"""
Database seeding script for development and testing
"""
import random
from datetime import datetime, timedelta
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.profile import Profile
from app.models.user_preference import UserPreference
from app.models.volunteer import Volunteer
from app.models.donation import Donation
from app.models.mood import Mood
from app.models.journal import Journal
from app.models.daily_checkin import DailyCheckin
from app.models.learning_resource import LearningResource
from app.utils.logger import get_logger

logger = get_logger(__name__)

def create_admin():
    """Create admin user"""
    admin = User.query.filter_by(email='admin@ex-mind.health').first()
    if not admin:
        admin = User(
            email='admin@ex-mind.health',
            first_name='Admin',
            last_name='User',
            is_admin=True,
            is_verified=True,
            is_active=True
        )
        admin.set_password('Admin@123')
        db.session.add(admin)
        db.session.commit()
        logger.info("Admin user created")
    
    return admin

def create_volunteers():
    """Create volunteer users"""
    volunteers_data = [
        {'email': 'john@befrienders.ke', 'first_name': 'John', 'last_name': 'Mwangi'},
        {'email': 'mary@befrienders.ke', 'first_name': 'Mary', 'last_name': 'Wanjiku'},
        {'email': 'peter@befrienders.ke', 'first_name': 'Peter', 'last_name': 'Odhiambo'},
        {'email': 'grace@befrienders.ke', 'first_name': 'Grace', 'last_name': 'Akinyi'},
    ]
    
    volunteers = []
    for data in volunteers_data:
        user = User.query.filter_by(email=data['email']).first()
        if not user:
            user = User(
                email=data['email'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                is_volunteer=True,
                is_verified=True,
                is_active=True
            )
            user.set_password('Volunteer@123')
            db.session.add(user)
            db.session.flush()
            
            volunteer = Volunteer(
                user_id=user.user_id,
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                expertise=['anxiety', 'depression', 'crisis'],
                languages=['en', 'sw'],
                status='active'
            )
            db.session.add(volunteer)
            volunteers.append(volunteer)
    
    db.session.commit()
    logger.info(f"Created {len(volunteers)} volunteers")
    return volunteers

def create_test_users(count=10):
    """Create test users"""
    first_names = ['James', 'Lucy', 'David', 'Sarah', 'Michael', 'Esther', 'Kevin', 'Faith', 'Brian', 'Catherine']
    last_names = ['Kiprop', 'Ndirangu', 'Otieno', 'Mwende', 'Kariuki', 'Njeri', 'Omondi', 'Wambui', 'Kimani', 'Atieno']
    
    users = []
    for i in range(count):
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        email = f"{first_name.lower()}.{last_name.lower()}@example.com"
        
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(
                email=email,
                first_name=first_name,
                last_name=last_name,
                is_verified=True,
                is_active=True
            )
            user.set_password('Test@123')
            db.session.add(user)
            db.session.flush()
            
            # Create profile
            profile = Profile(user_id=user.user_id)
            db.session.add(profile)
            
            # Create preferences
            prefs = UserPreference(user_id=user.user_id)
            db.session.add(prefs)
            
            users.append(user)
    
    db.session.commit()
    logger.info(f"Created {len(users)} test users")
    return users

def create_sample_moods(users):
    """Create sample mood entries for users"""
    moods = []
    for user in users:
        for days_ago in range(30, 0, -1):
            date = datetime.utcnow().date() - timedelta(days=days_ago)
            
            mood = Mood(
                user_id=user.user_id,
                mood_date=date,
                overall_mood=random.randint(3, 10),
                anxiety_level=random.randint(2, 9),
                stress_level=random.randint(2, 9),
                energy_level=random.randint(3, 10),
                notes=f"Feeling {random.choice(['good', 'okay', 'tired', 'anxious'])} today"
            )
            db.session.add(mood)
            moods.append(mood)
    
    db.session.commit()
    logger.info(f"Created {len(moods)} mood entries")
    return moods

def create_sample_donations(users):
    """Create sample donation records"""
    donations = []
    for user in users[:5]:  # Only first 5 users have donations
        for _ in range(random.randint(1, 3)):
            donation = Donation(
                user_id=user.user_id,
                amount=random.choice([100, 500, 1000, 2000, 5000]),
                currency='KES',
                donation_type='one-time',
                purpose='general',
                payment_status='completed',
                is_anonymous=random.choice([True, False])
            )
            donation.generate_donation_reference()
            donation.generate_receipt_number()
            donation.mark_completed()
            db.session.add(donation)
            donations.append(donation)
    
    db.session.commit()
    logger.info(f"Created {len(donations)} donations")
    return donations

def create_sample_checkins(users):
    """Create sample daily check-ins"""
    checkins = []
    for user in users:
        for days_ago in range(7, 0, -1):
            date = datetime.utcnow().date() - timedelta(days=days_ago)
            
            checkin = DailyCheckin(
                user_id=user.user_id,
                checkin_date=date,
                mood_rating=random.randint(3, 10),
                energy_level=random.randint(3, 10),
                anxiety_level=random.randint(2, 9),
                stress_level=random.randint(2, 9),
                sleep_quality=random.randint(3, 10),
                sleep_hours=random.uniform(5, 9),
                completed=True
            )
            db.session.add(checkin)
            checkins.append(checkin)
    
    db.session.commit()
    logger.info(f"Created {len(checkins)} daily check-ins")
    return checkins

def create_learning_resources():
    """Create sample learning resources"""
    resources = [
        {
            'title': 'Understanding Anxiety',
            'description': 'Learn about anxiety, its symptoms, and coping strategies.',
            'content_type': 'article',
            'category': 'anxiety',
            'difficulty_level': 'beginner',
            'author': 'Dr. Sarah Kiptoo',
            'is_published': True,
            'is_featured': True
        },
        {
            'title': 'Mindfulness Meditation for Beginners',
            'description': 'A guided meditation to help you practice mindfulness.',
            'content_type': 'video',
            'category': 'mindfulness',
            'duration_minutes': 15,
            'difficulty_level': 'beginner',
            'author': 'Jane Wambui',
            'is_published': True,
            'is_featured': True
        },
        {
            'title': 'CBT Thought Record Worksheet',
            'description': 'Use this worksheet to identify and challenge negative thoughts.',
            'content_type': 'exercise',
            'category': 'cbt',
            'difficulty_level': 'intermediate',
            'author': 'Dr. James Otieno',
            'is_published': True,
            'is_featured': False
        },
        {
            'title': 'Managing Stress at Work',
            'description': 'Tips and techniques for handling workplace stress.',
            'content_type': 'article',
            'category': 'stress',
            'difficulty_level': 'beginner',
            'author': 'Mary Njeri',
            'is_published': True,
            'is_featured': True
        },
        {
            'title': 'Understanding Depression',
            'description': 'A comprehensive guide to understanding depression.',
            'content_type': 'article',
            'category': 'depression',
            'difficulty_level': 'intermediate',
            'author': 'Dr. Peter Mwangi',
            'is_published': True,
            'is_featured': False
        },
    ]
    
    created = []
    for data in resources:
        resource = LearningResource(**data)
        resource.generate_slug()
        db.session.add(resource)
        created.append(resource)
    
    db.session.commit()
    logger.info(f"Created {len(created)} learning resources")
    return created

def seed_all():
    """Run all seed functions"""
    with create_app().app_context():
        logger.info("Starting database seeding...")
        
        # Create admin
        admin = create_admin()
        
        # Create volunteers
        volunteers = create_volunteers()
        
        # Create test users
        test_users = create_test_users(15)
        
        # Create sample data
        all_users = [admin] + volunteers + test_users
        
        # Create sample moods
        create_sample_moods(all_users)
        
        # Create sample donations
        create_sample_donations(all_users)
        
        # Create sample check-ins
        create_sample_checkins(all_users)
        
        # Create learning resources
        create_learning_resources()
        
        logger.info("Database seeding completed!")

if __name__ == '__main__':
    seed_all()