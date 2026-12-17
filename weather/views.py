# Create your views here.
from django.shortcuts import render
import requests
from .services import fetch_metar

def metar_view(request, airport="CYYZ"):
    # Allow user to search via ?airport=KJFK in a form
    query_airport = request.GET.get("airport")
    if query_airport:
        airport = query_airport

    context = {"airport": airport.upper()}

    try:
        metar_data = fetch_metar(airport)
        if metar_data:
            context["metar"] = metar_data
        else:
            context["error"] = f"No METAR data found for '{airport.upper()}'."
    except requests.RequestException as e:
        context["error"] = f"Error connecting to weather service: {e}"

    return render(request, "metar.html", context)
