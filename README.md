# 🎉 Event Management API

The **Event Management API** is a backend system built with **Django** and **Django REST Framework** that allows users to create, manage, and RSVP to events.  
It provides a complete RESTful API to handle event data, participants, and profiles efficiently.

---

## 🚀 Features

- 👥 **User Authentication** (Register, Login)
- 🗓️ **Event Management** — Create, view, update, and delete events
- ✅ **RSVP System** — Users can mark attendance to events
- 👤 **User Profiles** — Automatically created using Django signals
- 🔐 **Role-based Access** (Only event creators can edit/delete their events)

---

## 🧩 Project Structure

```
Event_Management_System/
│
├── events/                   # Core app for events and RSVPs
│   ├── migrations/
│   ├── models.py             # Database models (Event, RSVP, UserProfile)
│   ├── views.py              # API views for events and RSVPs
│   ├── serializers.py        # Convert data between JSON <-> Model
│   ├── urls.py               # App-level URL routing
│   ├── signals.py            # Create UserProfile when a user is created
│   └── apps.py               # Connect signals on app startup
│
├── Event_Management_System/  # Project configuration folder
│   ├── settings.py           # Installed apps, middleware, database, etc.
│   ├── urls.py               # Project-level URL routing
│   └── wsgi.py / asgi.py
│
├── Pipfile                   # Dependency manager (Pipenv)
├── Pipfile.lock
└── manage.py                 # Django project entry point
```

---

## ⚙️ Local Setup Instructions

Follow these step-by-step commands to set up and run the project locally.

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/Kalicheti-Ajay/Event-Management-System.git
cd Event-Management-System
```

### 2️⃣ Create Virtual Environment with Pipenv

```bash
pip install pipenv
pipenv shell
pipenv install
```

> 📝 **Note:**  
> After cloning, **open your `Pipfile`** and update the Python version under `[requires]` section to match your local machine’s Python version.

Example:
```toml
[requires]
python_version = "3.12"
```

### 3️⃣ Activate the Virtual Environment

```bash
pipenv shell
```

You should now see something like:
```
(Event_Management_System-xxxxxx) C:\Development\Event_Management_System>
```

---

## ⚙️ Database Setup & Migrations

### 4️⃣ Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5️⃣ Create Superuser

```bash
python manage.py createsuperuser
```

---

## ▶️ Run the Development Server

### 6️⃣ Start the Server

```bash
python manage.py runserver
```

Then visit:
```
http://127.0.0.1:8000/
```

---

## 🌐 API Endpoints Overview

| Endpoint | Method | Description |
|-----------|---------|-------------|
| `/api/events/` | GET | List all events |
| `/api/events/<id>/` | GET | Retrieve a specific event |
| `/api/events/` | POST | Create new event |
| `/api/events/<id>/` | PUT/PATCH | Update existing event |
| `/api/events/<id>/` | DELETE | Delete event |
| `/api/rsvps/` | GET | List all RSVPs |
| `/api/rsvps/` | POST | RSVP to an event |
| `/api/users/register/` | POST | Register new user |
| `/api/users/login/` | POST | Login user |

Example base URL when running locally:
```
http://127.0.0.1:8000/api/events/
```

---

## 🧠 Signals & AppConfig Explained

### 🔔 `signals.py`
Django **signals** allow certain actions to trigger automatically after an event (like saving a model).

Here, we use a signal to automatically create a **UserProfile** whenever a new `User` is created.

```python
@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)
```

### 🧩 `apps.py`
Each Django app has a configuration class that initializes the app.

In `apps.py`, we import the signals during app startup:

```python
class EventsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'events'

    def ready(self):
        import events.signals
```

This ensures signals are registered **only once** when Django starts.

---

## 📦 Pipfile Example

Below is a sample `Pipfile` for this project:

```toml
[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[packages]
django = "*"
djangorestframework = "*"

[dev-packages]

[requires]
python_version = "3.12"
```

---

## ✅ How to Test

Use the Django admin panel or Insomnia or Postman to test endpoints:

1. **Admin Panel:**  
   Visit `http://127.0.0.1:8000/admin/` and log in using your superuser.

2. **Insomnia or Postman:**  
   - Create a new user via `/api/users/register/`
   - Login to get a token (if token auth used)
   - Use that token for event creation and RSVPs

---

## 🧰 Tech Stack

- **Backend:** Django, Django REST Framework  
- **Database:** SQLite (default, can switch to MySQL)  
- **Auth:** Django built-in user authentication  
- **Environment Management:** Pipenv  

---

## 👨‍💻 Author

**Kalicheti Ajay Kumar**  
GitHub: [Kalicheti-Ajay](https://github.com/Kalicheti-Ajay)  
LinkedIn: [Ajay Kumar](https://www.linkedin.com/in/kalicheti-ajay-kumar-92093b293)

---

## 🏁 Conclusion

This project demonstrates a clean and modular approach to building a RESTful backend using Django and DRF.  
It can easily be extended for:
- Frontend integration
- Token Authentication (JWT)
- Role-based access and permissions.

---
