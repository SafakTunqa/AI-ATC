from django.contrib import admin
from .models import Airport, Runway, Aircraft

@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    list_display = ('name', 'icao_code', 'latitude', 'longitude')

@admin.register(Runway)
class RunwayAdmin(admin.ModelAdmin):
    list_display = ('name', 'airport', 'heading', 'is_active')

@admin.register(Aircraft)
class AircraftAdmin(admin.ModelAdmin):
    list_display = ('icao24', 'callsign', 'last_contact')