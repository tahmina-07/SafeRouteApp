import streamlit as st
import folium
from streamlit_folium import st_folium
from geopy.geocoders import Nominatim
import ssl
import certifi
import openrouteservice
from openrouteservice import convert

# SSL context for geopy
ctx = ssl.create_default_context(cafile=certifi.where())

# Initialize OpenRouteService client
client = openrouteservice.Client(key='eyJvcmciOiI1YjNjZTM1OTc4NTExMTAwMDFjZjYyNDgiLCJpZCI6IjZkNDQ4ODgwMTVmMDQyM2I4NmNmZmIyZWYxYWMyNDdhIiwiaCI6Im11cm11cjY0In0=')  # replace with your API key

st.title("SafeRoute 🚦")

# User input
start = st.text_input("Enter your starting location:")
destination = st.text_input("Enter your destination:")

if start and destination:
    st.success(f"Safe route from **{start}** to **{destination}** is being calculated... 🚴‍♀️")
    
    # Initialize geocoder
    geolocator = Nominatim(user_agent="saferoute_app", timeout=10, ssl_context=ctx)
    
    # Get coordinates
    start_loc = geolocator.geocode(start)
    dest_loc = geolocator.geocode(destination)
    
    if start_loc and dest_loc:
        start_coords = [start_loc.latitude, start_loc.longitude]
        dest_coords = [dest_loc.latitude, dest_loc.longitude]
        
        # Center map between start and destination
        map_center = [(start_coords[0]+dest_coords[0])/2, (start_coords[1]+dest_coords[1])/2]
        m = folium.Map(location=map_center, zoom_start=13)
        
        # Draw start and destination markers
        folium.CircleMarker(
            location=start_coords,
            radius=10,
            color="red",
            fill=True,
            fill_color="red",
            tooltip="Start"
        ).add_to(m)
        
        folium.CircleMarker(
            location=dest_coords,
            radius=10,
            color="green",
            fill=True,
            fill_color="green",
            tooltip="Destination"
        ).add_to(m)
        
        # Get actual route from OpenRouteService
        coords = [start_coords[::-1], dest_coords[::-1]]  # ORS expects [lng, lat]
        route = client.directions(coords, profile='cycling-regular')  # you can change profile
        route_coords = convert.decode_polyline(route['routes'][0]['geometry'])['coordinates']
        
        # Draw the route on the map
        folium.PolyLine(
            locations=[[lat, lng] for lng, lat in route_coords],
            color="blue",
            weight=5,
            opacity=0.8,
            tooltip="Route"
        ).add_to(m)
        
        # Display the map
        st_folium(m, width=700, height=500)
        
    else:
        st.warning("Could not find one or both locations. Please enter valid addresses.")
else:
    st.warning("Please enter both a starting point and a destination.")
