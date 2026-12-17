// Hyderabad default location
const defaultLat = 17.3850;
const defaultLon = 78.4867;

// Initialize map
const map = L.map("map").setView([defaultLat, defaultLon], 13);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: "&copy; OpenStreetMap contributors"
}).addTo(map);

// Layer for citizen reports
const reportMarkers = L.layerGroup().addTo(map);

// User's current location marker
let userMarker = null;

// Get user's current location
```javascript
function getLocation() {
    const status = document.getElementById("locationStatus");

    status.textContent = "Requesting your current location...";

    if (!navigator.geolocation) {
        status.textContent = "Geolocation is not supported by your browser.";
        return;
    }

    navigator.geolocation.getCurrentPosition(
        function (position) {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;

            document.getElementById("latitude").value = lat;
            document.getElementById("longitude").value = lon;

            if (userMarker) {
                map.removeLayer(userMarker);
            }

            userMarker = L.marker([lat, lon])
                .addTo(map)
                .bindPopup("Your Current Location");

            userMarker.openPopup();
            map.setView([lat, lon], 16);

            status.textContent =
                "Location found! Latitude: " + lat.toFixed(5) +
                ", Longitude: " + lon.toFixed(5);
        },

        function (error) {
            let message = "";

            switch (error.code) {
                case 1:
                    message = "Permission denied. Allow location access in Edge.";
                    break;
                case 2:
                    message = "Your device could not determine your location.";
                    break;
                case 3:
                    message = "Location request timed out. Try again.";
                    break;
                default:
                    message = error.message;
            }

            status.textContent = message;
            alert(message);
        },

        {
            enableHighAccuracy: false,
            timeout: 30000,
            maximumAge: 0
        }
    );
}
```
function getLocation() {
    const status = document.getElementById("locationStatus");

    if (!navigator.geolocation) {
        status.textContent = "Location is not supported by this browser.";
        return;
    }

    status.textContent = "Getting your location...";

    navigator.geolocation.getCurrentPosition(
        function (position) {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;

            document.getElementById("latitude").value = lat;
            document.getElementById("longitude").value = lon;

            if (userMarker) {
                map.removeLayer(userMarker);
            }

            userMarker = L.marker([lat, lon])
                .addTo(map)
                .bindPopup("Your Current Location")
                .openPopup();

            map.setView([lat, lon], 16);

            status.textContent = "Your current location is selected.";
        },
       function (error) {
    status.textContent =
        "Location Error: " + error.code + " - " + error.message;

    alert("Location Error: " + error.message);
    console.error(error);
},
        {
            enableHighAccuracy: true,
            timeout: 10000
        }
    );
}

// Load weather, air quality and traffic data
async function loadCityData() {
    try {
        const response = await fetch("/api/city-data");
        const data = await response.json();

        console.log("City data:", data);

        if (data.weather && !data.weather.error) {
            document.getElementById("temperature").textContent =
                (data.weather.temperature ?? "--") + " °C";

            document.getElementById("humidity").textContent =
                data.weather.humidity ?? "--";

            document.getElementById("wind").textContent =
                data.weather.wind_speed ?? "--";
        }

        if (data.air_quality && !data.air_quality.error) {
            document.getElementById("pm25").textContent =
                data.air_quality.pm2_5 ?? "--";

            document.getElementById("pm10").textContent =
                data.air_quality.pm10 ?? "--";
        }

        if (data.traffic && !data.traffic.error) {
            document.getElementById("speed").textContent =
                (data.traffic.current_speed ?? "--") + " km/h";

            document.getElementById("congestion").textContent =
                data.traffic.congestion_percent ?? "--";
        }

    } catch (error) {
        console.error("Could not load city data:", error);
    }
}

// Load citizen reports and display map markers
async function loadReports() {
    try {
        const response = await fetch("/api/reports");
        const reports = await response.json();

        document.getElementById("reportCount").textContent = reports.length;

        const reportsList = document.getElementById("reportsList");
        reportsList.replaceChildren();

        reportMarkers.clearLayers();

        if (reports.length === 0) {
            reportsList.textContent = "No city problems reported yet.";
            return;
        }

        reports.forEach(report => {
            const color = report.category === "Pothole" ? "red" :
                report.category === "Waterlogging" ? "blue" :
                report.category === "Garbage" ? "green" : "orange";

            L.circleMarker(
                [report.latitude, report.longitude],
                {
                    radius: 9,
                    color: color,
                    fillColor: color,
                    fillOpacity: 0.8
                }
            )
            .addTo(reportMarkers)
            .bindPopup(
                `${escapeHTML(report.category)}<br>${escapeHTML(report.description || "")}`
            );

            const card = document.createElement("div");
            card.className = "report-item";

            const heading = document.createElement("h3");
            heading.textContent = report.category;

            const description = document.createElement("p");
            description.textContent = report.description || "No description";

            const status = document.createElement("p");
            status.textContent = "Status: " + report.status;

            card.appendChild(heading);
            card.appendChild(description);
            card.appendChild(status);

            if (report.image) {
                const image = document.createElement("img");
                image.src = "/static/uploads/" + encodeURIComponent(report.image);
                image.alt = "Reported city problem";
                image.className = "report-image";
                card.appendChild(image);
            }

            reportsList.appendChild(card);
        });

    } catch (error) {
        console.error("Could not load reports:", error);
        document.getElementById("reportsList").textContent =
            "Unable to load reports.";
    }
}

// Escape text before placing it in map popups
function escapeHTML(value) {
    return String(value).replace(/[&<>"']/g, character => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#039;"
    })[character]);
}

// Submit a new city problem report
document.getElementById("reportForm").addEventListener("submit", async function (event) {
    event.preventDefault();

    const latitude = document.getElementById("latitude").value;
    const longitude = document.getElementById("longitude").value;
    const message = document.getElementById("reportMessage");

    if (!latitude || !longitude) {
        message.textContent = "Please select your location before submitting.";
        return;
    }

    const formData = new FormData(this);

    message.textContent = "Submitting your report...";

    try {
        const response = await fetch("/api/report", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Report submission failed.");
        }

        message.textContent = result.message || "Report submitted successfully!";

        this.reset();

        document.getElementById("latitude").value = latitude;
        document.getElementById("longitude").value = longitude;

        await loadReports();

    } catch (error) {
        message.textContent = error.message;
    }
});

// Load dashboard information
loadCityData();
loadReports();

// Refresh live information every 60 seconds
setInterval(loadCityData, 60000);