# Zigma Interview - Django backend

This project provides a minimal Django backend with register and login APIs intended for use by a Flutter frontend.

APIs

- POST /api/auth/register/  -> { username, password }  returns { token, student_id }
- POST /api/auth/login/     -> { username, password } returns { token, student_id }

Setup (Windows PowerShell)

1. Create and activate venv

```powershell
python -m venv venv
venv\Scripts\Activate
```

2. Install requirements

```powershell
pip install -r requirements.txt
```

3. Run migrations and create superuser

```powershell
python manage.py migrate
python manage.py createsuperuser
```

4. Run server

```powershell
python manage.py runserver
```

Example Flutter usage

- Call register/login endpoints from your app and store returned token. Include `Authorization: Token <token>` header for authenticated requests.
