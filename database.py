# database.py - Simple file-based database
import json
import os
from datetime import datetime

class Database:
    def __init__(self):
        self.data_dir = 'data'
        os.makedirs(self.data_dir, exist_ok=True)
        self.users_file = os.path.join(self.data_dir, 'users.json')
        self.history_file = os.path.join(self.data_dir, 'history.json')
        
        # Initialize files if they don't exist
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w') as f:
                json.dump({}, f)
        
        if not os.path.exists(self.history_file):
            with open(self.history_file, 'w') as f:
                json.dump({}, f)
    
    def _load_json(self, filename):
        try:
            with open(filename, 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def _save_json(self, data, filename):
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    
    # User operations
    def get_user(self, email):
        users = self._load_json(self.users_file)
        return users.get(email)
    
    def create_user(self, email, name, password):
        users = self._load_json(self.users_file)
        
        if email in users:
            return False
        
        users[email] = {
            'name': name,
            'password': password,
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'uploads': 0
        }
        
        self._save_json(users, self.users_file)
        return True
    
    def verify_user(self, email, password):
        user = self.get_user(email)
        if user and user['password'] == password:
            return True
        return False
    
    # History operations
    def add_to_history(self, email, filename, text):
        history = self._load_json(self.history_file)
        
        if email not in history:
            history[email] = []
        
        history[email].append({
            'filename': filename,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'text_preview': text[:100] if text else '',
            'text_length': len(text)
        })
        
        # Keep only last 10 entries
        history[email] = history[email][-10:]
        
        self._save_json(history, self.history_file)
        return True
    
    def get_user_history(self, email):
        history = self._load_json(self.history_file)
        return history.get(email, [])