
import pytest
from app import create_app, db
from app.models import User, Note
from flask_jwt_extended import create_access_token
import tempfile
import os

@pytest.fixture(scope='session')
def app():
    """Create and configure a new app instance for each test."""
    # Create a temporary database for testing
    db_fd, db_path = tempfile.mkstemp()
    
    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['JWT_SECRET_KEY'] = 'test-jwt-secret-key'
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    yield app
    
    # Cleanup
    with app.app_context():
        db.drop_all()
    os.close(db_fd)
    os.unlink(db_path)

@pytest.fixture
def client(app):
    """A test client for the app."""
    return app.test_client()

@pytest.fixture
def db_session(app):
    """Create a new database session for a test."""
    with app.app_context():
        db.session.begin_nested()
        yield db.session
        db.session.rollback()

@pytest.fixture
def test_user(app, db_session):
    """Create a test user."""
    user = User(
        username='testuser',
        email='test@example.com'
    )
    user.set_password('password123')
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def test_user2(app, db_session):
    """Create another test user."""
    user = User(
        username='testuser2',
        email='test2@example.com'
    )
    user.set_password('password123')
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def test_note(app, db_session, test_user):
    """Create a test note."""
    note = Note(
        title='Test Note',
        content='This is a test note content.',
        category='Test',
        user_id=test_user.id
    )
    db_session.add(note)
    db_session.commit()
    return note

@pytest.fixture
def auth_headers(test_user):
    """Create authorization headers with JWT token."""
    access_token = create_access_token(identity=test_user.id)
    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }

@pytest.fixture
def auth_headers_user2(test_user2):
    """Create authorization headers for second user."""
    access_token = create_access_token(identity=test_user2.id)
    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
