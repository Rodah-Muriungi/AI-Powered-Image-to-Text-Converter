# models.py - User data management
import json
import os
from datetime import datetime

USERS_FILE = 'data/users.json'
UPLOADS_FILE = 'data/uploads.json'

class Database:
    def __init__(self):
        os.makedirs('data', exist_ok=True)
    
    def load_data(self, filename):
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                return json.load(f)
        return {}
    
    def save_data(self, data, filename):
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    # User methods
    def get_user(self, email):
        users = self.load_data(USERS_FILE)
        return users.get(email)
    
    def create_user(self, email, name, password):
        users = self.load_data(USERS_FILE)
        
        if email in users:
            return False
        
        users[email] = {
            'name': name,
            'password': password,
            'created_at': datetime.now().isoformat(),
            'uploads': 0
        }
        
        self.save_data(users, USERS_FILE)
        return True
    
    # Upload history methods
    def add_upload(self, email, filename, text_length):
        uploads = self.load_data(UPLOADS_FILE)
        
        if email not in uploads:
            uploads[email] = []
        
        uploads[email].append({
            'filename': filename,
            'timestamp': datetime.now().isoformat(),
            'text_length': text_length,
            'text_preview': text_length[:100] if text_length else ''
        })
        
        # Keep only last 20 uploads per user
        if len(uploads[email]) > 20:
            uploads[email] = uploads[email][-20:]
        
        self.save_data(uploads, UPLOADS_FILE)
        
        # Update user upload count
        users = self.load_data(USERS_FILE)
        if email in users:
            users[email]['uploads'] = len(uploads[email])
            self.save_data(users, USERS_FILE)
    
    def get_user_uploads(self, email):
        uploads = self.load_data(UPLOADS_FILE)
        return uploads.get(email, [])