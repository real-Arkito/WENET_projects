from django.db import models
import math
def validate_wgs84_points(points):
    for lat, lon in points:
        if not (-90.0 <= lat <= 90.0):
            raise ValueError(f"Invalid latitude {lat}: must be between -90 and 90.")
        if not (-180.0 <= lon <= 180.0):
            raise ValueError(f"Invalid longitude {lon}: must be between -180 and 180.")
    if len(set(points)) < 3:
        raise ValueError("All three vertices must be distinct points.")
def haversine_km(lat1, lon1, lat2, lon2):
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)

    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return r * c