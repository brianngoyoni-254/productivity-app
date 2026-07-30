from marshmallow import Schema, fields, validate, ValidationError
from app.models import User, Note

class UserSchema(Schema):
    """Schema for User serialization/deserialization."""
    id = fields.Int(dump_only=True)
    username = fields.Str(required=True, validate=validate.Length(min=3, max=80))
    email = fields.Email(required=True)
    password = fields.Str(load_only=True, required=True, validate=validate.Length(min=6))
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    class Meta:
        fields = ('id', 'username', 'email', 'password', 'created_at', 'updated_at')

class NoteSchema(Schema):
    """Schema for Note serialization/deserialization."""
    id = fields.Int(dump_only=True)
    title = fields.Str(required=True, validate=validate.Length(min=1, max=200))
    content = fields.Str(required=True, validate=validate.Length(min=1))
    category = fields.Str(validate=validate.Length(max=50))
    is_archived = fields.Bool()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    user_id = fields.Int(dump_only=True)
    
    class Meta:
        fields = ('id', 'title', 'content', 'category', 'is_archived', 
                 'created_at', 'updated_at', 'user_id')

# Initialize schemas
user_schema = UserSchema()
users_schema = UserSchema(many=True)
note_schema = NoteSchema()
notes_schema = NoteSchema(many=True)