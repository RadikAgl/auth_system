## Система аутентификации (DRF + JWT + RBAC)

### Запуск:
- python -m venv .venv && source .venv/bin/activate
- pip install -r requirements.txt
- cp .env.example .env  (при необходимости укажите DATABASE_URL)
- python manage.py migrate
- python manage.py seed_data
- python manage.py runserver

### Эндпоинты:
- POST /auth/register {email, first_name, last_name, password, password2}
- POST /auth/login {email, password} -> {access, refresh}
- POST /auth/refresh {refresh} -> {access}
- POST /auth/logout {refresh?}
- GET/PATCH/DELETE /auth/me
- Admin (роль admin): /admin/roles, /admin/resources, /admin/actions, /admin/permissions (+ assign/unassign)

- Mock: /documents, /documents/{id}
