from django.shortcuts import render
from django.http import JsonResponse
from .models import haversine_km
from .models import validate_wgs84_points

def calculate_triangle_perimeter(request,lat1, lon1, lat2, lon2, lat3, lon3):
    validate_wgs84_points([(lat1, lon1), (lat2, lon2), (lat3, lon3)])

    side_ab = haversine_km(lat1, lon1, lat2, lon2)
    side_bc = haversine_km(lat2, lon2, lat3, lon3)
    side_ca = haversine_km(lat3, lon3, lat1, lon1)

    perimeter_km = side_ab + side_bc + side_ca
    response ={
        "perimeter_km": round(perimeter_km, 4),
        "perimeter_m": round(perimeter_km * 1000, 2),
    }
    return JsonResponse (response)