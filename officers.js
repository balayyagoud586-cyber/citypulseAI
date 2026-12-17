async function findArea() {
    const status = document.getElementById("areaStatus");
    const areaName = document.getElementById("areaName");
    const wardNumber = document.getElementById("wardNumber");

    status.textContent = "Detecting your location...";

    if (!navigator.geolocation) {
        status.textContent = "Your browser does not support location detection.";
        return;
    }

    navigator.geolocation.getCurrentPosition(
        async function (position) {
            const lat = position.coords.latitude;
            const lon = position.coords.longitude;

            status.textContent = "Finding your area details...";

            try {
                const response = await fetch(
                    `https://nominatim.openstreetmap.org/reverse?format=jsonv2&lat=${lat}&lon=${lon}`
                );

                if (!response.ok) {
                    throw new Error("Area lookup failed.");
                }

                const data = await response.json();
                const address = data.address || {};

                const area =
                    address.suburb ||
                    address.neighbourhood ||
                    address.city_district ||
                    address.town ||
                    address.city ||
                    "Area name unavailable";

                const ward =
                    address.city_district ||
                    address.suburb ||
                    address.city ||
                    "Official ward not verified";

                areaName.textContent = area;
                wardNumber.textContent = ward;

                status.textContent =
                    "Location detected successfully. Coordinates: " +
                    lat.toFixed(5) + ", " + lon.toFixed(5);

            } catch (error) {
                status.textContent =
                    "Location detected, but area details could not be retrieved.";

                areaName.textContent = "Area lookup unavailable";
                wardNumber.textContent = "Not verified";

                console.error(error);
            }
        },

        function (error) {
            status.textContent =
                "Unable to detect location. Please allow browser location access.";

            console.error(error);
        },

        {
            enableHighAccuracy: false,
            timeout: 30000
        }
    );
}