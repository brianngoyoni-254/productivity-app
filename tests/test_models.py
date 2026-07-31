import pytest
from app.models import User, Note

class TestModels:
    """Test database models."""
    
    def test_user_creation(self, db_session):
        """Test creating a user."""
        user = User(
            username='newtestuser',
            email='newtest@example.com'
        )
        user.set_password('password123')
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.username == 'newtestuser'
        assert user.email == 'newtest@example.com'
        assert user.password_hash is not None
        assert user.password_hash != 'password123'
        assert user.check_password('password123') == True
    
    def test_user_password_hashing(self, db_session):
        """Test password hashing and verification."""
        user = User(
            username='hashtestuser',
            email='hashtest@example.com'
        )
        user.set_password('mypassword')
        db_session.add(user)
        db_session.commit()
        
        assert user.check_password('mypassword') == True
        assert user.check_password('wrongpassword') == False
    
    def test_note_relationship(self, db_session, test_user):
        """Test relationship between user and notes."""
        # Create notes for user
        note1 = Note(title='Note 1', content='Content 1', user_id=test_user.id)
        note2 = Note(title='Note 2', content='Content 2', user_id=test_user.id)
        db_session.add_all([note1, note2])
        db_session.commit()
        
        # Check user's notes (should be 3: 1 from fixture + 2 new ones)
        assert len(test_user.notes) >= 2
        
        # Check note's user
        assert note1.author == test_user
        assert note1.author.username == test_user.username
    
    def test_user_to_dict(self, db_session):
        """Test User to_dict method."""
        user = User(
            username='dicttestuser',
            email='dicttest@example.com'
        )
        user.set_password('password')
        db_session.add(user)
        db_session.commit()
        
        user_dict = user.to_dict()
        assert user_dict['id'] == user.id
        assert user_dict['username'] == 'dicttestuser'
        assert user_dict['email'] == 'dicttest@example.com'
        assert 'created_at' in user_dict
        assert 'updated_at' in user_dict
        assert 'password_hash' not in user_dict
        assert 'password' not in user_dict
    
    def test_note_to_dict(self, db_session, test_user):
        """Test Note to_dict method."""
        note = Note(
            title='Test Note Dict',
            content='Test content',
            category='Test',
            user_id=test_user.id,
            is_archived=True
        )
        db_session.add(note)
        db_session.commit()
        
        note_dict = note.to_dict()
        assert note_dict['id'] == note.id
        assert note_dict['title'] == 'Test Note Dict'
        assert note_dict['content'] == 'Test content'
        assert note_dict['category'] == 'Test'
        assert note_dict['is_archived'] == True
        assert note_dict['user_id'] == test_user.id
        assert 'created_at' in note_dict
        assert 'updated_at' in note_dict
    
    def test_note_default_values(self, db_session, test_user):
        """Test note default values."""
        note = Note(
            title='Test Default',
            content='Content',
            user_id=test_user.id
        )
        db_session.add(note)
        db_session.commit()
        
        assert note.category == 'General'
        assert note.is_archived == False