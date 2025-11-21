
ProjectTeam - minimal Django starter for a construction project dashboard
-----------------------------------------------------------------------

Included:
- Django project `projectteam` with app `core`
- Models: CompanySetting, Project, Notification, ReportRequest
- Views: dashboard, request_demo, generate_report (CSV), notifications API
- Templates and static assets (CSS + JS)
- Admin registrations for managing content and uploading a background image/video via CompanySetting

Setup (local):
1. Create a virtualenv and install requirements: `pip install -r requirements.txt`
2. Run migrations: `python manage.py migrate`
3. Create a superuser: `python manage.py createsuperuser`
4. Run the development server: `python manage.py runserver`
5. Open the admin at /admin and create a CompanySetting (upload logo and a background image or video file).
6. Add some Projects and Notifications via admin so the dashboard shows data.
7. Generate reports at /generate-report/ (from the dashboard form).

Notes and caveats:
- The report generator returns a CSV of Project entries filtered by date/status.
- Background media is served from MEDIA_ROOT. If you upload a bright image, consider editing contrast or upload a darker overlay image — the CSS adds a semi-opaque overlay so text remains legible.
- This is a starter scaffold; adjust styles, add authentication, and production settings (SECRET_KEY, DEBUG=False, allowed hosts) before deploying.
"# construction-management-system-cms-" 
