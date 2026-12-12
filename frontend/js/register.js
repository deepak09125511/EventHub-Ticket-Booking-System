
document.getElementById("registerForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const username = document.getElementById("username").value;
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const message = document.getElementById("message");

    try {
        await apiRequest("/auth/register/", "POST", {
            username: username,
            email: email,
            password: password
        });

        alert("Registration successful! Please login.");

        window.location.href = "index.html";

    } catch (error) {
        console.error("Registration error:", error);

        message.style.color = "red";
        message.textContent = "Registration failed. Please try another username or email.";
    }
});

