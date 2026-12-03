
const svg = document.getElementById("map");
const grid = document.getElementById("grid");
const objects = document.getElementById("objects");

const connection = document.getElementById("connection");
const objectList = document.getElementById("object-list");

const imuHeading = document.getElementById("imu-heading");
const imuWalking = document.getElementById("imu-walking");
const imuSpeed = document.getElementById("imu-speed");

const center = 300;
const scale = 180;
const maxDistance = 1.5;


// Draw the spatial grid
function drawGrid() {

    for (let d = 0.5; d <= maxDistance; d += 0.5) {

        const radius = d * scale;

        const circle = document.createElementNS(
            "http://www.w3.org/2000/svg", "circle"
        );

        circle.setAttribute("cx", center);
        circle.setAttribute("cy", center);
        circle.setAttribute("r", radius);
        circle.setAttribute("class", "grid-ring");

        grid.appendChild(circle);

        const label = document.createElementNS(
            "http://www.w3.org/2000/svg", "text"
        );

        label.setAttribute("x", center + 5);
        label.setAttribute("y", center - radius + 15);
        label.setAttribute("class", "grid-label");
        label.textContent = `${d.toFixed(1)} m`;

        grid.appendChild(label);
    }

    for (let angle = 0; angle < 360; angle += 20) {

        const rad = angle * Math.PI / 180;

        const x = center + maxDistance * scale * Math.sin(rad);
        const y = center - maxDistance * scale * Math.cos(rad);

        const line = document.createElementNS(
            "http://www.w3.org/2000/svg", "line"
        );

        line.setAttribute("x1", center);
        line.setAttribute("y1", center);
        line.setAttribute("x2", x);
        line.setAttribute("y2", y);
        line.setAttribute("class", "grid-line");

        grid.appendChild(line);
    }
}


// Update detected objects
function updateDashboard(data) {

    objects.innerHTML = "";
    objectList.innerHTML = "";

    (data.objects || []).forEach((obj, index) => {

        const rad = obj.angle * Math.PI / 180;

        const x = center + obj.distance * scale * Math.sin(rad);
        const y = center - obj.distance * scale * Math.cos(rad);

        const circle = document.createElementNS(
            "http://www.w3.org/2000/svg", "circle"
        );

        circle.setAttribute("cx", x);
        circle.setAttribute("cy", y);
        circle.setAttribute("r", 9);
        circle.setAttribute("class", "object");

        objects.appendChild(circle);

        const reading = document.createElement("div");

        reading.className = "reading";

        reading.textContent =
            `Object ${index + 1}: ` +
            `${obj.angle}° | ${obj.distance.toFixed(2)} m`;

        objectList.appendChild(reading);
    });

    if (objectList.children.length === 0) {
        objectList.textContent = "No objects detected.";
    }
}


// Update IMU information
function updateIMU(imu) {

    if (!imu) {
        imuHeading.textContent = "--";
        imuWalking.textContent = "Unavailable";
        imuSpeed.textContent = "--";
        return;
    }

    if (Number.isFinite(imu.heading)) {
        imuHeading.textContent = `${imu.heading.toFixed(1)}°`;
    } else {
        imuHeading.textContent = "--";
    }

    if (typeof imu.walking === "boolean") {
        imuWalking.textContent =
            imu.walking ? "Walking" : "Stationary";

        imuWalking.style.color =
            imu.walking ? "#4ade80" : "#facc15";
    } else {
        imuWalking.textContent = "Unavailable";
        imuWalking.style.color = "#9ca3af";
    }

    if (Number.isFinite(imu.speed)) {
        imuSpeed.textContent = `${imu.speed.toFixed(2)} m/s`;
    } else {
        imuSpeed.textContent = "--";
    }
}


// Establish WebSocket connection
function connect() {

    const protocol =
        window.location.protocol === "https:" ? "wss:" : "ws:";

    const url = `${protocol}//${window.location.host}/ws`;

    console.log("Connecting to WebSocket:", url);

    const ws = new WebSocket(url);

    ws.onopen = () => {

        console.log("WebSocket connected.");

        connection.textContent = "Connected";
        connection.style.color = "#4ade80";
    };

    ws.onmessage = (event) => {

        try {
            const data = JSON.parse(event.data);

            console.log("Received packet:", data);

            updateDashboard(data);
            updateIMU(data.imu);

        } catch (error) {
            console.error("Error processing WebSocket packet:", error);
        }
    };

    ws.onclose = (event) => {

        console.log(
            "WebSocket disconnected:",
            event.code,
            event.reason
        );

        connection.textContent = "Disconnected";
        connection.style.color = "#ef4444";

        updateIMU(null);

        setTimeout(connect, 2000);
    };

    ws.onerror = (error) => {

        console.error("WebSocket error:", error);

    };
}


drawGrid();
connect();
