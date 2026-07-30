from app import create_app, db
from app.models import User, Note
from faker import Faker
import random

# Create application context
app = create_app('development')

def seed_database():
    """Seed the database with sample data."""
    fake = Faker()
    
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()
        
        # Create sample users
        users = []
        for i in range(5):
            user = User(
                username=fake.user_name(),
                email=fake.email(),
            )
            user.set_password('password123')
            users.append(user)
            db.session.add(user)
        
        db.session.commit()
        
        # Create sample notes for each user
        categories = ['Work', 'Personal', 'Health', 'Education', 'Travel', 'General']
        
        for user in users:
            for i in range(10):
                note = Note(
                    title=fake.sentence(nb_words=5)[:200],
                    content=fake.text(max_nb_chars=500),
                    category=random.choice(categories),
                    is_archived=random.choice([True, False]),
                    user_id=user.id
                )
                db.session.add(note)
        
        db.session.commit()
        
        print("Database seeded successfully!")
        print(f"Created {len(users)} users with notes.")
        
        # Print sample user credentials
        print("\nSample User Credentials:")
        for user in users[:3]:
            print(f"Username: {user.username}, Password: password123")

if __name__ == '__main__':
    seed_database()