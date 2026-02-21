import os
from flask import Flask, render_template, request, redirect, url_for, flash, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

base_dir = os.path.abspath(os.path.dirname(__file__))
template_dir = os.path.join(base_dir, '..', 'templates')

app = Flask(__name__, template_folder=template_dir)
app.config['SECRET_KEY'] = 'cloudbox_ultra_secret_99'

# Yo'llarni sozlash
if os.environ.get('VERCEL'):
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////tmp/users.db'
    app.config['UPLOAD_FOLDER'] = '/tmp'
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(base_dir, 'users.db')
    app.config['UPLOAD_FOLDER'] = os.path.join(base_dir, '..', 'uploads')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash("Login yoki parol xato!")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            flash("Bu login band!")
        else:
            new_user = User(username=request.form['username'], 
                            password=generate_password_hash(request.form['password']))
            db.session.add(new_user)
            db.session.commit()
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    category = request.args.get('category', 'all')
    ext_map = {
        'images': ['.jpg', '.jpeg', '.png', '.gif', '.webp'],
        'office': ['.pdf', '.doc', '.docx', '.txt', '.xls', '.xlsx'],
        'zip': ['.zip', '.rar', '.7z']
    }
    
    user_files = []
    prefix = f"{current_user.id}_"
    
    if os.path.exists(app.config['UPLOAD_FOLDER']):
        for f in os.listdir(app.config['UPLOAD_FOLDER']):
            if f.startswith(prefix):
                ext = os.path.splitext(f)[1].lower()
                show = False
                
                # Filtrlash mantiqi
                if category == 'all': show = True
                elif category in ext_map and ext in ext_map[category]: show = True
                
                if show:
                    # Ikonka tanlash
                    icon = "bi-file-earmark"
                    if ext in ext_map['images']: icon = "bi-file-earmark-image"
                    elif ext in ext_map['office']: icon = "bi-file-earmark-text"
                    elif ext in ext_map['zip']: icon = "bi-file-earmark-zip"
                    
                    user_files.append({
                        "full_name": f, 
                        "short_name": f.replace(prefix, "", 1),
                        "ext": ext,
                        "icon": icon
                    })
                    
    return render_template('dashboard.html', files=user_files, category=category)

@app.route('/upload', methods=['POST'])
@login_required
def upload():
    file = request.files.get('file')
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], f"{current_user.id}_{filename}"))
    return redirect(url_for('dashboard'))

@app.route('/view/<filename>')
@login_required
def view_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)