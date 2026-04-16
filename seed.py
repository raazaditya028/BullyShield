from app import app
from models import db, User, Incident, Comment, Resource, Activity
from datetime import datetime, timedelta
import random

with app.app_context():
    db.drop_all()
    db.create_all()

    # Users
    users = [
        User(username='admin', full_name='Admin User', email='admin@school.edu', role='admin'),
        User(username='jsmith', full_name='Jane Smith', email='jsmith@school.edu', role='counselor'),
        User(username='mwilson', full_name='Mark Wilson', email='mwilson@school.edu', role='teacher'),
        User(username='ljones', full_name='Laura Jones', email='ljones@school.edu', role='counselor'),
        User(username='rbrown', full_name='Robert Brown', email='rbrown@school.edu', role='teacher'),
        User(username='agreen', full_name='Alice Green', email='agreen@school.edu', role='student'),
        User(username='tjohnson', full_name='Tom Johnson', email='tjohnson@school.edu', role='student'),
        User(username='sdavis', full_name='Sarah Davis', email='sdavis@school.edu', role='admin'),
    ]
    for u in users:
        db.session.add(u)
    db.session.commit()

    # Incidents
    incidents_data = [
        ('Repeated name-calling in corridor', 'A student has been subjected to repeated name-calling and verbal insults in the main corridor during break times.', 'verbal', 'high', 'open', 'Main Corridor', True),
        ('Social media harassment campaign', 'Multiple students are coordinating online harassment targeting one student across several platforms.', 'cyberbullying', 'critical', 'under_review', 'Online', False),
        ('Physical intimidation in PE class', 'A group of students have been physically intimidating a peer during PE lessons.', 'physical', 'high', 'open', 'PE Hall', False),
        ('Exclusion from lunch group', 'A student is being deliberately excluded from their usual friend group at lunch.', 'social', 'medium', 'resolved', 'Cafeteria', True),
        ('Threatening messages on WhatsApp', 'Student received threatening messages from unknown numbers believed to be classmates.', 'cyberbullying', 'critical', 'under_review', 'Online', True),
        ('Racist comments in classroom', 'A student made repeated racist comments directed at another student during class.', 'discriminatory', 'critical', 'open', 'Classroom 4B', False),
        ('Lunch money extortion', 'Older students pressuring a younger student to hand over lunch money daily.', 'physical', 'high', 'resolved', 'Cafeteria', True),
        ('Rumour spreading about student', 'False rumours are being spread about a student affecting their reputation.', 'social', 'medium', 'open', 'School-wide', True),
        ('Mocking disability in art class', 'A student is being mocked for their learning disability during art sessions.', 'discriminatory', 'high', 'under_review', 'Art Room', False),
        ('Isolation tactics by friend group', 'A friend group is using exclusion tactics and silent treatment against a former member.', 'social', 'medium', 'resolved', 'Multiple locations', True),
        ('Vandalism of belongings', 'A student had their bag and books deliberately damaged on multiple occasions.', 'physical', 'medium', 'open', 'Locker Area', True),
        ('Homophobic slurs on social media', 'Homophobic slurs directed at a student were posted on a shared class group chat.', 'cyberbullying', 'critical', 'under_review', 'Online', True),
    ]

    all_users = User.query.all()
    for i, (title, desc, itype, severity, status, location, anon) in enumerate(incidents_data):
        inc = Incident(
            title=title,
            description=desc,
            incident_type=itype,
            severity=severity,
            status=status,
            location=location,
            is_anonymous=anon,
            reported_by='' if anon else all_users[i % len(all_users)].full_name,
            assigned_to=all_users[1].id if status == 'under_review' else None,
            created_at=datetime.utcnow() - timedelta(days=random.randint(1, 60))
        )
        db.session.add(inc)
    db.session.commit()

    # Resources
    resources_data = [
        ('Childline', 'Free confidential helpline for children and young people.', 'helpline', '0800 1111', 'https://www.childline.org.uk', True),
        ('National Bullying Helpline', 'Advice and support for victims of bullying.', 'helpline', '0300 323 0169', 'https://www.nationalbullyinghelpline.co.uk', True),
        ('Samaritans', '24/7 emotional support helpline.', 'helpline', '116 123', 'https://www.samaritans.org', True),
        ('NSPCC', 'Child protection charity with advice on bullying.', 'helpline', '0808 800 5000', 'https://www.nspcc.org.uk', True),
        ('Anti-Bullying Alliance', 'Resources and training on preventing bullying.', 'guide', None, 'https://www.anti-bullyingalliance.org.uk', False),
        ('Kidscape', 'Charity helping children affected by bullying.', 'guide', '020 7730 3300', 'https://www.kidscape.org.uk', False),
        ('Young Minds', 'Mental health support for young people.', 'mental_health', None, 'https://www.youngminds.org.uk', False),
        ('Beat Bullying', 'Online resources and peer support programs.', 'guide', None, 'https://www.beatbullying.org', False),
        ('School counselling service', 'In-school counselling available Monday to Friday.', 'counselling', 'ext. 204', None, False),
        ('CEOP - Cyberbullying', 'Report online abuse and get safety advice.', 'guide', None, 'https://www.ceop.police.uk', False),
        ('Headspace', 'Mindfulness and mental health app for students.', 'mental_health', None, 'https://www.headspace.com', False),
        ('Crisis Text Line', 'Text HOME to 85258 for free crisis support.', 'helpline', '85258', 'https://www.crisistextline.uk', True),
    ]

    for title, desc, cat, contact, url, is_emerg in resources_data:
        r = Resource(title=title, description=desc, category=cat, contact=contact, url=url, is_emergency=is_emerg)
        db.session.add(r)
    db.session.commit()

    # Activity
    activities = [
        Activity(type='incident_reported', description='New critical incident reported: Social media harassment campaign'),
        Activity(type='status_changed', description='Incident #4 marked as resolved'),
        Activity(type='comment_added', description='Counselor added note to incident #2'),
        Activity(type='incident_reported', description='New incident reported anonymously'),
        Activity(type='status_changed', description='Incident #7 marked as under review'),
        Activity(type='user_created', description='New staff member account created'),
        Activity(type='comment_added', description='Follow-up comment added to incident #9'),
        Activity(type='status_changed', description='Incident #10 closed after resolution'),
        Activity(type='incident_reported', description='New high severity incident reported'),
        Activity(type='comment_added', description='Admin reviewed and commented on incident #5'),
    ]
    for a in activities:
        db.session.add(a)
    db.session.commit()

    print("Database seeded successfully!")
    print(f"  Users: {User.query.count()}")
    print(f"  Incidents: {Incident.query.count()}")
    print(f"  Resources: {Resource.query.count()}")
    print(f"  Activities: {Activity.query.count()}")
