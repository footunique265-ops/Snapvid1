from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, timezone
from flask_login import UserMixin # Add this import
# Initialize the SQLAlchemy object
db = SQLAlchemy()


class User(db.Model, UserMixin): # Add UserMixin here
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False) # New field for hashed password
    is_pro = db.Column(db.Boolean, default=False)
    # ... rest of your fields ...

    def __repr__(self):
        return f'<User {self.email}>'

class Testimonial(db.Model):
    __tablename__ = 'testimonials'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    title = db.Column(db.String(100), nullable=False) # e.g., "Content Creator"
    initials = db.Column(db.String(3), nullable=False) # e.g., "SM" for Sarah Miller
    rating = db.Column(db.Integer, default=5) # 1 to 5 stars
    content = db.Column(db.Text, nullable=False)
    is_published = db.Column(db.Boolean, default=True) # Lets you hide reviews if needed
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Testimonial {self.name}>'

class BlogPost(db.Model):
    __tablename__ = 'blog_posts'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category = db.Column(db.String(50), nullable=False) # e.g., "Tutorial", "Security"
    excerpt = db.Column(db.String(300), nullable=False)
    content = db.Column(db.Text, nullable=False)
    read_time = db.Column(db.String(20), nullable=False) # e.g., "5 min read"
    icon = db.Column(db.String(10), default="🎥") # Emoji for the thumbnail
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<BlogPost {self.title}>'

class Subscriber(db.Model):
    __tablename__ = 'subscribers'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    subscribed_at = db.Column(db.DateTime, default=db.func.current_timestamp())