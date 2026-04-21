
### For Management App (`service_management/README.md`):

```markdown
# Sahayak Management Application

Admin dashboard and partner management platform.

## Features
- Admin dashboard with analytics
- User management (CRUD operations)
- Partner application processing
- Booking management and assignment
- Role-based access control
- Reports generation

## Tech Stack
- Django 6.0.3
- Python 3.13
- PostgreSQL
- HTML5, CSS3, JavaScript

## Installation

```bash
# Clone repository
git clone https://github.com/YOUR_USERNAME/sahayak-management-app.git
cd sahayak-management-app

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Run server
python manage.py runserver