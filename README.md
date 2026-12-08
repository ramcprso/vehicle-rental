# Vehicle Rental Reservation: Member A starter (Data and Access)

## Run it (Windows PowerShell, inside this folder)

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed_data
    python manage.py runserver

- App: http://127.0.0.1:8000/
- Admin site: http://127.0.0.1:8000/admin/

Demo accounts (password `DemoPass!2026`): `fleetadmin` (admin), `ana` and `ben` (customers).

This uses SQLite, which needs no setup. Ask your team and instructor before switching to MySQL.

## 1. Models (rentals/models.py)

A model is a Python class that becomes a database table. Each field becomes a column.

| Model | Holds |
|---|---|
| User (built in) | Login name and hashed password |
| CustomerProfile | Phone and license for one User |
| Vehicle | Model, plate reference, daily rate, status |
| Reservation | Who rents which vehicle, when, and the booking status |

## 2. Relationships (docs/erd.png)

- User to CustomerProfile is **one to one**: `OneToOneField`.
- CustomerProfile to Reservation is **one to many**: `ForeignKey`.
- Vehicle to Reservation is **one to many**: `ForeignKey`.
- `on_delete=PROTECT` blocks deleting a vehicle or customer that has reservations, so history is kept.
- `on_delete=CASCADE` on the profile means deleting a User also deletes the profile.
- `unique=True` stops duplicate plates and licenses.
- `CheckConstraint` makes the database reject a rate of zero or less, or an end date before the start date.

## 3. Migrations (rentals/migrations/)

- `makemigrations` writes the instructions for a model change.
- `migrate` applies them to the database.

Run both whenever you change models.py, and commit the migration files.

## 4. Login and permissions

- **Authentication** asks "who are you?". Django's `LoginView` checks the password against the stored hash.
- **Authorization** asks "what may you do?". We use two groups: Fleet Admin and Customer.
- `is_staff=True` lets a user enter the admin site. Group permissions decide what they can do there.
- `@login_required` blocks visitors. `@fleet_admin_required` (rentals/roles.py) blocks customers.
- Registration always creates a Customer. Nobody can sign up as an admin.

## 5. Admin site (rentals/admin.py)

`list_display` picks the columns, `list_filter` adds side filters, `search_fields` adds search.

## For Member B

- Date conflict and availability checks are **not done yet**, including in the admin.
  Putting them in `Reservation.clean()` covers admin and model forms.
- A vehicle's `status` describes its condition. Whether it is free on certain dates comes from reservations.
- Show customers only their own bookings: `Reservation.objects.filter(customer__user=request.user)`
- Admin-only views: add `@fleet_admin_required`.

## For Member C

The templates are plain placeholders. Restyle them freely, starting with `templates/base.html`.

## Practice questions

1. Why is CustomerProfile separate from User?
2. What happens if you delete a vehicle that has a reservation? Try it in the admin.
3. What is the difference between `makemigrations` and `migrate`?
4. Log in as `ana` and open /admin/. Why is she refused?
5. Where is the password stored, and can an admin read it?
