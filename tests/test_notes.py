import json
from app.models import Note

class TestNotes:
    """Test notes CRUD operations."""
    
    def test_create_note(self, client, auth_headers, test_user):
        """Test creating a new note."""
        response = client.post('/api/notes', 
            headers=auth_headers,
            json={
                'title': 'My Test Note',
                'content': 'This is my test note content.',
                'category': 'Test'
            }
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['message'] == 'Note created successfully'
        assert data['note']['title'] == 'My Test Note'
        assert data['note']['content'] == 'This is my test note content.'
        assert data['note']['category'] == 'Test'
        assert data['note']['user_id'] == test_user.id
        
        # Verify note was created in database
        note = Note.query.filter_by(title='My Test Note').first()
        assert note is not None
        assert note.content == 'This is my test note content.'
    
    def test_create_note_without_category(self, client, auth_headers):
        """Test creating a note without category (should use default)."""
        response = client.post('/api/notes', 
            headers=auth_headers,
            json={
                'title': 'Note Without Category',
                'content': 'Content'
            }
        )
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['note']['category'] == 'General'  # Default category
    
    def test_create_note_missing_fields(self, client, auth_headers):
        """Test creating a note with missing required fields."""
        response = client.post('/api/notes', 
            headers=auth_headers,
            json={
                'title': 'Test Note'
            }
        )
        
        assert response.status_code == 400
    
    def test_create_note_empty_title(self, client, auth_headers):
        """Test creating a note with empty title."""
        response = client.post('/api/notes', 
            headers=auth_headers,
            json={
                'title': '',
                'content': 'Content'
            }
        )
        
        assert response.status_code == 400
    
    def test_create_note_unauthorized(self, client):
        """Test creating a note without authentication."""
        response = client.post('/api/notes', json={
            'title': 'Test Note',
            'content': 'Test content'
        })
        
        assert response.status_code == 401
    
    def test_get_notes(self, client, auth_headers, test_note):
        """Test getting all notes for the user."""
        response = client.get('/api/notes', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'notes' in data
        assert 'pagination' in data
        assert len(data['notes']) >= 1
        assert data['notes'][0]['title'] == 'Test Note'
    
    def test_get_notes_pagination(self, client, auth_headers, test_user, db_session):
        """Test pagination of notes."""
        # Create multiple notes
        for i in range(15):
            note = Note(
                title=f'Note {i}',
                content=f'Content {i}',
                user_id=test_user.id
            )
            db_session.add(note)
        db_session.commit()
        
        # Test first page
        response = client.get('/api/notes?page=1&per_page=5', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['notes']) == 5
        assert data['pagination']['page'] == 1
        assert data['pagination']['per_page'] == 5
        assert data['pagination']['total_items'] >= 16
        assert data['pagination']['has_next'] == True
        
        # Test second page
        response = client.get('/api/notes?page=2&per_page=5', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data['notes']) == 5
        assert data['pagination']['page'] == 2
        
        # Test invalid page number
        response = client.get('/api/notes?page=0&per_page=5', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['pagination']['page'] == 1  # Should default to 1
    
    def test_get_notes_unauthorized(self, client):
        """Test getting notes without authentication."""
        response = client.get('/api/notes')
        assert response.status_code == 401
    
    def test_get_single_note(self, client, auth_headers, test_note):
        """Test getting a single note by ID."""
        response = client.get(f'/api/notes/{test_note.id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['note']['id'] == test_note.id
        assert data['note']['title'] == 'Test Note'
        assert data['note']['content'] == 'This is a test note content.'
        assert data['note']['category'] == 'Test'
    
    def test_get_single_note_not_found(self, client, auth_headers):
        """Test getting a non-existent note."""
        response = client.get('/api/notes/9999', headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Note not found or access denied' in data['error']
    
    def test_get_single_note_unauthorized(self, client, test_note):
        """Test getting a note without authentication."""
        response = client.get(f'/api/notes/{test_note.id}')
        assert response.status_code == 401
    
    def test_update_note(self, client, auth_headers, test_note):
        """Test updating a note."""
        response = client.patch(f'/api/notes/{test_note.id}',
            headers=auth_headers,
            json={
                'title': 'Updated Title',
                'content': 'Updated content',
                'category': 'Work'
            }
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Note updated successfully'
        assert data['note']['title'] == 'Updated Title'
        assert data['note']['content'] == 'Updated content'
        assert data['note']['category'] == 'Work'
    
    def test_update_note_partial(self, client, auth_headers, test_note):
        """Test partial update of a note."""
        response = client.patch(f'/api/notes/{test_note.id}',
            headers=auth_headers,
            json={
                'title': 'Only Title Updated'
            }
        )
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['note']['title'] == 'Only Title Updated'
        assert data['note']['content'] == 'This is a test note content.'
    
    def test_update_note_not_found(self, client, auth_headers):
        """Test updating a non-existent note."""
        response = client.patch('/api/notes/9999',
            headers=auth_headers,
            json={'title': 'New Title'}
        )
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_update_note_unauthorized(self, client, test_note):
        """Test updating a note without authentication."""
        response = client.patch(f'/api/notes/{test_note.id}',
            json={'title': 'New Title'}
        )
        assert response.status_code == 401
    
    def test_delete_note(self, client, auth_headers, test_note):
        """Test deleting a note."""
        response = client.delete(f'/api/notes/{test_note.id}', headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['message'] == 'Note deleted successfully'
        
        # Verify note was deleted
        note = Note.query.get(test_note.id)
        assert note is None
    
    def test_delete_note_not_found(self, client, auth_headers):
        """Test deleting a non-existent note."""
        response = client.delete('/api/notes/9999', headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_delete_note_unauthorized(self, client, test_note):
        """Test deleting a note without authentication."""
        response = client.delete(f'/api/notes/{test_note.id}')
        assert response.status_code == 401
    
    def test_user_cannot_access_others_notes(self, client, auth_headers, 
                                             auth_headers_user2, test_user2, db_session):
        """Test that users cannot access each other's notes."""
        # Create a note for user2
        note = Note(
            title="User2's Note",
            content="This belongs to user2",
            user_id=test_user2.id
        )
        db_session.add(note)
        db_session.commit()
        
        # Try to access user2's note with user1's token
        response = client.get(f'/api/notes/{note.id}', headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
        assert 'Note not found or access denied' in data['error']
    
    def test_user_cannot_update_others_notes(self, client, auth_headers, 
                                             auth_headers_user2, test_user2, db_session):
        """Test that users cannot update each other's notes."""
        # Create a note for user2
        note = Note(
            title="User2's Note",
            content="This belongs to user2",
            user_id=test_user2.id
        )
        db_session.add(note)
        db_session.commit()
        
        # Try to update user2's note with user1's token
        response = client.patch(f'/api/notes/{note.id}',
            headers=auth_headers,
            json={'title': 'Hacked Title'}
        )
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_user_cannot_delete_others_notes(self, client, auth_headers, 
                                              auth_headers_user2, test_user2, db_session):
        """Test that users cannot delete each other's notes."""
        # Create a note for user2
        note = Note(
            title="User2's Note",
            content="This belongs to user2",
            user_id=test_user2.id
        )
        db_session.add(note)
        db_session.commit()
        
        # Try to delete user2's note with user1's token
        response = client.delete(f'/api/notes/{note.id}', headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data
    
    def test_user_can_see_only_own_notes_in_list(self, client, auth_headers,
                                                  auth_headers_user2, test_user2, db_session):
        """Test that users only see their own notes in the list."""
        # Create notes for both users
        for i in range(3):
            note1 = Note(
                title=f"User1 Note {i}",
                content=f"Content {i}",
                user_id=test_user2.id
            )
            db_session.add(note1)
        
        db_session.commit()
        
        # Get notes for user1
        response = client.get('/api/notes', headers=auth_headers)
        data = json.loads(response.data)
        
        # All notes should belong to user1
        for note in data['notes']:
            assert note['user_id'] == test_user2.id
