from flask import Flask, render_template_string, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Database configuration - works on both local and deployment
import os
basedir = os.path.abspath(os.path.dirname(__file__))
database_path = os.path.join(basedir, 'spithub.db')

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize database
db = SQLAlchemy(app)


# ==================== MODELS ====================

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    user_type = db.Column(db.String(50), nullable=False)
    
    posts = db.relationship('Post', backref='author', lazy=True, foreign_keys='Post.author_id')
    messages = db.relationship('Message', backref='author', lazy=True)
    events = db.relationship('Event', backref='author', lazy=True, foreign_keys='Event.author_id')

class Committee(db.Model):
    __tablename__ = 'committees'
    committee_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    head_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    
    posts = db.relationship('Post', backref='committee', lazy=True)
    messages = db.relationship('Message', backref='committee', lazy=True)
    events = db.relationship('Event', backref='committee', lazy=True)
    head = db.relationship('User', foreign_keys=[head_id])

class Post(db.Model):
    __tablename__ = 'posts'
    post_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    committee_id = db.Column(db.Integer, db.ForeignKey('committees.committee_id'), nullable=False)

class Message(db.Model):
    __tablename__ = 'messages'
    message_id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    author_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    committee_id = db.Column(db.Integer, db.ForeignKey('committees.committee_id'), nullable=False)

class Event(db.Model):
    __tablename__ = 'events'
    event_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200))
    description = db.Column(db.Text)
    author_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    committee_id = db.Column(db.Integer, db.ForeignKey('committees.committee_id'), nullable=False)

