from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import CustomUser, DriverProfile
from geopy.geocoders import Nominatim


class TouristRegisterForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'tourist'
        if commit:
            user.save()
        return user


class DriverRegisterForm(UserCreationForm):
    # Personal details
    first_name = forms.CharField(max_length=30)
    last_name = forms.CharField(max_length=30)
    email = forms.EmailField()
    contact = forms.CharField(max_length=15)
    gender = forms.ChoiceField(
        choices=[('male', 'Male'), ('female', 'Female'), ('other', 'Other')]
    )
    nationality = forms.CharField(max_length=30)

    # Vehicle details
    VEHICLE_TYPE_CHOICES = [
        ('4_seat', '4 Seat'),
        ('5_seat', '5 Seat'),
        ('7_seat', '7 Seat'),
    ]
    vehicle_type = forms.ChoiceField(choices=VEHICLE_TYPE_CHOICES)
    vehicle_number = forms.CharField(max_length=20)
    license_number = forms.CharField(max_length=50)

    # Location details
    base_location = forms.CharField(max_length=100)
    pincode = forms.CharField(max_length=10)
    preferred_locations = forms.CharField(
        widget=forms.Textarea(attrs={"placeholder": "Enter locations separated by commas"}),
        required=False
    )
    availability_status = forms.BooleanField(required=False, initial=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'password1', 'password2']

    def save(self, commit=True):
        user = super().save(commit=False)
        user.user_type = 'driver'
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']

        if commit:
            user.save()

            # 🌍 Initialize geolocator
            geolocator = Nominatim(user_agent="sanchaar")

            # 🔹 Get base location coordinates
            base_lat, base_lon = None, None
            base_location = self.cleaned_data['base_location']
            try:
                base_result = geolocator.geocode(base_location)
                if base_result:
                    base_lat = base_result.latitude
                    base_lon = base_result.longitude
            except Exception:
                pass  # avoid crashing if geocoding fails

            # 🔹 Get preferred location coordinates
            preferred_lats = []
            preferred_lons = []
            preferred_locations_text = self.cleaned_data.get('preferred_locations', '')
            if preferred_locations_text:
                preferred_places = [p.strip() for p in preferred_locations_text.split(',') if p.strip()]
                for place in preferred_places:
                    try:
                        loc = geolocator.geocode(place)
                        if loc:
                            preferred_lats.append(str(loc.latitude))
                            preferred_lons.append(str(loc.longitude))
                    except Exception:
                        continue

            # ✅ Create driver profile
            DriverProfile.objects.create(
                user=user,
                first_name=self.cleaned_data['first_name'],
                last_name=self.cleaned_data['last_name'],
                email=self.cleaned_data['email'],
                contact=self.cleaned_data['contact'],
                gender=self.cleaned_data['gender'],
                nationality=self.cleaned_data['nationality'],
                vehicle_type=self.cleaned_data['vehicle_type'],
                vehicle_number=self.cleaned_data['vehicle_number'],
                license_number=self.cleaned_data['license_number'],
                base_location=self.cleaned_data['base_location'],
                pincode=self.cleaned_data['pincode'],
                preferred_locations=preferred_locations_text,
                availability_status=self.cleaned_data['availability_status'],

                # 🧭 Add the coordinates here
                base_latitude=base_lat,
                base_longitude=base_lon,
                preferred_latitudes=",".join(preferred_lats),
                preferred_longitudes=",".join(preferred_lons),
            )

        return user
#updatedriver profile form
class DriverProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = DriverProfile
        fields = [
            'first_name', 'last_name', 'email', 'contact', 'gender', 'nationality',
            'vehicle_type', 'vehicle_number', 'license_number','base_location', 'pincode',
             'preferred_locations', 'availability_status'
        ]

class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
#driver register form
from django import forms
from .models import DriverProfile

class DriverRegistrationForm(forms.ModelForm):
    class Meta:
        model = DriverProfile
        fields = [
            'first_name', 'last_name', 'email', 'contact', 'gender', 'nationality',
            'vehicle_type', 'vehicle_number', 'license_number',
            'base_location', 'base_latitude', 'base_longitude',
            'preferred_locations', 'preferred_latitudes', 'preferred_longitudes',
            'availability_status', 'pincode'
        ]
