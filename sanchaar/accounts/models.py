from django.conf import settings
from django.db import models
from django.contrib.auth.models import AbstractUser


# --------------------
# Custom User Model
# --------------------
class CustomUser(AbstractUser):
    USER_TYPE_CHOICES = (
        ('tourist', 'Tourist'),
        ('driver', 'Driver'),
    )

    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES, default='tourist')
    email = models.EmailField(unique=True)

    USERNAME_FIELD = 'email'        # ✅ login with email
    REQUIRED_FIELDS = ['username']  # ✅ username still required internally

    def __str__(self):
        return self.email


# --------------------
# Driver Profile
# --------------------
class DriverProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'user_type': 'driver'}
    )
    first_name = models.CharField(max_length=30, default="Unknown")
    last_name = models.CharField(max_length=30, default="Unknown")
    email = models.EmailField(default="unknown@example.com")
    contact = models.CharField(max_length=15, default="0000000000")
    gender = models.CharField(
        max_length=10,
        choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')],
        default='male'
    )
    nationality = models.CharField(max_length=30, default="Unknown")

    vehicle_type = models.CharField(
        max_length=10,
        choices=[('4_seat', '4 Seat'), ('5_seat', '5 Seat'), ('7_seat', '7 Seat')],
        default='4_seat'
    )
    vehicle_number = models.CharField(max_length=20, default="NA")
    license_number = models.CharField(max_length=50, default="NA")

    base_location = models.CharField(max_length=100, default="Unknown")
    base_latitude = models.FloatField(null=True, blank=True)
    base_longitude = models.FloatField(null=True, blank=True)

    preferred_locations = models.TextField(blank=True, null=True)
    preferred_latitudes = models.TextField(blank=True, null=True)
    preferred_longitudes = models.TextField(blank=True, null=True)

    availability_status = models.BooleanField(default=True)
    is_verified = models.BooleanField(default=False)
    pincode = models.CharField(max_length=10, default="000000")

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.vehicle_number})"


# --------------------
# Booking Model
# --------------------
class Booking(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    driver = models.ForeignKey(DriverProfile, on_delete=models.SET_NULL, null=True, blank=True)
    arriving_location = models.CharField(max_length=255, null=True, blank=True)
    destinations = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        choices=[("pending", "Pending"), ("confirmed", "Confirmed"), ("completed", "Completed")],
        default="pending",
    )

    def __str__(self):
        return f"{self.user.username} → {self.destinations[:40]}"

#job card
class JobCard(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("fare_submitted", "Fare Submitted"),
        ("accepted", "Accepted"),
        ("rejected", "Rejected"),
    ]

    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="job_cards")
    driver = models.ForeignKey(DriverProfile, on_delete=models.CASCADE)
    fare_amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"JobCard #{self.id} - {self.driver.first_name} ({self.status})"
