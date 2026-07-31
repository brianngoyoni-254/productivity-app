from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Note
from app.schemas import note_schema, notes_schema
from marshmallow import ValidationError
import math

notes_bp = Blueprint('notes', __name__)

@notes_bp.route('/', methods=['GET'])
@jwt_required()
def get_notes():
    """Get all notes for the current user with pagination."""
    try:
        current_user_id = int(get_jwt_identity())
        
        # Get pagination parameters
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        # Validate pagination parameters
        if page < 1:
            page = 1
        if per_page < 1 or per_page > 100:
            per_page = 10
        
        # Query notes for current user
        query = Note.query.filter_by(user_id=current_user_id)
        
        # Apply pagination
        paginated_notes = query.paginate(page=page, per_page=per_page, error_out=False)
        
        # Prepare response with pagination metadata
        return jsonify({
            'notes': notes_schema.dump(paginated_notes.items),
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total_items': paginated_notes.total,
                'total_pages': math.ceil(paginated_notes.total / per_page),
                'has_next': paginated_notes.has_next,
                'has_prev': paginated_notes.has_prev
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/', methods=['POST'])
@jwt_required()
def create_note():
    """Create a new note."""
    try:
        current_user_id = int(get_jwt_identity())
        
        # Validate request data
        data = note_schema.load(request.json)
        
        # Create new note
        note = Note(
            title=data['title'],
            content=data['content'],
            category=data.get('category', 'General'),
            is_archived=data.get('is_archived', False),
            user_id=current_user_id
        )
        
        db.session.add(note)
        db.session.commit()
        
        return jsonify({
            'message': 'Note created successfully',
            'note': note.to_dict()
        }), 201
        
    except ValidationError as e:
        return jsonify({'error': e.messages}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>', methods=['GET'])
@jwt_required()
def get_note(note_id):
    """Get a specific note by ID."""
    try:
        current_user_id = int(get_jwt_identity())
        
        # Find the note and verify ownership
        note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
        
        if not note:
            return jsonify({'error': 'Note not found or access denied'}), 404
        
        return jsonify({'note': note.to_dict()}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>', methods=['PATCH'])
@jwt_required()
def update_note(note_id):
    """Update a specific note."""
    try:
        current_user_id = int(get_jwt_identity())
        
        # Find the note and verify ownership
        note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
        
        if not note:
            return jsonify({'error': 'Note not found or access denied'}), 404
        
        # Validate and update data
        data = note_schema.load(request.json, partial=True)
        
        # Update only provided fields
        if 'title' in data:
            note.title = data['title']
        if 'content' in data:
            note.content = data['content']
        if 'category' in data:
            note.category = data['category']
        if 'is_archived' in data:
            note.is_archived = data['is_archived']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Note updated successfully',
            'note': note.to_dict()
        }), 200
        
    except ValidationError as e:
        return jsonify({'error': e.messages}), 400
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@notes_bp.route('/<int:note_id>', methods=['DELETE'])
@jwt_required()
def delete_note(note_id):
    """Delete a specific note."""
    try:
        current_user_id = int(get_jwt_identity())
        
        # Find the note and verify ownership
        note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()
        
        if not note:
            return jsonify({'error': 'Note not found or access denied'}), 404
        
        db.session.delete(note)
        db.session.commit()
        
        return jsonify({'message': 'Note deleted successfully'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500