# app.py - Fixed version
from flask import Flask, render_template, request, redirect, url_for, session
import os
from werkzeug.utils import secure_filename
import pytesseract
from PIL import Image
from database import Database

app = Flask(__name__)
app.secret_key = 'ocr-web-app-secret-key-2024'  # Change this for production

# Configure Tesseract
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# Initialize database
db = Database()

# Create folders
UPLOAD_FOLDER = 'static/uploads'
RESULTS_FOLDER = 'static/results'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['RESULTS_FOLDER'] = RESULTS_FOLDER

# Allowed file extensions
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'bmp', 'gif', 'tiff'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    decorated_function.__name__ = f.__name__
    return decorated_function

@app.route('/')
def home():
    if 'user_email' in session:
        user = db.get_user(session['user_email'])
        if user:
            history = db.get_user_history(session['user_email'])
            return render_template('index.html', 
                                 username=user['name'],
                                 upload_count=len(history))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_email' in session:
        return redirect(url_for('home'))
    
    error = None
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        if not email or not password:
            error = "Please fill in all fields"
        elif db.verify_user(email, password):
            session['user_email'] = email
            user = db.get_user(email)
            session['user_name'] = user['name']
            return redirect(url_for('home'))
        else:
            error = "Invalid email or password"
    
    return render_template('login.html', error=error)

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if 'user_email' in session:
        return redirect(url_for('home'))
    
    error = None
    success = None
    
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        
        if not name or not email or not password:
            error = "Please fill in all fields"
        elif len(password) < 4:
            error = "Password must be at least 4 characters"
        else:
            if db.create_user(email, name, password):
                success = "Account created successfully! You can now login."
            else:
                error = "Email already registered"
    
    return render_template('signup.html', error=error, success=success)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'image' not in request.files:
        return "No file uploaded"
    
    file = request.files['image']
    
    if file.filename == '':
        return "No file selected"
    
    if not allowed_file(file.filename):
        return "File type not allowed. Please upload JPG, PNG, etc."
    
    # Save the file
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    try:
        # Process image with OCR
        img = Image.open(filepath)
        text = pytesseract.image_to_string(img)
        
        # Save text to file
        result_filename = f"{session['user_email']}_{filename}.txt"
        result_path = os.path.join(app.config['RESULTS_FOLDER'], result_filename)
        
        with open(result_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        # Add to user history
        db.add_to_history(session['user_email'], filename, text)
        
        # Get user info
        user = db.get_user(session['user_email'])
        
        return render_template('result.html', 
                             image_url=f"/static/uploads/{filename}",
                             text=text,
                             filename=filename,
                             username=user['name'],
                             text_length=len(text),
                             word_count=len(text.split()))
    
    except Exception as e:
        return f"Error processing image: {str(e)}"

@app.route('/history')
@login_required
def history():
    user_history = db.get_user_history(session['user_email'])
    user = db.get_user(session['user_email'])
    
    return render_template('history.html',
                         username=user['name'],
                         uploads=user_history)

@app.route('/static/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    # Create error pages
    error_templates = {
        '404.html': '''<h1>404 - Page Not Found</h1><p><a href="/">Go Home</a></p>''',
        '500.html': '''<h1>500 - Server Error</h1><p><a href="/">Go Home</a></p>'''
    }
    
    for tpl_name, content in error_templates.items():
        tpl_path = os.path.join('templates', tpl_name)
        if not os.path.exists(tpl_path):
            with open(tpl_path, 'w') as f:
                f.write(content)
    
    app.run(debug=True, port=5000)