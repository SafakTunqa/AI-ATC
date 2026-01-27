from django.db import models

class Airport(models.Model):
    name = models.CharField(max_length=100)       # Örn: İstanbul Havalimanı
    icao_code = models.CharField(max_length=4, unique=True) # Örn: LTFM
    latitude = models.FloatField()  # Havalimanı merkezi
    longitude = models.FloatField()
    
    def __str__(self):
        return f"{self.name} ({self.icao_code})"

class Runway(models.Model):
    airport = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='runways') # Hangi havalimanına ait?
    name = models.CharField(max_length=10) # Örn: 35R
    heading = models.FloatField() # Pistin yönü
    length = models.FloatField(help_text="Metre cinsinden uzunluk", default=3000)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.airport.icao_code} - {self.name}"

class Aircraft(models.Model):
    icao24 = models.CharField(max_length=24, unique=True, db_index=True)
    callsign = models.CharField(max_length=20, null=True, blank=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    altitude = models.FloatField(null=True, blank=True)
    velocity = models.FloatField(null=True, blank=True)
    heading = models.FloatField(null=True, blank=True)
    on_ground = models.BooleanField(default=False)
    last_contact = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.callsign or 'N/A'} ({self.icao24})"