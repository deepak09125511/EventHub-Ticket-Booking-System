
document.getElementById("loginForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;
    const message = document.getElementById("message");

    try {
        // Authenticate user
        const result = await apiRequest("/auth/login/", "POST", {
            username: username,
            password: password
        });

        // Store JWT tokens
        localStorage.setItem("access", result.access);
        localStorage.setItem("refresh", result.refresh);

        // Get logged-in user's details
        const user = await apiRequest("/auth/me/", "GET", null, result.access);

        // Redirect based on role
        if (user.is_staff) {
            window.location.href = "admin.html";
        } else {
            window.location.href = "dashboard.html";
        }

    } catch (error) {
        console.error(error);

        message.style.color = "red";
        message.textContent = "Invalid username or password.";
    }
});
