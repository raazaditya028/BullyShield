from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'bs_users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    full_name = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(200), unique=True, nullable=False)
    role = db.Column(db.String(50), nullable=False, default='student')
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    incidents = db.relationship('Incident', foreign_keys='Incident.assigned_to', backref='assignee', lazy=True)
    comments = db.relationship('Comment', backref='author', lazy=True)

class Incident(db.Model):
    __tablename__ = 'bs_incidents'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text, nullable=False)
    incident_type = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.String(50), nullable=False, default='medium')
    status = db.Column(db.String(50), nullable=False, default='open')
    location = db.Column(db.String(200))
    reported_by = db.Column(db.String(200))
    is_anonymous = db.Column(db.Boolean, default=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('bs_users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    comments = db.relationship('Comment', backref='incident', lazy=True, cascade='all, delete-orphan')

class Comment(db.Model):
    __tablename__ = 'bs_comments'
    id = db.Column(db.Integer, primary_key=True)
    incident_id = db.Column(db.Integer, db.ForeignKey('bs_incidents.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('bs_users.id'), nullable=True)
    content = db.Column(db.Text, nullable=False)
    author_name = db.Column(db.String(200), default='Anonymous')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Resource(db.Model):
    __tablename__ = 'bs_resources'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100), nullable=False)
    contact = db.Column(db.String(200))
    url = db.Column(db.String(500))
    is_emergency = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Activity(db.Model):
    __tablename__ = 'bs_activity'
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    incident_id = db.Column(db.Integer, db.ForeignKey('bs_incidents.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('bs_users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
