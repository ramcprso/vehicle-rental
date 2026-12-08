from django.contrib import admin

from .models import CustomerProfile, Reservation, Vehicle


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("__str__", "phone", "license_number")
    search_fields = ("user__username", "user__first_name", "user__last_name", "license_number")


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ("model_name", "plate_reference", "daily_rate", "status")
    list_filter = ("status",)
    search_fields = ("model_name", "plate_reference")


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("vehicle", "customer", "start_date", "end_date", "status", "returned_on")
    list_filter = ("status", "start_date")
    search_fields = ("vehicle__plate_reference", "customer__user__username")
