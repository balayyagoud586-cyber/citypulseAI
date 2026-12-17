import folium

city_map = folium.Map(
    location=[17.3850, 78.4867],
    zoom_start=12
)

folium.Marker(
    [17.3850, 78.4867],
    popup="Hyderabad City",
    tooltip="CityPulse AI"
).add_to(city_map)

folium.Circle(
    location=[17.3850, 78.4867],
    radius=1000,
    color="red",
    fill=True,
    fill_opacity=0.2,
    popup="Monitoring Area"
).add_to(city_map)

city_map.save("city_map.html")

print("CityPulse AI Map Created Successfully!")
print("Open city_map.html in your browser.")