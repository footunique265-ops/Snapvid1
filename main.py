from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from downloader import get_media_info, download_video
from models import db, User, Testimonial, BlogPost, Subscriber
import os
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# 1. Initialize the Flask App FIRST
app = Flask(__name__)

# 2. Configuration
app.config['SECRET_KEY'] = 'dev-key-snapvid-2026' # Mandatory for Login sessions
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///snapvid.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 3. Initialize Plugins
db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)  # <--- THIS IS THE FIX
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 4. Database Setup
with app.app_context():
    db.create_all()

# --- ROUTES ---

@app.route('/')
def home():
    testimonials = Testimonial.query.filter_by(is_published=True).all()
    blog_posts = BlogPost.query.all()
    return render_template('index.html', testimonials=testimonials, blog_posts=blog_posts)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('admin'))
        else:
            return "Invalid email or password"
            
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('home'))

@app.route('/admin')
@login_required
def admin():
    posts = BlogPost.query.order_by(BlogPost.created_at.desc()).all()
    testimonials = Testimonial.query.order_by(Testimonial.created_at.desc()).all()
    users = User.query.all()
    subscribers = Subscriber.query.order_by(Subscriber.subscribed_at.desc()).all() # Add this line
    
    return render_template('admin.html', 
                           posts=posts, 
                           testimonials=testimonials, 
                           users=users, 
                           subscribers=subscribers) # Add subscribers here

@app.route('/admin/add_post', methods=['POST'])
@login_required
def add_post():
    new_post = BlogPost(
        title=request.form['title'],
        category=request.form['category'],
        excerpt=request.form['excerpt'],
        content=request.form['content'],
        read_time=request.form['read_time'],
        icon=request.form['icon']
    )
    db.session.add(new_post)
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/admin/add_testimonial', methods=['POST'])
@login_required
def add_testimonial():
    new_test = Testimonial(
        name=request.form['name'],
        title=request.form['title'],
        initials=request.form['initials'],
        rating=int(request.form['rating']),
        content=request.form['content']
    )
    db.session.add(new_test)
    db.session.commit()
    return redirect(url_for('admin'))

@app.route('/admin/delete/<string:type>/<int:id>')
@login_required
def delete_item(type, id):
    item = BlogPost.query.get(id) if type == 'post' else Testimonial.query.get(id)
    if item:
        db.session.delete(item)
        db.session.commit()
    return redirect(url_for('admin'))

@app.route('/info')
def info():
    video_url = request.args.get('url')
    if not video_url:
        return jsonify({"error": "No URL provided"}), 400
    data = get_media_info(video_url)
    return jsonify(data)

@app.route('/download')
def download():
    video_url = request.args.get('url')
    format_id = request.args.get('format_id')
    try:
        file_path = download_video(video_url, format_id)
        return send_file(file_path, as_attachment=True)
    except Exception as e:
        return str(e), 500

@app.route('/subscribe', methods=['POST'])
def subscribe():
    email = request.form.get('email')
    
    if email:
        # Check if the email is already in the database
        existing_sub = Subscriber.query.filter_by(email=email).first()
        
        # If it is not in the database, save it
        if not existing_sub:
            new_sub = Subscriber(email=email)
            db.session.add(new_sub)
            db.session.commit()
            
    # Send the user back to the home page after subscribing
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True, port=8888)