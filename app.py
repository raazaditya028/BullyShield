from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from models import db, User, Incident, Comment, Resource, Activity
from datetime import datetime, timedelta
from collections import defaultdict
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = "super-secret-key"

#  FIXED: Using SQLite (NO POSTGRES NEEDED)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bullyshield.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

with app.app_context():
    db.create_all()

# ─── Dashboard ───────────────────────────────────────────────────────────────
@app.route('/')
def dashboard():
    total_incidents = Incident.query.count()
    open_incidents = Incident.query.filter_by(status='open').count()
    resolved_incidents = Incident.query.filter_by(status='resolved').count()
    critical_incidents = Incident.query.filter_by(severity='critical').count()

    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    prev_total = Incident.query.filter(Incident.created_at < thirty_days_ago).count()
    recent_total = Incident.query.filter(Incident.created_at >= thirty_days_ago).count()

    # Monthly trend (last 6 months)
    monthly_data = []
    for i in range(5, -1, -1):
        start = datetime.utcnow() - timedelta(days=30 * (i + 1))
        end = datetime.utcnow() - timedelta(days=30 * i)
        count = Incident.query.filter(Incident.created_at >= start, Incident.created_at < end).count()
        month_label = (datetime.utcnow() - timedelta(days=30 * i)).strftime('%b %Y')
        monthly_data.append({'month': month_label, 'count': count})

    # Severity breakdown
    severity_counts = {}
    for sev in ['low', 'medium', 'high', 'critical']:
        severity_counts[sev] = Incident.query.filter_by(severity=sev).count()

    # Recent activity
    activities = Activity.query.order_by(Activity.created_at.desc()).limit(8).all()

    return render_template('dashboard.html',
        total_incidents=total_incidents,
        open_incidents=open_incidents,
        resolved_incidents=resolved_incidents,
        critical_incidents=critical_incidents,
        monthly_data=monthly_data,
        severity_counts=severity_counts,
        activities=activities
    )

# ─── Incidents List ──────────────────────────────────────────────────────────
@app.route('/incidents')
def incidents():
    query = Incident.query
    status_filter = request.args.get('status', '')
    severity_filter = request.args.get('severity', '')
    search = request.args.get('search', '')
    page = request.args.get('page', 1, type=int)

    if status_filter:
        query = query.filter_by(status=status_filter)
    if severity_filter:
        query = query.filter_by(severity=severity_filter)
    if search:
        query = query.filter(Incident.title.ilike(f'%{search}%') | Incident.description.ilike(f'%{search}%'))

    pagination = query.order_by(Incident.created_at.desc()).paginate(page=page, per_page=10, error_out=False)
    return render_template('incidents.html',
        incidents=pagination.items,
        pagination=pagination,
        status_filter=status_filter,
        severity_filter=severity_filter,
        search=search
    )

# ─── Report Incident ─────────────────────────────────────────────────────────
@app.route('/incidents/new', methods=['GET', 'POST'])
def report_incident():
    if request.method == 'POST':
        is_anon = request.form.get('is_anonymous') == 'on'
        incident = Incident(
            title=request.form['title'],
            description=request.form['description'],
            incident_type=request.form['incident_type'],
            severity=request.form['severity'],
            location=request.form.get('location', ''),
            reported_by='' if is_anon else request.form.get('reported_by', ''),
            is_anonymous=is_anon,
            status='open'
        )
        db.session.add(incident)
        db.session.flush()
        activity = Activity(
            type='incident_reported',
            description=f'New incident reported: {incident.title}',
            incident_id=incident.id
        )
        db.session.add(activity)
        db.session.commit()
        flash('Incident reported successfully.', 'success')
        return redirect(url_for('incidents'))
    return render_template('report.html')

# ─── Incident Detail ─────────────────────────────────────────────────────────
@app.route('/incidents/<int:incident_id>')
def incident_detail(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    comments = Comment.query.filter_by(incident_id=incident_id).order_by(Comment.created_at.asc()).all()
    users = User.query.filter_by(is_active=True).all()
    return render_template('incident_detail.html', incident=incident, comments=comments, users=users)

@app.route('/incidents/<int:incident_id>/status', methods=['POST'])
def update_status(incident_id):
    incident = Incident.query.get_or_404(incident_id)
    new_status = request.form.get('status')
    new_severity = request.form.get('severity')
    if new_status:
        incident.status = new_status
        activity = Activity(type='status_changed', description=f'Status changed to {new_status}', incident_id=incident_id)
        db.session.add(activity)
    if new_severity:
        incident.severity = new_severity
    incident.updated_at = datetime.utcnow()
    db.session.commit()
    flash('Incident updated successfully.', 'success')
    return redirect(url_for('incident_detail', incident_id=incident_id))

@app.route('/incidents/<int:incident_id>/comments', methods=['POST'])
def add_comment(incident_id):
    Incident.query.get_or_404(incident_id)
    content = request.form.get('content', '').strip()
    author = request.form.get('author_name', 'Staff Member').strip()
    if content:
        comment = Comment(incident_id=incident_id, content=content, author_name=author or 'Staff Member')
        activity = Activity(type='comment_added', description=f'Comment added by {author}', incident_id=incident_id)
        db.session.add(comment)
        db.session.add(activity)
        db.session.commit()
        flash('Comment added.', 'success')
    return redirect(url_for('incident_detail', incident_id=incident_id))

# ─── Users ───────────────────────────────────────────────────────────────────
@app.route('/users')
def users():
    role_filter = request.args.get('role', '')
    search = request.args.get('search', '')
    query = User.query
    if role_filter:
        query = query.filter_by(role=role_filter)
    if search:
        query = query.filter(User.full_name.ilike(f'%{search}%') | User.email.ilike(f'%{search}%'))
    all_users = query.order_by(User.created_at.desc()).all()
    return render_template('users.html', users=all_users, role_filter=role_filter, search=search)

# ─── Resources ───────────────────────────────────────────────────────────────
@app.route('/resources')
def resources():
    emergency = Resource.query.filter_by(is_emergency=True).all()
    support = Resource.query.filter_by(is_emergency=False).all()
    return render_template('resources.html', emergency_resources=emergency, support_resources=support)

# ─── Analytics ───────────────────────────────────────────────────────────────
@app.route('/analytics')
def analytics():
    monthly_data = []
    for i in range(5, -1, -1):
        start = datetime.utcnow() - timedelta(days=30 * (i + 1))
        end = datetime.utcnow() - timedelta(days=30 * i)
        count = Incident.query.filter(Incident.created_at >= start, Incident.created_at < end).count()
        month_label = (datetime.utcnow() - timedelta(days=30 * i)).strftime('%b %Y')
        monthly_data.append({'month': month_label, 'count': count})

    severity_counts = {sev: Incident.query.filter_by(severity=sev).count() for sev in ['low', 'medium', 'high', 'critical']}
    status_counts = {st: Incident.query.filter_by(status=st).count() for st in ['open', 'under_review', 'resolved', 'closed']}

    type_counts = {}
    for inc in Incident.query.all():
        type_counts[inc.incident_type] = type_counts.get(inc.incident_type, 0) + 1

    return render_template('analytics.html',
        monthly_data=monthly_data,
        severity_counts=severity_counts,
        status_counts=status_counts,
        type_counts=type_counts
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
