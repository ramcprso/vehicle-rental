"""Role names and permission checks. The whole team should use these."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

FLEET_ADMIN = "Fleet Admin"
CUSTOMER = "Customer"


def is_fleet_admin(user):
    return user.is_superuser or user.groups.filter(name=FLEET_ADMIN).exists()


def fleet_admin_required(view):
    """Put @fleet_admin_required above any view that only admins may open."""
    @wraps(view)
    @login_required
    def wrapper(request, *args, **kwargs):
        if not is_fleet_admin(request.user):
            raise PermissionDenied  # shows "403 Forbidden"
        return view(request, *args, **kwargs)
    return wrapper
