from app.models import User, Note
import pytest

class TestModels:
    """Test database models."""
    
    def test_user_creation(self, db_session):
        """Test creating a user."""
        user = User(
            username='testuser',
            email='test@example.com'
        )
        user.set_password('password123')
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.password_hash is not None
        assert user.password_hash != 'password123'
    
    def test_user_password_hashing(self, db_session):
        """Test password hashing and verification."""
        user = User(username='testuser', email='test@example.com')
        user.set_password('mypassword')
        db_session.add(user)
        db_session.commit()
        
        assert user.check_password('mypassword') == True
        assert user.check_password('wrongpassword') == False
    
    def test_user_unique_username(self, db_session):
        """Test unique constraint on username."""
        user1 = User(username='uniqueuser', email='unique1@example.com')
        user1.set_password('password')
        db_session.add(user1)
        db_session.commit()
        
        # Try to create another user with same username
        user2 = User(username='uniqueuser', email='unique2@example.com')
        user2.set_password('password')
        db_session.add(user2)
        
        with pytest.raises(Exception):
            db_session.commit()
        db_session.rollback()
    
    def test_user_unique_email(self, db_session):
        """Test unique constraint on email."""
        user1 = User(username='user1', email='unique@example.com')
        user1.set_password('password')
        db_session.add(user1)
        db_session.commit()
        
        # Try to create another user with same email
        user2 = User(username='user2', email='unique@example.com')
        user2.set_password('password')
        db_session.add(user2)
        
        with pytest.raises(Exception):
            db_session.commit()
        db_session.rollback()
    
    def test_note_creation(self, db_session, test_user):
        """Test creating a note."""
        note = Note(
            title='Test Note',
            content='Test content',
            category='Test',
            user_id=test_user.id
        )
        db_session.add(note)
        db_session.commit()
        
        assert note.id is not None
        assert note.title == 'Test Note'
        assert note.content == 'Test content'
        assert note.category == 'Test'
        assert note.user_id == test_user.id
        assert note.is_archived == False  # Default value
    
    def test_note_relationship(self, db_session, test_user):
        """Test relationship between user and notes."""
        # Create notes for user
        note1 = Note(title='Note 1', content='Content 1', user_id=test_user.id)
        note2 = Note(title='Note 2', content='Content 2', user_id=test_user.id)
        db_session.add_all([note1, note2])
        db_session.commit()
        
        # Check user's notes
        assert len(test_user.notes) == 2
        assert test_user.notes[0].title == 'Note 1'
        assert test_user.notes[1].title == 'Note 2'
        
        # Check note's user
        assert note1.author == test_user
        assert note1.author.username == test_user.username
    
    def test_user_to_dict(self, db_session):
        """Test User to_dict method."""
        user = User(username='testuser', email='test@example.com')
        user.set_password('password')
        db_session.add(user)
        db_session.commit()
        
        user_dict = user.to_dict()
        assert user_dict['id'] == user.id
        assert user_dict['username'] == 'testuser'
        assert user_dict['email'] == 'test@example.com'
        assert 'created_at' in user_dict
        assert 'updated_at' in user_dict
        # Password should not be in the dict
        assert 'password_hash' not in user_dict
        assert 'password' not in user_dict
    
    def test_note_to_dict(self, db_session, test_user):
        """Test Note to_dict method."""
        note = Note(
            title='Test Note',
            content='Test content',
            category='Test',
            user_id=test_user.id,
            is_archived=True
        )
        db_session.add(note)
        db_session.commit()
        
        note_dict = note.to_dict()
        assert note_dict['id'] == note.id
        assert note_dict['title'] == 'Test Note'
        assert note_dict['content'] == 'Test content'
        assert note_dict['category'] == 'Test'
        assert note_dict['is_archived'] == True
        assert note_dict['user_id'] == test_user.id
        assert 'created_at' in note_dict
        assert 'updated_at' in note_dict
    
    def test_note_default_values(self, db_session, test_user):
        """Test note default values."""
        note = Note(
            title='Test Note',
            content='Content',
            user_id=test_user.id
        )
        db_session.add(note)
        db_session.commit()
        
        assert note.category == 'General'  # Default
        assert note.is_archived == False  # Default
    
    def test_cascade_delete_user(self, db_session, test_user):
        """Test that deleting a user deletes their notes."""
        # Create notes for user
        note1 = Note(title='Note 1', content='Content 1', user_id=test_user.id)
        note2 = Note(title='Note 2', content='Content 2', user_id=test_user.id)
        db_session.add_all([note1, note2])
        db_session.commit()
        
        # Delete user
        db_session.delete(test_user)
        db_session.commit()
        
        # Notes should be deleted
        notes = Note.query.all()
        assert len(notes) == 0
