======================================
  BullyShield - Python / Flask Version
  Anti-Bullying Safeguarding Platform
======================================

REQUIREMENTS
------------
- Python 3.9 or higher  →  https://www.python.org/downloads/
- PostgreSQL             →  https://www.postgresql.org/download/
- VS Code                →  https://code.visualstudio.com/

SETUP STEPS
-----------

1. EXTRACT AND OPEN
   - Extract this ZIP file
   - Open VS Code → File → Open Folder → select "BullyShield-Python"

2. CREATE VIRTUAL ENVIRONMENT
   Open the terminal in VS Code (Ctrl + `) and run:

   Windows:
     python -m venv venv
     venv\Scripts\activate

   Mac / Linux:
     python3 -m venv venv
     source venv/bin/activate

3. INSTALL DEPENDENCIES
     pip install -r requirements.txt

4. SET UP DATABASE
   - Open pgAdmin or psql and run:
       CREATE DATABASE bullyshield;
   - Rename .env.example to .env
   - Open .env and fill in your PostgreSQL username and password

5. SEED THE DATABASE (optional but recommended)
     python seed.py

6. RUN THE APP
     python app.py

7. OPEN IN BROWSER
     http://localhost:5000


PROJECT STRUCTURE
-----------------
  app.py              Main Flask application
  models.py           Database models
  seed.py             Seed database with sample data
  requirements.txt    Python dependencies
  .env                Environment variables (you create this)
  templates/          HTML pages
    base.html         Sidebar layout
    dashboard.html    Dashboard with charts
    incidents.html    Incidents list
    incident_detail.html  Incident management
    report.html       Anonymous report form
    analytics.html    Charts and trends
    users.html        User management
    resources.html    Emergency contacts
  static/
    css/style.css     Custom styles


FEATURES
--------
  - Dashboard with live stats and charts
  - Anonymous incident reporting
  - Case management with status tracking
  - Analytics (trends, severity, types)
  - Resource centre with emergency helplines
  - User management (admin/counselor/teacher/student)
