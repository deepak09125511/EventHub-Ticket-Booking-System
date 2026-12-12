const token = localStorage.getItem("access");

if (!token) {
    window.location.href = "index.html";
}

function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    window.location.href = "index.html";
}

async function loadUser() {
    try {
        const user = await apiRequest("/auth/me/", "GET", null, token);

        document.getElementById("welcomeUser").textContent =
            "Welcome, " + user.username;

        if (user.is_staff) {
            document.getElementById("adminCard").style.display = "block";
        }
    } catch (error) {
        console.error(error);
        localStorage.removeItem("access");
        window.location.href = "index.html";
    }
}

function viewEvents() {
    window.location.href = "events.html";
}

function viewBookings() {
    window.location.href = "bookings.html";
}

function adminPanel() {
    window.location.href = "admin.html";
}

loadUser();