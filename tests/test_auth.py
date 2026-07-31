import json
from app.models import User

class TestAuth:
    """Test authentication endpoints."""
    
    def test_signup_success(self, client, db_session):
        """Test successful user registration."""
        response = client.post('/api/auth/signup', json={
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'User created successfully'
        assert 'access_token' in data
        assert data['user']['username'] == 'newuser'
        assert data['user']['email'] == 'newuser@example.com'
        
        # Verify user was created
        user = User.query.filter_by(username='newuser').first()
        assert user is not None
    
    def test_signup_duplicate_username(self, client, test_user):
        """Test signup with existing username."""
        response = client.post('/api/auth/signup', json={
            'username': 'testuser',
            'email': 'test2@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Username already exists' in data['error']
    
    def test_signup_duplicate_email(self, client, test_user):
        """Test signup with existing email."""
        response = client.post('/api/auth/signup', json={
            'username': 'newuser2',
            'email': 'test@example.com',
            'password': 'password123'
        })
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Email already exists' in data['error']
    
    def test_login_success(self, client, test_user):
        """Test successful login."""
        response = client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'password123'
        })
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Login successful'
        assert 'access_token' in data
        assert 'refresh_token' in data
        assert data['user']['username'] == 'testuser'
    
    def test_login_invalid_password(self, client, test_user):
        """Test login with invalid password."""
        response = client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'wrongpassword'
        })
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Invalid username or password' in data['error']
    
    def test_login_invalid_username(self, client):
        """Test login with non-existent username."""
        response = client.post('/api/auth/login', json={
            'username': 'nonexistent',
            'password': 'password123'
        })
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Invalid username or password' in data['error']
    
    def test_login_missing_credentials(self, client):
        """Test login with missing credentials."""
        response = client.post('/api/auth/login', json={})
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_get_current_user(self, client, auth_headers):
        """Test getting current user info."""
        response = client.get('/api/auth/me', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['user']['username'] == 'testuser'
        assert data['user']['email'] == 'test@example.com'
        assert 'id' in data['user']
    
    def test_get_current_user_unauthorized(self, client):
        """Test getting current user without token."""
        response = client.get('/api/auth/me')
        assert response.status_code in [401, 308]
    
    def test_refresh_token(self, client, test_user):
        """Test refreshing access token."""
        # Login to get refresh token
        login_response = client.post('/api/auth/login', json={
            'username': 'testuser',
            'password': 'password123'
        })
        login_data = json.loads(login_response.data)
        refresh_token = login_data['refresh_token']
        
        # Refresh token
        response = client.post('/api/auth/refresh', 
            headers={'Authorization': f'Bearer {refresh_token}'}
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'access_token' in data
    
    def test_logout(self, client, auth_headers):
        """Test logout endpoint."""
        response = client.post('/api/auth/logout', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        assert 'Successfully logged out' in data['message']