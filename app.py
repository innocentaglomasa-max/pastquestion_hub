from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify, abort, make_response
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
from datetime import datetime
import uuid
import mimetypes

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///past_questions.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.environ.get('UPLOAD_FOLDER', 'uploads')

# Ensure upload folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PastQuestion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    course_code = db.Column(db.String(20), nullable=False)
    course_name = db.Column(db.String(200), nullable=False)
    semester = db.Column(db.String(20), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    uploaded_by = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)
    downloads = db.Column(db.Integer, default=0)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    search_query = request.args.get('search', '')
    if search_query:
        past_questions = PastQuestion.query.filter(
            db.or_(
                PastQuestion.course_name.contains(search_query),
                PastQuestion.course_code.contains(search_query),
                PastQuestion.title.contains(search_query)
            )
        ).order_by(PastQuestion.uploaded_at.desc()).all()
    else:
        past_questions = PastQuestion.query.order_by(PastQuestion.uploaded_at.desc()).all()
    
    return render_template('dashboard.html', past_questions=past_questions, search_query=search_query)

@app.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        title = request.form['title']
        course_code = request.form['course_code']
        course_name = request.form['course_name']
        semester = request.form['semester']
        year = request.form['year']
        file = request.files['file']
        
        if file and file.filename:
            filename = secure_filename(file.filename)
            # Generate unique filename
            unique_filename = f"{uuid.uuid4()}_{filename}"
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(file_path)
            
            past_question = PastQuestion(
                title=title,
                course_code=course_code,
                course_name=course_name,
                semester=semester,
                year=year,
                file_path=file_path,
                uploaded_by=current_user.id
            )
            
            db.session.add(past_question)
            db.session.commit()
            
            flash('Past question uploaded successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Please select a file', 'error')
    
    return render_template('upload.html')

@app.route('/view/<int:question_id>')
@login_required
def view_question(question_id):
    past_question = PastQuestion.query.get_or_404(question_id)
    
    # Get related questions for the same course
    related_questions = PastQuestion.query.filter(
        db.and_(
            PastQuestion.id != question_id,
            db.or_(
                PastQuestion.course_code == past_question.course_code,
                PastQuestion.course_name == past_question.course_name
            )
        )
    ).limit(3).all()
    
    return render_template('view_question.html', 
                         past_question=past_question, 
                         related_questions=related_questions)

@app.route('/download_question/<int:question_id>')
@login_required
def download_question(question_id):
    past_question = PastQuestion.query.get_or_404(question_id)
    # If you store only the filename, use the next line:
    # file_path = os.path.join(app.config['UPLOAD_FOLDER'], past_question.file_path)
    file_path = past_question.file_path

    if not os.path.isfile(file_path):
        flash('File not found', 'error')
        return redirect(url_for('dashboard'))

    past_question.downloads += 1
    db.session.commit()
    return send_file(file_path, as_attachment=True)

# Public route for in-browser viewing (no login required, as_attachment=False)
@app.route('/public_question/<int:question_id>')
def public_question(question_id):
    past_question = PastQuestion.query.get_or_404(question_id)
    file_path = past_question.file_path
    if not os.path.isfile(file_path):
        abort(404)
    mime_type, _ = mimetypes.guess_type(file_path)
    if not mime_type:
        mime_type = 'application/octet-stream'
    response = make_response(send_file(file_path, mimetype=mime_type))
    # Force inline display for PDFs and other viewable types
    filename = os.path.basename(file_path)
    if mime_type in ['application/pdf', 'image/png', 'image/jpeg', 'image/gif']:
        response.headers['Content-Disposition'] = f'inline; filename=\"{filename}\"'
    else:
        # For other types, still try inline, fallback to attachment if needed
        response.headers['Content-Disposition'] = f'inline; filename=\"{filename}\"'
    return response

@app.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    if not current_user.is_admin:
        flash('Access denied. Admin privileges required.', 'error')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        is_admin = 'is_admin' in request.form
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already exists', 'error')
            return render_template('register.html')
        
        user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password),
            is_admin=is_admin
        )
        
        db.session.add(user)
        db.session.commit()
        
        flash('User registered successfully!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('register.html')

@app.route('/api/search')
@login_required
def api_search():
    query = request.args.get('q', '')
    if query:
        results = PastQuestion.query.filter(
            db.or_(
                PastQuestion.course_name.contains(query),
                PastQuestion.course_code.contains(query),
                PastQuestion.title.contains(query)
            )
        ).limit(10).all()
        
        return jsonify([{
            'id': q.id,
            'title': q.title,
            'course_code': q.course_code,
            'course_name': q.course_name,
            'semester': q.semester,
            'year': q.year
        } for q in results])
    
    return jsonify([])

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Create default admin user if none exists
        if not User.query.filter_by(is_admin=True).first():
            admin = User(
                username='admin',
                email='admin@akatsi.edu.gh',
                password_hash=generate_password_hash('admin123'),
                is_admin=True
            )
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: username='admin', password='admin123'")
    
    app.run(debug=True)