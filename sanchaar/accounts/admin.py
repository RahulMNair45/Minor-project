from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, DriverProfile

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'is_active', 'is_staff')
    list_filter = ('user_type', 'is_active')
    fieldsets = (
        (None, {'fields': ('username', 'email', 'password', 'user_type')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser')}),
    )

admin.site.register(CustomUser, CustomUserAdmin)

from django.contrib import admin
from .models import DriverProfile
from django.utils.html import format_html

@admin.register(DriverProfile)
class DriverProfileAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'first_name',
        'last_name',
        'email',
        'contact',
        'base_location',
        'base_latitude',
        'base_longitude',
        'preferred_locations',
    'preferred_latitudes',
    'preferred_longitudes',
        'pincode',
        'vehicle_number',
        'vehicle_type',
        'availability_status',
        'colored_verification',
    )

    list_filter = ('is_verified', 'vehicle_type', 'base_location')
    search_fields = ('first_name', 'last_name', 'email', 'vehicle_number', 'pincode')

    # ✅ Add color indicator for verification
    @admin.display(description="Verification Status")
    def colored_verification(self, obj):
        color = "green" if obj.is_verified else "red"
        status = "Verified" if obj.is_verified else "Unverified"
        return format_html(f"<b style='color:{color};'>{status}</b>")

    # ✅ Custom actions to verify/unverify
    actions = ['mark_verified', 'mark_unverified']

    @admin.action(description="✅ Mark selected drivers as Verified")
    def mark_verified(self, request, queryset):
        queryset.update(is_verified=True)
        self.message_user(request, "Selected drivers marked as verified ✅")

    @admin.action(description="❌ Mark selected drivers as Unverified")
    def mark_unverified(self, request, queryset):
        queryset.update(is_verified=False)
        self.message_user(request, "Selected drivers marked as unverified ❌")


#booking model
from django.contrib import admin
from .models import DriverProfile, Booking
@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("user", "driver", "arriving_location", "destinations", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("user__username", "driver__user__username", "arriving_location", "destinations")


#admin.site.register(DriverProfile)
#admin.site.register(Booking)