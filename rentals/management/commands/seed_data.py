"""Run with: python manage.py seed_data  (safe to run more than once)"""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import Group, Permission, User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from rentals.models import CustomerProfile, Reservation, Vehicle
from rentals.roles import CUSTOMER, FLEET_ADMIN

DEMO_PASSWORD = "DemoPass!2026"  # for local demo accounts only


class Command(BaseCommand):
    help = "Create roles, permissions and made-up sample data."

    @transaction.atomic
    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Sample data is for development only.")

        # 1. Roles and permissions
        admins, _ = Group.objects.get_or_create(name=FLEET_ADMIN)
        customers, _ = Group.objects.get_or_create(name=CUSTOMER)
        wanted = [f"{action}_{model}"
                  for model in ("vehicle", "reservation")
                  for action in ("add", "change", "delete", "view")]
        wanted += ["view_customerprofile", "change_customerprofile"]
        admins.permissions.set(Permission.objects.filter(
            content_type__app_label="rentals", codename__in=wanted))

        # 2. Users
        self.make_user("fleetadmin", "Fleet", "Admin", admins, is_staff=True)
        profiles = []
        for number, (username, first, last) in enumerate(
                [("ana", "Ana", "Sample"), ("ben", "Ben", "Sample")], start=1):
            user = self.make_user(username, first, last, customers)
            profile, _ = CustomerProfile.objects.get_or_create(
                user=user,
                defaults={"phone": f"0900000000{number}",
                          "license_number": f"DEMO-{number:04d}"})
            profiles.append(profile)

        # 3. Vehicles
        vehicles = []
        for model_name, plate, rate, status in [
            ("Toyota Vios", "DEMO-101", 1800, Vehicle.Status.AVAILABLE),
            ("Mitsubishi Mirage", "DEMO-102", 1500, Vehicle.Status.AVAILABLE),
            ("Toyota Innova", "DEMO-103", 2800, Vehicle.Status.AVAILABLE),
            ("Honda Click 125", "DEMO-104", 500, Vehicle.Status.MAINTENANCE),
        ]:
            vehicle, _ = Vehicle.objects.get_or_create(
                plate_reference=plate,
                defaults={"model_name": model_name, "daily_rate": rate, "status": status})
            vehicles.append(vehicle)

        # 4. Reservations (only if there are none yet)
        if not Reservation.objects.exists():
            today = timezone.localdate()
            day = timedelta(days=1)
            Reservation.objects.create(
                customer=profiles[0], vehicle=vehicles[0],
                start_date=today + 2 * day, end_date=today + 4 * day,
                status=Reservation.Status.APPROVED)
            Reservation.objects.create(
                customer=profiles[1], vehicle=vehicles[1],
                start_date=today + 5 * day, end_date=today + 6 * day)
            Reservation.objects.create(
                customer=profiles[1], vehicle=vehicles[2],
                start_date=today - 10 * day, end_date=today - 8 * day,
                status=Reservation.Status.RETURNED, returned_on=today - 8 * day)

        self.stdout.write(self.style.SUCCESS(
            f"Done. Log in as fleetadmin, ana or ben. Password: {DEMO_PASSWORD}"))

    def make_user(self, username, first, last, group, is_staff=False):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"first_name": first, "last_name": last, "is_staff": is_staff})
        if created:
            user.set_password(DEMO_PASSWORD)  # stored as a hash, never plain text
            user.save()
        user.groups.add(group)
        return user