# ==================== HTML TEMPLATES ====================

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>SpitHub - Login</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        :root {
            --royal-blue: #4169E1;
            --royal-blue-dark: #2B4C9B;
            --royal-blue-light: #6B8FE8;
            --bg-light: #FFFFFF;
            --bg-light-secondary: #F8F9FA;
            --text-light: #212529;
            --text-light-secondary: #6C757D;
            --border-light: #E0E0E0;
            
            --bg-dark: #1A1A1A;
            --bg-dark-secondary: #2D2D2D;
            --text-dark: #FFFFFF;
            --text-dark-secondary: #B0B0B0;
            --border-dark: #3A3A3A;
        }
        
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            min-height: 100vh;
            display: flex;
            justify-content: center;
            align-items: center;
            padding: 20px;
            transition: background-color 0.3s, color 0.3s;
        }
        
        body.light-mode {
            background: linear-gradient(135deg, var(--royal-blue-light) 0%, var(--royal-blue) 100%);
            color: var(--text-light);
        }
        
        body.dark-mode {
            background: linear-gradient(135deg, #0F1419 0%, #1C2938 100%);
            color: var(--text-dark);
        }
        
        .container {
            background: var(--bg-light);
            border-radius: 24px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.2);
            padding: 48px;
            max-width: 480px;
            width: 100%;
            position: relative;
        }
        
        .dark-mode .container {
            background: var(--bg-dark-secondary);
            box-shadow: 0 20px 60px rgba(0,0,0,0.5);
        }
        
        .theme-toggle {
            position: absolute;
            top: 24px;
            right: 24px;
            background: var(--bg-light-secondary);
            border: 2px solid var(--border-light);
            width: 56px;
            height: 32px;
            border-radius: 16px;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        .dark-mode .theme-toggle {
            background: var(--bg-dark);
            border-color: var(--border-dark);
        }
        
        .theme-toggle::before {
            content: '☀️';
            position: absolute;
            left: 4px;
            top: 50%;
            transform: translateY(-50%);
            width: 24px;
            height: 24px;
            background: white;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            transition: all 0.3s;
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .dark-mode .theme-toggle::before {
            content: '🌙';
            left: 26px;
            background: var(--royal-blue);
        }
        
        .logo {
            text-align: center;
            margin-bottom: 32px;
        }
        
        .logo h1 {
            font-size: 42px;
            color: var(--royal-blue);
            margin-bottom: 8px;
            font-weight: 700;
        }
        
        .dark-mode .logo h1 {
            color: var(--royal-blue-light);
        }
        
        .logo p {
            color: var(--text-light-secondary);
            font-size: 15px;
        }
        
        .dark-mode .logo p {
            color: var(--text-dark-secondary);
        }
        
        .tabs {
            display: flex;
            margin-bottom: 32px;
            background: var(--bg-light-secondary);
            border-radius: 12px;
            padding: 4px;
        }
        
        .dark-mode .tabs {
            background: var(--bg-dark);
        }
        
        .tab {
            flex: 1;
            padding: 12px;
            text-align: center;
            cursor: pointer;
            color: var(--text-light-secondary);
            font-weight: 600;
            border-radius: 8px;
            transition: all 0.3s;
        }
        
        .dark-mode .tab {
            color: var(--text-dark-secondary);
        }
        
        .tab.active {
            background: white;
            color: var(--royal-blue);
            box-shadow: 0 2px 8px rgba(0,0,0,0.1);
        }
        
        .dark-mode .tab.active {
            background: var(--bg-dark-secondary);
            color: var(--royal-blue-light);
        }
        
        .form-container {
            display: none;
        }
        
        .form-container.active {
            display: block;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: var(--text-light);
            font-weight: 500;
            font-size: 14px;
        }
        
        .dark-mode label {
            color: var(--text-dark);
        }
        
        input, select {
            width: 100%;
            padding: 14px 16px;
            border: 2px solid var(--border-light);
            border-radius: 12px;
            font-size: 15px;
            transition: all 0.3s;
            background: var(--bg-light);
            color: var(--text-light);
        }
        
        .dark-mode input, .dark-mode select {
            background: var(--bg-dark);
            border-color: var(--border-dark);
            color: var(--text-dark);
        }
        
        input:focus, select:focus {
            outline: none;
            border-color: var(--royal-blue);
            box-shadow: 0 0 0 3px rgba(65, 105, 225, 0.1);
        }
        
        button {
            width: 100%;
            padding: 16px;
            background: var(--royal-blue);
            color: white;
            border: none;
            border-radius: 12px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        button:hover {
            background: var(--royal-blue-dark);
            transform: translateY(-2px);
            box-shadow: 0 8px 24px rgba(65, 105, 225, 0.3);
        }
        
        .alert {
            padding: 14px;
            border-radius: 12px;
            margin-bottom: 24px;
            font-size: 14px;
        }
        
        .alert-error {
            background: #FEE;
            color: #C33;
            border: 1px solid #FCC;
        }
        
        .dark-mode .alert-error {
            background: rgba(220, 53, 69, 0.2);
            border-color: rgba(220, 53, 69, 0.4);
        }
        
        .alert-success {
            background: #EFE;
            color: #3C3;
            border: 1px solid #CFC;
        }
        
        .dark-mode .alert-success {
            background: rgba(40, 167, 69, 0.2);
            border-color: rgba(40, 167, 69, 0.4);
        }
    </style>
</head>
<body class="light-mode">
    <div class="container">
        <div class="theme-toggle" onclick="toggleTheme()"></div>
        
        <div class="logo">
            <h1>🎓 SpitHub</h1>
            <p>Student Committee Management Platform</p>
        </div>
        
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        <div class="tabs">
            <div class="tab active" onclick="showForm('login')">Login</div>
            <div class="tab" onclick="showForm('register')">Register</div>
        </div>
        
        <div id="login-form" class="form-container active">
            <form method="POST" action="{{ url_for('login') }}">
                <div class="form-group">
                    <label>Email</label>
                    <input type="email" name="email" required placeholder="your.email@example.com">
                </div>
                <div class="form-group">
                    <label>Password</label>
                    <input type="password" name="password" required placeholder="Enter your password">
                </div>
                <button type="submit">Login</button>
            </form>
        </div>
        
        <div id="register-form" class="form-container">
            <form method="POST" action="{{ url_for('register') }}">
                <div class="form-group">
                    <label>Full Name</label>
                    <input type="text" name="name" required placeholder="John Doe">
                </div>
                <div class="form-group">
                    <label>Email</label>
                    <input type="email" name="email" required placeholder="your.email@example.com">
                </div>
                <div class="form-group">
                    <label>Password</label>
                    <input type="password" name="password" required minlength="6" placeholder="Minimum 6 characters">
                </div>
                <div class="form-group">
                    <label>User Type</label>
                    <select name="user_type" required>
                        <option value="student">Student</option>
                        <option value="committee_head">Committee Head</option>
                        <option value="faculty">Faculty Advisor</option>
                    </select>
                </div>
                <button type="submit">Register</button>
            </form>
        </div>
    </div>
    
    <script>
        function showForm(formType) {
            document.querySelectorAll('.tab').forEach(tab => tab.classList.remove('active'));
            document.querySelectorAll('.form-container').forEach(form => form.classList.remove('active'));
            
            if (formType === 'login') {
                document.querySelectorAll('.tab')[0].classList.add('active');
                document.getElementById('login-form').classList.add('active');
            } else {
                document.querySelectorAll('.tab')[1].classList.add('active');
                document.getElementById('register-form').classList.add('active');
            }
        }
        
        function toggleTheme() {
            document.body.classList.toggle('dark-mode');
            document.body.classList.toggle('light-mode');
            localStorage.setItem('theme', document.body.classList.contains('dark-mode') ? 'dark' : 'light');
        }
        
        // Load saved theme
        if (localStorage.getItem('theme') === 'dark') {
            document.body.classList.remove('light-mode');
            document.body.classList.add('dark-mode');
        }
    </script>
</body>
</html>
"""

MAIN_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>SpitHub - Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        :root {
            --royal-blue: #4169E1;
            --royal-blue-dark: #2B4C9B;
            --royal-blue-light: #6B8FE8;
            --bg-light: #FFFFFF;
            --bg-light-secondary: #F8F9FA;
            --text-light: #212529;
            --text-light-secondary: #6C757D;
            --border-light: #E0E0E0;
            
            --bg-dark: #1A1A1A;
            --bg-dark-secondary: #2D2D2D;
            --text-dark: #FFFFFF;
            --text-dark-secondary: #B0B0B0;
            --border-dark: #3A3A3A;
        }
        
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            transition: background-color 0.3s, color 0.3s;
        }
        
        body.light-mode {
            background: var(--bg-light-secondary);
            color: var(--text-light);
        }
        
        body.dark-mode {
            background: var(--bg-dark);
            color: var(--text-dark);
        }
        
        .navbar {
            background: var(--bg-light);
            padding: 16px 24px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            position: sticky;
            top: 0;
            z-index: 100;
        }
        
        .dark-mode .navbar {
            background: var(--bg-dark-secondary);
            box-shadow: 0 1px 3px rgba(0,0,0,0.3);
        }
        
        .navbar h1 {
            font-size: 24px;
            color: var(--royal-blue);
        }
        
        .dark-mode .navbar h1 {
            color: var(--royal-blue-light);
        }
        
        .navbar .right {
            display: flex;
            align-items: center;
            gap: 16px;
        }
        
        .user-badge {
            background: var(--bg-light-secondary);
            padding: 8px 16px;
            border-radius: 20px;
            font-size: 14px;
            color: var(--text-light-secondary);
        }
        
        .dark-mode .user-badge {
            background: var(--bg-dark);
            color: var(--text-dark-secondary);
        }
        
        .theme-toggle-nav {
            background: var(--bg-light-secondary);
            border: 2px solid var(--border-light);
            width: 48px;
            height: 28px;
            border-radius: 14px;
            cursor: pointer;
            position: relative;
            transition: all 0.3s;
        }
        
        .dark-mode .theme-toggle-nav {
            background: var(--bg-dark);
            border-color: var(--border-dark);
        }
        
        .theme-toggle-nav::before {
            content: '☀️';
            position: absolute;
            left: 2px;
            top: 50%;
            transform: translateY(-50%);
            width: 20px;
            height: 20px;
            background: var(--royal-blue);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 12px;
            transition: all 0.3s;
        }
        
        .dark-mode .theme-toggle-nav::before {
            content: '🌙';
            left: 22px;
        }
        
        .logout-btn {
            background: var(--royal-blue);
            color: white;
            padding: 10px 20px;
            border-radius: 8px;
            text-decoration: none;
            font-weight: 600;
            font-size: 14px;
            transition: all 0.3s;
        }
        
        .logout-btn:hover {
            background: var(--royal-blue-dark);
        }
        
        .tab-nav {
            background: var(--bg-light);
            border-bottom: 1px solid var(--border-light);
            display: flex;
            overflow-x: auto;
            position: sticky;
            top: 57px;
            z-index: 99;
        }
        
        .dark-mode .tab-nav {
            background: var(--bg-dark-secondary);
            border-color: var(--border-dark);
        }
        
        .tab-nav-item {
            padding: 16px 24px;
            cursor: pointer;
            color: var(--text-light-secondary);
            font-weight: 600;
            white-space: nowrap;
            transition: all 0.3s;
            border-bottom: 3px solid transparent;
        }
        
        .dark-mode .tab-nav-item {
            color: var(--text-dark-secondary);
        }
        
        .tab-nav-item:hover {
            color: var(--royal-blue);
        }
        
        .tab-nav-item.active {
            color: var(--royal-blue);
            border-bottom-color: var(--royal-blue);
        }
        
        .dark-mode .tab-nav-item.active {
            color: var(--royal-blue-light);
            border-bottom-color: var(--royal-blue-light);
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
            padding: 24px;
        }
        
        .tab-content {
            display: none;
        }
        
        .tab-content.active {
            display: block;
        }
        
        .alert {
            padding: 14px 16px;
            border-radius: 12px;
            margin-bottom: 24px;
            font-size: 14px;
        }
        
        .alert-error {
            background: #FEE;
            color: #C33;
            border: 1px solid #FCC;
        }
        
        .dark-mode .alert-error {
            background: rgba(220, 53, 69, 0.2);
            border-color: rgba(220, 53, 69, 0.4);
        }
        
        .alert-success {
            background: #EFE;
            color: #3C3;
            border: 1px solid #CFC;
        }
        
        .dark-mode .alert-success {
            background: rgba(40, 167, 69, 0.2);
            border-color: rgba(40, 167, 69, 0.4);
        }
        
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }
        
        .stat-card {
            background: var(--bg-light);
            padding: 20px;
            border-radius: 16px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }
        
        .dark-mode .stat-card {
            background: var(--bg-dark-secondary);
        }
        
        .stat-card h3 {
            color: var(--royal-blue);
            font-size: 32px;
            margin-bottom: 8px;
        }
        
        .dark-mode .stat-card h3 {
            color: var(--royal-blue-light);
        }
        
        .stat-card p {
            color: var(--text-light-secondary);
            font-size: 13px;
        }
        
        .dark-mode .stat-card p {
            color: var(--text-dark-secondary);
        }
        
        .card {
            background: var(--bg-light);
            border-radius: 16px;
            padding: 24px;
            margin-bottom: 16px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.05);
        }
        
        .dark-mode .card {
            background: var(--bg-dark-secondary);
        }
        
        .card h2 {
            font-size: 20px;
            margin-bottom: 20px;
            color: var(--text-light);
        }
        
        .dark-mode .card h2 {
            color: var(--text-dark);
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        label {
            display: block;
            margin-bottom: 8px;
            color: var(--text-light);
            font-weight: 500;
            font-size: 14px;
        }
        
        .dark-mode label {
            color: var(--text-dark);
        }
        
        input, textarea, select {
            width: 100%;
            padding: 12px 16px;
            border: 2px solid var(--border-light);
            border-radius: 12px;
            font-size: 14px;
            font-family: inherit;
            transition: all 0.3s;
            background: var(--bg-light);
            color: var(--text-light);
        }
        
        .dark-mode input, .dark-mode textarea, .dark-mode select {
            background: var(--bg-dark);
            border-color: var(--border-dark);
            color: var(--text-dark);
        }
        
        input:focus, textarea:focus, select:focus {
            outline: none;
            border-color: var(--royal-blue);
            box-shadow: 0 0 0 3px rgba(65, 105, 225, 0.1);
        }
        
        textarea {
            min-height: 100px;
            resize: vertical;
        }
        
        button {
            padding: 12px 24px;
            background: var(--royal-blue);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 15px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s;
        }
        
        button:hover {
            background: var(--royal-blue-dark);
            transform: translateY(-2px);
        }
        
        .post-card, .event-card, .message-card {
            background: var(--bg-light-secondary);
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 16px;
            border-left: 4px solid var(--royal-blue);
        }
        
        .dark-mode .post-card, .dark-mode .event-card, .dark-mode .message-card {
            background: var(--bg-dark);
        }
        
        .post-card h3, .event-card h3 {
            color: var(--text-light);
            margin-bottom: 12px;
            font-size: 18px;
        }
        
        .dark-mode .post-card h3, .dark-mode .event-card h3 {
            color: var(--text-dark);
        }
        
        .post-card p, .event-card p, .message-card p {
            color: var(--text-light-secondary);
            line-height: 1.6;
            margin-bottom: 12px;
        }
        
        .dark-mode .post-card p, .dark-mode .event-card p, .dark-mode .message-card p {
            color: var(--text-dark-secondary);
        }
        
        .meta {
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            font-size: 13px;
            color: var(--text-light-secondary);
            margin-top: 12px;
        }
        
        .dark-mode .meta {
            color: var(--text-dark-secondary);
        }
        
        .delete-btn {
            background: #dc3545;
            padding: 8px 16px;
            font-size: 13px;
            margin-top: 12px;
        }
        
        .delete-btn:hover {
            background: #c82333;
        }
        
        .edit-btn {
            background: #ffc107;
            padding: 8px 16px;
            font-size: 13px;
            margin-top: 12px;
            margin-left: 8px;
        }
        
        .edit-btn:hover {
            background: #e0a800;
        }
        
        .empty-state {
            text-align: center;
            padding: 60px 20px;
            color: var(--text-light-secondary);
        }
        
        .dark-mode .empty-state {
            color: var(--text-dark-secondary);
        }
        
        .committee-item {
            background: var(--bg-light-secondary);
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 16px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        
        .dark-mode .committee-item {
            background: var(--bg-dark);
        }
        
        .committee-info h3 {
            color: var(--text-light);
            margin-bottom: 8px;
        }
        
        .dark-mode .committee-info h3 {
            color: var(--text-dark);
        }
        
        .committee-info p {
            color: var(--text-light-secondary);
            font-size: 14px;
        }
        
        .dark-mode .committee-info p {
            color: var(--text-dark-secondary);
        }
        
        .committee-actions {
            display: flex;
            gap: 8px;
        }
        
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 1000;
            align-items: center;
            justify-content: center;
        }
        
        .modal.active {
            display: flex;
        }
        
        .modal-content {
            background: var(--bg-light);
            padding: 32px;
            border-radius: 20px;
            max-width: 500px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
        }
        
        .dark-mode .modal-content {
            background: var(--bg-dark-secondary);
        }
        
        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 24px;
        }
        
        .modal-header h2 {
            font-size: 24px;
            color: var(--text-light);
        }
        
        .dark-mode .modal-header h2 {
            color: var(--text-dark);
        }
        
        .close-modal {
            background: transparent;
            font-size: 28px;
            cursor: pointer;
            border: none;
            color: var(--text-light-secondary);
            padding: 0;
            width: 32px;
            height: 32px;
        }
        
        .dark-mode .close-modal {
            color: var(--text-dark-secondary);
        }
    </style>
</head>
<body class="light-mode">
    <div class="navbar">
        <h1>🎓 SpitHub</h1>
        <div class="right">
            <span class="user-badge">{{ current_user.name }} ({{ current_user.user_type.replace('_', ' ').title() }})</span>
            <div class="theme-toggle-nav" onclick="toggleTheme()"></div>
            <a href="{{ url_for('logout') }}" class="logout-btn">Logout</a>
        </div>
    </div>
    
    <div class="tab-nav">
        <div class="tab-nav-item active" onclick="switchTab('home')">🏠 Home</div>
        <div class="tab-nav-item" onclick="switchTab('posts')">📰 Posts</div>
        <div class="tab-nav-item" onclick="switchTab('events')">🎉 Events</div>
        <div class="tab-nav-item" onclick="switchTab('messages')">💬 Messages</div>
        {% if current_user.user_type == 'admin' %}
        <div class="tab-nav-item" onclick="switchTab('committees')">🏛️ Committees</div>
        {% endif %}
        {% if current_user.user_type in ['committee_head', 'admin'] %}
        <div class="tab-nav-item" onclick="switchTab('create')">➕ Create</div>
        {% endif %}
    </div>
    
    <div class="container">
        {% with messages = get_flashed_messages(with_categories=true) %}
            {% if messages %}
                {% for category, message in messages %}
                    <div class="alert alert-{{ category }}">{{ message }}</div>
                {% endfor %}
            {% endif %}
        {% endwith %}
        
        <!-- Home Tab -->
        <div id="home-tab" class="tab-content active">
            <div class="stats-grid">
                <div class="stat-card">
                    <h3>{{ posts|length }}</h3>
                    <p>Total Posts</p>
                </div>
                <div class="stat-card">
                    <h3>{{ committees|length }}</h3>
                    <p>Committees</p>
                </div>
                <div class="stat-card">
                    <h3>{{ events|length }}</h3>
                    <p>Upcoming Events</p>
                </div>
            </div>
            
            <div class="card">
                <h2>📰 Recent Posts</h2>
                {% if posts[:3] %}
                    {% for post in posts[:3] %}
                    <div class="post-card">
                        <h3>{{ post.title }}</h3>
                        <p>{{ post.content[:150] }}{% if post.content|length > 150 %}...{% endif %}</p>
                        <div class="meta">
                            <span>👤 {{ post.author.name }}</span>
                            <span>🏛️ {{ post.committee.name }}</span>
                            <span>🕒 {{ post.timestamp.strftime('%Y-%m-%d %H:%M') }}</span>
                        </div>
                    </div>
                    {% endfor %}
                {% else %}
                    <div class="empty-state">
                        <p>No posts yet. Be the first to create one!</p>
                    </div>
                {% endif %}
            </div>
        </div>
        
        <!-- Posts Tab -->
        <div id="posts-tab" class="tab-content">
            {% if posts %}
                {% for post in posts %}
                <div class="post-card">
                    <h3>{{ post.title }}</h3>
                    <p>{{ post.content }}</p>
                    <div class="meta">
                        <span>👤 {{ post.author.name }}</span>
                        <span>🏛️ {{ post.committee.name }}</span>
                        <span>🕒 {{ post.timestamp.strftime('%Y-%m-%d %H:%M') }}</span>
                    </div>
                    {% if current_user.user_type == 'admin' %}
                    <form method="POST" action="{{ url_for('dashboard') }}" style="display: inline;">
                        <input type="hidden" name="action" value="delete_post">
                        <input type="hidden" name="post_id" value="{{ post.post_id }}">
                        <button type="submit" class="delete-btn">Delete</button>
                    </form>
                    {% endif %}
                </div>
                {% endfor %}
            {% else %}
                <div class="empty-state">
                    <p>No posts yet. Be the first to create one!</p>
                </div>
            {% endif %}
        </div>
        
        <!-- Events Tab -->
        <div id="events-tab" class="tab-content">
            {% if events %}
                {% for event in events %}
                <div class="event-card">
                    <h3>{{ event.name }}</h3>
                    <p>{{ event.description }}</p>
                    <div class="meta">
                        <span>📍 {{ event.location }}</span>
                        <span>📅 {{ event.date.strftime('%Y-%m-%d %H:%M') }}</span>
                        <span>🏛️ {{ event.committee.name }}</span>
                        <span>👤 {{ event.author.name }}</span>
                    </div>
                    {% if current_user.user_type == 'admin' %}
                    <form method="POST" action="{{ url_for('dashboard') }}" style="display: inline;">
                        <input type="hidden" name="action" value="delete_event">
                        <input type="hidden" name="event_id" value="{{ event.event_id }}">
                        <button type="submit" class="delete-btn">Delete</button>
                    </form>
                    {% endif %}
                </div>
                {% endfor %}
            {% else %}
                <div class="empty-state">
                    <p>No upcoming events.</p>
                </div>
            {% endif %}
        </div>
        
        <!-- Messages Tab -->
        <div id="messages-tab" class="tab-content">
            <div class="card">
                <h2>💬 Post Message to Committee Board</h2>
                <form method="POST" action="{{ url_for('dashboard') }}">
                    <input type="hidden" name="action" value="post_message">
                    <div class="form-group">
                        <label>Committee</label>
                        <select name="committee_id" required>
                            <option value="">Select a committee</option>
                            {% for committee in committees %}
                            <option value="{{ committee.committee_id }}">{{ committee.name }}</option>
                            {% endfor %}
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Message</label>
                        <textarea name="content" required placeholder="Write your message..."></textarea>
                    </div>
                    <button type="submit">Send Message</button>
                </form>
            </div>
            
            {% if messages %}
                {% for message in messages %}
                <div class="message-card">
                    <p>{{ message.content }}</p>
                    <div class="meta">
                        <span>👤 {{ message.author.name }}</span>
                        <span>🏛️ {{ message.committee.name }}</span>
                        <span>🕒 {{ message.timestamp.strftime('%Y-%m-%d %H:%M') }}</span>
                    </div>
                </div>
                {% endfor %}
            {% else %}
                <div class="empty-state">
                    <p>No messages yet.</p>
                </div>
            {% endif %}
        </div>
        
        <!-- Committees Tab (Admin Only) -->
        {% if current_user.user_type == 'admin' %}
        <div id="committees-tab" class="tab-content">
            <div class="card">
                <h2>➕ Add New Committee</h2>
                <form method="POST" action="{{ url_for('dashboard') }}">
                    <input type="hidden" name="action" value="add_committee">
                    <div class="form-group">
                        <label>Committee Name</label>
                        <input type="text" name="name" required placeholder="Enter committee name">
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea name="description" required placeholder="Describe the committee..."></textarea>
                    </div>
                    <button type="submit">Add Committee</button>
                </form>
            </div>
            
            <div class="card">
                <h2>🏛️ All Committees</h2>
                {% for committee in committees %}
                <div class="committee-item">
                    <div class="committee-info">
                        <h3>{{ committee.name }}</h3>
                        <p>{{ committee.description }}</p>
                    </div>
                    <div class="committee-actions">
                        <button class="edit-btn" onclick="editCommittee({{ committee.committee_id }}, '{{ committee.name }}', '{{ committee.description }}')">Edit</button>
                        <form method="POST" action="{{ url_for('dashboard') }}" style="display: inline;">
                            <input type="hidden" name="action" value="delete_committee">
                            <input type="hidden" name="committee_id" value="{{ committee.committee_id }}">
                            <button type="submit" class="delete-btn">Delete</button>
                        </form>
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}
        
        <!-- Create Tab (Committee Heads & Admin) -->
        {% if current_user.user_type in ['committee_head', 'admin'] %}
        <div id="create-tab" class="tab-content">
            <div class="card">
                <h2>📝 Create New Post</h2>
                <form method="POST" action="{{ url_for('dashboard') }}">
                    <input type="hidden" name="action" value="create_post">
                    <div class="form-group">
                        <label>Title</label>
                        <input type="text" name="title" required placeholder="Enter post title">
                    </div>
                    <div class="form-group">
                        <label>Content</label>
                        <textarea name="content" required placeholder="Write your post content here..."></textarea>
                    </div>
                    <div class="form-group">
                        <label>Committee</label>
                        <select name="committee_id" required>
                            <option value="">Select a committee</option>
                            {% for committee in committees %}
                            <option value="{{ committee.committee_id }}">{{ committee.name }}</option>
                            {% endfor %}
                        </select>
                    </div>
                    <button type="submit">Publish Post</button>
                </form>
            </div>
            
            <div class="card">
                <h2>📅 Create New Event</h2>
                <form method="POST" action="{{ url_for('dashboard') }}">
                    <input type="hidden" name="action" value="create_event">
                    <div class="form-group">
                        <label>Event Name</label>
                        <input type="text" name="name" required placeholder="Enter event name">
                    </div>
                    <div class="form-group">
                        <label>Date & Time</label>
                        <input type="datetime-local" name="date" required>
                    </div>
                    <div class="form-group">
                        <label>Location</label>
                        <input type="text" name="location" required placeholder="Enter event location">
                    </div>
                    <div class="form-group">
                        <label>Description</label>
                        <textarea name="description" required placeholder="Event details..."></textarea>
                    </div>
                    <div class="form-group">
                        <label>Committee</label>
                        <select name="committee_id" required>
                            <option value="">Select a committee</option>
                            {% for committee in committees %}
                            <option value="{{ committee.committee_id }}">{{ committee.name }}</option>
                            {% endfor %}
                        </select>
                    </div>
                    <button type="submit">Create Event</button>
                </form>
            </div>
        </div>
        {% endif %}
    </div>
    
    <!-- Edit Committee Modal -->
    <div id="editModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h2>Edit Committee</h2>
                <button class="close-modal" onclick="closeEditModal()">×</button>
            </div>
            <form method="POST" action="{{ url_for('dashboard') }}">
                <input type="hidden" name="action" value="edit_committee">
                <input type="hidden" id="edit_committee_id" name="committee_id">
                <div class="form-group">
                    <label>Committee Name</label>
                    <input type="text" id="edit_name" name="name" required>
                </div>
                <div class="form-group">
                    <label>Description</label>
                    <textarea id="edit_description" name="description" required></textarea>
                </div>
                <button type="submit">Update Committee</button>
            </form>
        </div>
    </div>
    
    <script>
        function switchTab(tabName) {
            document.querySelectorAll('.tab-nav-item').forEach(item => item.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
            
            event.target.classList.add('active');
            document.getElementById(tabName + '-tab').classList.add('active');
        }
        
        function toggleTheme() {
            document.body.classList.toggle('dark-mode');
            document.body.classList.toggle('light-mode');
            localStorage.setItem('theme', document.body.classList.contains('dark-mode') ? 'dark' : 'light');
        }
        
        function editCommittee(id, name, description) {
            document.getElementById('edit_committee_id').value = id;
            document.getElementById('edit_name').value = name;
            document.getElementById('edit_description').value = description;
            document.getElementById('editModal').classList.add('active');
        }
        
        function closeEditModal() {
            document.getElementById('editModal').classList.remove('active');
        }
        
        // Load saved theme
        if (localStorage.getItem('theme') === 'dark') {
            document.body.classList.remove('light-mode');
            document.body.classList.add('dark-mode');
        }
        
        // Close modal on outside click
        document.getElementById('editModal').addEventListener('click', function(e) {
            if (e.target === this) {
                closeEditModal();
            }
        });
    </script>
</body>
</html>
"""

# ==================== ROUTES ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.user_id
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid email or password', 'error')
    
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/register', methods=['POST'])
def register():
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('password')
    user_type = request.form.get('user_type')
    
    if User.query.filter_by(email=email).first():
        flash('Email already registered', 'error')
        return redirect(url_for('login'))
    
    if len(password) < 6:
        flash('Password must be at least 6 characters', 'error')
        return redirect(url_for('login'))
    
    new_user = User(
        name=name,
        email=email,
        password=generate_password_hash(password),
        user_type=user_type
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    flash('Registration successful! Please login.', 'success')
    return redirect(url_for('login'))

@app.route('/', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    current_user = User.query.get(session['user_id'])
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'create_post' and current_user.user_type in ['committee_head', 'admin']:
            title = request.form.get('title')
            content = request.form.get('content')
            committee_id = request.form.get('committee_id')
            
            if title and content and committee_id:
                new_post = Post(
                    title=title,
                    content=content,
                    author_id=current_user.user_id,
                    committee_id=committee_id
                )
                db.session.add(new_post)
                db.session.commit()
                flash('Post published successfully!', 'success')
            else:
                flash('Please fill all fields', 'error')
        
        elif action == 'create_event' and current_user.user_type in ['committee_head', 'admin']:
            name = request.form.get('name')
            date_str = request.form.get('date')
            location = request.form.get('location')
            description = request.form.get('description')
            committee_id = request.form.get('committee_id')
            
            if name and date_str and location and committee_id:
                event_date = datetime.strptime(date_str, '%Y-%m-%dT%H:%M')
                new_event = Event(
                    name=name,
                    date=event_date,
                    location=location,
                    description=description,
                    author_id=current_user.user_id,
                    committee_id=committee_id
                )
                db.session.add(new_event)
                db.session.commit()
                flash('Event created successfully!', 'success')
            else:
                flash('Please fill all fields', 'error')
        
        elif action == 'post_message':
            content = request.form.get('content')
            committee_id = request.form.get('committee_id')
            
            if content and committee_id:
                new_message = Message(
                    content=content,
                    author_id=current_user.user_id,
                    committee_id=committee_id
                )
                db.session.add(new_message)
                db.session.commit()
                flash('Message posted successfully!', 'success')
            else:
                flash('Please fill all fields', 'error')
        
        elif action == 'delete_post' and current_user.user_type == 'admin':
            post_id = request.form.get('post_id')
            post = Post.query.get(post_id)
            if post:
                db.session.delete(post)
                db.session.commit()
                flash('Post deleted successfully!', 'success')
        
        elif action == 'delete_event' and current_user.user_type == 'admin':
            event_id = request.form.get('event_id')
            event = Event.query.get(event_id)
            if event:
                db.session.delete(event)
                db.session.commit()
                flash('Event deleted successfully!', 'success')
        
        elif action == 'add_committee' and current_user.user_type == 'admin':
            name = request.form.get('name')
            description = request.form.get('description')
            
            if name and description:
                new_committee = Committee(name=name, description=description)
                db.session.add(new_committee)
                db.session.commit()
                flash('Committee added successfully!', 'success')
            else:
                flash('Please fill all fields', 'error')
        
        elif action == 'edit_committee' and current_user.user_type == 'admin':
            committee_id = request.form.get('committee_id')
            name = request.form.get('name')
            description = request.form.get('description')
            
            committee = Committee.query.get(committee_id)
            if committee:
                committee.name = name
                committee.description = description
                db.session.commit()
                flash('Committee updated successfully!', 'success')
        
        elif action == 'delete_committee' and current_user.user_type == 'admin':
            committee_id = request.form.get('committee_id')
            committee = Committee.query.get(committee_id)
            if committee:
                db.session.delete(committee)
                db.session.commit()
                flash('Committee deleted successfully!', 'success')
        
        return redirect(url_for('dashboard'))
    
    posts = Post.query.order_by(Post.timestamp.desc()).all()
    events = Event.query.order_by(Event.date.asc()).all()
    messages = Message.query.order_by(Message.timestamp.desc()).all()
    committees = Committee.query.all()
    
    return render_template_string(
        MAIN_TEMPLATE,
        current_user=current_user,
        posts=posts,
        events=events,
        messages=messages,
        committees=committees
    )

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully!', 'success')
    return redirect(url_for('login'))

# ==================== INITIALIZE DATABASE ====================

def init_db():
    with app.app_context():
        db.create_all()
        
        if Committee.query.count() == 0:
            committees_data = [
                {'name': 'Technical Committee', 'description': 'Manages all technical events and workshops'},
                {'name': 'Cultural Committee', 'description': 'Organizes cultural events and festivals'},
                {'name': 'Sports Committee', 'description': 'Coordinates sports activities and tournaments'},
                {'name': 'Literary Committee', 'description': 'Handles literary events and publications'}
            ]
            
            for comm_data in committees_data:
                committee = Committee(**comm_data)
                db.session.add(committee)
            
            db.session.commit()
            print("✅ Database initialized with dummy committees!")
        
        if not User.query.filter_by(email='admin@spithub.com').first():
            admin = User(
                name='Admin User',
                email='admin@spithub.com',
                password=generate_password_hash('admin123'),
                user_type='admin'
            )
            db.session.add(admin)
            db.session.commit()
            print("✅ Admin user created (email: admin@spithub.com, password: admin123)")
        
        if not User.query.filter_by(email='head@spithub.com').first():
            head = User(
                name='Committee Head',
                email='head@spithub.com',
                password=generate_password_hash('head123'),
                user_type='committee_head'
            )
            db.session.add(head)
            
            tech_committee = Committee.query.filter_by(name='Technical Committee').first()
            if tech_committee:
                tech_committee.head_id = head.user_id
            
            db.session.commit()
            print("✅ Committee Head user created (email: head@spithub.com, password: head123)")
        
        if not User.query.filter_by(email='student@spithub.com').first():
            student = User(
                name='Sample Student',
                email='student@spithub.com',
                password=generate_password_hash('student123'),
                user_type='student'
            )
            db.session.add(student)
            db.session.commit()
            print("✅ Student user created (email: student@spithub.com, password: student123)")
        
        print("\n" + "="*60)
        print("🎓 SpitHub is ready!")
        print("="*60)
        print("\n📝 Test Accounts:")
        print("   Admin:          admin@spithub.com / admin123")
        print("   Committee Head: head@spithub.com / head123")
        print("   Student:        student@spithub.com / student123")
        print("\n" + "="*60 + "\n")

# ==================== RUN APPLICATION ====================

# ==================== RUN APPLICATION ====================

def create_tables():
    """Create database tables and initialize data"""
    with app.app_context():
        db.create_all()
        
        # Add default committees if none exist
        if Committee.query.count() == 0:
            committees_data = [
                {'name': 'Technical Committee', 'description': 'Manages all technical events and workshops'},
                {'name': 'Cultural Committee', 'description': 'Organizes cultural events and festivals'},
                {'name': 'Sports Committee', 'description': 'Coordinates sports activities and tournaments'},
                {'name': 'Literary Committee', 'description': 'Handles literary events and publications'}
            ]
            
            for comm_data in committees_data:
                committee = Committee(**comm_data)
                db.session.add(committee)
            
            db.session.commit()
        
        # Add default admin user if none exists
        if not User.query.filter_by(email='admin@spithub.com').first():
            admin = User(
                name='Admin User',
                email='admin@spithub.com',
                password=generate_password_hash('admin123'),
                user_type='admin'
            )
            db.session.add(admin)
            db.session.commit()

# Create tables when app starts
create_tables()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)