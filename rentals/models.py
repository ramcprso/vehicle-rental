from django.conf import settings
from django.db import models


class CustomerProfile(models.Model):
    """Extra customer details. The login itself is Django's built-in User."""
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=20)
    license_number = models.CharField("driver's license number", max_length=30, unique=True)
    address = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Vehicle(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "available", "Available"
        MAINTENANCE = "maintenance", "Under maintenance"
        RETIRED = "retired", "Retired"

    model_name = models.CharField("model", max_length=100)
    plate_reference = models.CharField(max_length=20, unique=True)
    daily_rate = models.DecimalField(max_digits=8, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)

    class Meta:
        ordering = ["model_name", "plate_reference"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(daily_rate__gt=0), name="vehicle_rate_positive"),
        ]

    def __str__(self):
        return f"{self.model_name} ({self.plate_reference})"


class Reservation(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        CANCELLED = "cancelled", "Cancelled"
        RETURNED = "returned", "Returned"

    customer = models.ForeignKey(
        CustomerProfile, on_delete=models.PROTECT, related_name="reservations")
    vehicle = models.ForeignKey(
        Vehicle, on_delete=models.PROTECT, related_name="reservations")
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    returned_on = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-start_date"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end_date__gte=models.F("start_date")),
                name="reservation_end_not_before_start"),
        ]

    def __str__(self):
        return f"{self.vehicle} | {self.start_date} to {self.end_date}"
