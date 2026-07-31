import pytest
from app import create_app, db
from app.models import User, Note
import tempfile
import os


@pytest.fixture(scope='function')
def app():
    """Create a fresh app instance for each test."""
    # Create a temporary database file for testing
    db_fd, db_path = tempfile.mkstemp()

    app = create_app('testing')
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['JWT_SECRET_KEY'] = 'test-jwt-secret-key'
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False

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
    """Provide a database session bound to the app context for each test."""
    with app.app_context():
        yield db.session
        db.session.rollback()
        db.session.remove()


@pytest.fixture
def test_user(db_session):
    """Create a test user."""
    user = User(
        username='testuser',
        email='test@example.com'
    )
    user.set_password('password123')
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_user2(db_session):
    """Create another test user."""
    user = User(
        username='testuser2',
        email='test2@example.com'
    )
    user.set_password('password123')
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture
def test_note(db_session, test_user):
    """Create a test note."""
    note = Note(
        title='Test Note',
        content='This is a test note content.',
        category='Test',
        user_id=test_user.id
    )
    db_session.add(note)
    db_session.commit()
    db_session.refresh(note)
    return note


@pytest.fixture
def auth_headers(client, test_user):
    """Create authorization headers with a JWT access token."""
    response = client.post('/api/auth/login', json={
        'username': 'testuser',
        'password': 'password123'
    })
    data = response.get_json()
    access_token = data.get('access_token')

    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }


@pytest.fixture
def auth_headers_user2(client, test_user2):
    """Create authorization headers for the second user."""
    response = client.post('/api/auth/login', json={
        'username': 'testuser2',
        'password': 'password123'
    })
    data = response.get_json()
    access_token = data.get('access_token')

    return {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }