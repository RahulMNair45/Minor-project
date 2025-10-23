from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate
from django.contrib import messages
from .forms import DriverRegisterForm, TouristRegisterForm, DriverProfileUpdateForm, LoginForm
from .models import DriverProfile
import requests
from .models import CustomUser, DriverProfile

# Create your views here.
#maps
def map_view(request):
    return render(request, "map.html")
#register form

def tourist_register(request):
    if request.method == 'POST':
        form = TouristRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = TouristRegisterForm()
    return render(request, 'accounts/register_tourist.html', {'form': form})


from .forms import DriverRegisterForm
#def driver register #new
def driver_register(request):
    if request.method == 'POST':
        form = DriverRegisterForm(request.POST)
        if form.is_valid():
            form.save()
            return render(request, 'accounts/register_driver.html', {'form': DriverRegisterForm(), 'message': 'Registration successful!'})
    else:
        form = DriverRegisterForm()
    return render(request, 'accounts/register_driver.html', {'form': form})

#home view

from django.shortcuts import render

def home(request):
    return render(request, 'home.html')

def update_driver_profile(request):
    profile = get_object_or_404(DriverProfile, user=request.user)
    if request.method == 'POST':
        form = DriverProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('profile_updated')  # You can create a success page or redirect as needed
    else:
        form = DriverProfileUpdateForm(instance=profile)
    return render(request, 'accounts/update_driver_profile.html', {'form': form})

from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
def user_login(request):
    """Handles login for both user and driver."""
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome, {user.username}!")
            return redirect("home")  # redirect to your home page
        else:
            messages.error(request, "Invalid email or password.")

    return render(request, "accounts/login.html")
#loguout
def user_logout(request):
    """Logs out the user safely (POST only)."""
    if request.method == "POST":
        logout(request)
        messages.success(request, "You have been logged out successfully.")
        return redirect("home")  # or wherever you want to go after logout
    else:
        return redirect("home")

# User bookings
#def user_booking(request):
    #bookings = Booking.objects.filter(user=request.user)
    #return render(request, "accounts/user_bookings.html", {"bookings": bookings})
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Booking


@login_required
def user_booking(request):
    if request.method == "POST":
        arriving_location = request.POST.get("arrivingLocation", "").strip()
        destinations = request.POST.get("destinations", "").strip()

        print("DEBUG → arriving_location:", arriving_location)
        print("DEBUG → destinations:", destinations)

        if arriving_location and destinations:
            Booking.objects.create(
                user=request.user,
                arriving_location=arriving_location,
                destinations=destinations,
            )

            # ✅ Redirect after successful save
            return redirect(f"/accounts/confirm-booking/?arriving_location={arriving_location}")
        else:
            return render(request, "accounts/user_bookings.html", {
                "error": "⚠️ Please fill in all required fields."
            })

    return render(request, "accounts/user_bookings.html")


    # Show booking form if not POST
    return render(request, "accounts/user_bookings.html")
from django.shortcuts import render
from django.contrib.auth import get_user_model
from .models import DriverProfile
from .utils import get_coordinates_from_location
@login_required
def driver_profile(request):
    driver = get_object_or_404(DriverProfile, user=request.user)
    return render(request, "accounts/driver_profile.html", {"driver": driver})


User = get_user_model()


# accounts/views.py
from django.shortcuts import render
from django.contrib.auth.models import User
from .models import DriverProfile
from .utils import get_coordinates_from_location  # assuming you already have this
#new driver booking
from django.shortcuts import render
from django.contrib.auth.models import User
from .models import DriverProfile
from .utils import get_coordinates_from_location  # if you’re using your own util

from django.shortcuts import render
from django.contrib import messages
from accounts.models import CustomUser, DriverProfile  # Make sure CustomUser is used
from accounts.utils import get_coordinates_from_location


from django.shortcuts import render
from django.contrib import messages
from .models import DriverProfile, CustomUser
from .utils import get_coordinates_from_location  # existing helper


def driver_booking(request):
    """Handles driver registration and coordinate saving"""
    if request.method == "POST":
        email = request.POST.get("email")
        base_location = request.POST.get("base_location")
        preferred_locations = request.POST.get("preferred_locations", "")

        # ✅ Coordinates from hidden inputs
        base_lat = request.POST.get("base_latitude")
        base_lon = request.POST.get("base_longitude")
        preferred_lats = request.POST.get("preferred_latitudes", "")
        preferred_lons = request.POST.get("preferred_longitudes", "")

        # ✅ Get coordinates manually if blank
        if not base_lat or not base_lon:
            coords = get_coordinates_from_location(base_location)
            if coords:
                base_lat, base_lon = coords
            else:
                base_lat, base_lon = None, None

        # ✅ Avoid duplicate emails
        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "⚠️ A driver with this email already exists.")
            return render(request, "accounts/register_driver.html")

        # ✅ Create user
        user = CustomUser.objects.create_user(
            username=email.split("@")[0],
            email=email,
            password="driver123",
            user_type="driver"
        )

        # ✅ Create driver profile
        driver = DriverProfile.objects.create(
            user=user,
            first_name=request.POST.get("first_name"),
            last_name=request.POST.get("last_name"),
            email=email,
            contact=request.POST.get("contact"),
            gender=request.POST.get("gender"),
            nationality=request.POST.get("nationality"),
            vehicle_type=request.POST.get("vehicle_type"),
            vehicle_number=request.POST.get("vehicle_number"),
            license_number=request.POST.get("license_number"),
            base_location=base_location,
            base_latitude=base_lat,
            base_longitude=base_lon,
            preferred_locations=preferred_locations,
            preferred_latitudes=preferred_lats,
            preferred_longitudes=preferred_lons,
        )

        messages.success(request, "✅ Driver registered successfully with coordinates!")
        return render(request, "accounts/register_driver.html", {"driver": driver})

    return render(request, "accounts/register_driver.html")


#driver profile
from django.shortcuts import render, get_object_or_404
from .models import DriverProfile

def driver_profile(request):
    driver = get_object_or_404(DriverProfile, user=request.user)
    return render(request, "accounts/driver_profile.html", {"driver": driver})


#cordinates
from django.http import JsonResponse
import requests
def get_coordinates(request):
    """Fetch latitude and longitude for a location name from OpenStreetMap."""
    location_name = request.GET.get("location")
    if not location_name:
        return JsonResponse({"error": "No location provided"}, status=400)

    try:
        url = f"https://nominatim.openstreetmap.org/search?format=json&q={location_name}"
        headers = {"User-Agent": "SanchaarApp/1.0"}
        response = requests.get(url, headers=headers)
        data = response.json()

        if data:
            lat = data[0]["lat"]
            lon = data[0]["lon"]
            return JsonResponse({"lat": lat, "lon": lon})
        else:
            return JsonResponse({"error": "Location not found"}, status=404)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
    
#driver selection
from django.shortcuts import render, redirect
from django.db.models import Q
from geopy.distance import geodesic
from .models import Booking, DriverProfile
from accounts.utils import get_coordinates_from_location  # assuming it exists

def confirm_booking(request):
    arriving_location = (
        request.POST.get("arriving_location") or
        request.GET.get("arriving_location")
    )
    destinations = request.POST.get("destinations")

    if not arriving_location:
        return redirect("user_booking")

    # ✅ Convert arriving location to coordinates
    arriving_lat, arriving_lon = get_coordinates_from_location(arriving_location)

    # ✅ Save booking only if POST (user just submitted)
    if request.method == "POST":
        booking = Booking.objects.create(
            user=request.user,
            arriving_location=arriving_location,
            destinations=destinations,
        )
    else:
        booking = Booking.objects.filter(user=request.user).last()

    # ✅ Find all drivers
    drivers = DriverProfile.objects.filter(availability_status=True, is_verified=False)

    nearby_drivers = []
    for driver in drivers:
        if driver.base_latitude and driver.base_longitude:
            base_distance = geodesic(
                (arriving_lat, arriving_lon),
                (driver.base_latitude, driver.base_longitude)
            ).km
        else:
            base_distance = None

        pref_distance = None
        if driver.preferred_latitudes and driver.preferred_longitudes:
            pref_lats = [float(x) for x in driver.preferred_latitudes.split(',') if x.strip()]
            pref_lons = [float(x) for x in driver.preferred_longitudes.split(',') if x.strip()]
            distances = [
                geodesic((arriving_lat, arriving_lon), (lat, lon)).km
                for lat, lon in zip(pref_lats, pref_lons)
            ]
            if distances:
                pref_distance = min(distances)

        nearest_distance = min(
            [d for d in [base_distance, pref_distance] if d is not None],
            default=None
        )

        if nearest_distance is not None:
            nearby_drivers.append((driver, nearest_distance))

    nearby_drivers.sort(key=lambda x: x[1])
    

    return render(request, "accounts/available_drivers.html", {
        "booking": booking,
        "drivers": nearby_drivers,
        "arriving_location": arriving_location,
    })

#driver dashboard
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Booking # Assuming Booking model is imported

@login_required
def driver_dashboard(request):
    # Only allow logged-in drivers
    driver = get_object_or_404(DriverProfile, user=request.user)

    # Fetch all bookings assigned to this driver
    bookings = Booking.objects.filter(driver=driver).order_by('-created_at')

    return render(request, "accounts/dashboard.html", {
        "driver": driver,
        "bookings": bookings,
    })

#login redirect
from django.shortcuts import redirect
from django.contrib.auth.decorators import login_required

@login_required
def post_login_redirect(request):
    user = request.user
    if user.user_type == "driver":
        return redirect("driver_dashboard")
    else:
        return redirect("home")  # or user dashboard
    #job card
from .models import JobCard, Booking, DriverProfile

@login_required
def create_job_card(request):
    if request.method == "POST":
        driver_id = request.POST.get("driver_id")
        booking_id = request.POST.get("booking_id")

        driver = DriverProfile.objects.get(id=driver_id)
        booking = Booking.objects.get(id=booking_id)

        # Create a new job card if one doesn't already exist for this booking & driver
        job_card, created = JobCard.objects.get_or_create(
            booking=booking,
            driver=driver,
            defaults={'status': 'pending'}
        )

        if created:
            message = "✅ Job card created successfully! Waiting for driver to set fare."
        else:
            message = "⚠️ Job card already exists for this driver."

        return render(request, "accounts/booking_confirmation.html", {"message": message})

    return redirect("user_booking")
#book driver


from django.shortcuts import render, redirect, get_object_or_404
from .models import Booking, DriverProfile

#@login_required # Assuming this decorator is used here
from django.shortcuts import render, get_object_or_404
from .models import DriverProfile, Booking
from django.shortcuts import render, redirect, get_object_or_404
from .models import DriverProfile, Booking

def book_driver(request, driver_id):
    print("✅ book_driver view triggered!")

    driver = get_object_or_404(DriverProfile, id=driver_id)

    # Create a new booking for this driver and user
    booking = Booking.objects.create(
        user=request.user,
        driver=driver,
        status="Pending"
    )

    print(f"📦 Booking created for driver {driver_id}")

    # Redirect to booking confirmation page
    return redirect('booking_confirmation', booking_id=booking.id)


def booking_confirmation(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    return render(request, 'accounts/booking_confirmation.html', {'booking': booking})


#status update
from django.views.decorators.http import require_POST

@require_POST
def update_booking_status(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id)
    action = request.POST.get("action")

    if action == "confirm":
        booking.status = "confirmed"
    elif action == "reject":
        booking.status = "rejected"

    booking.save()
    return redirect("driver_dashboard")


