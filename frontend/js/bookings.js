const token = localStorage.getItem("access");

if (!token) {
    window.location.href = "index.html";
}

async function loadBookings() {
    const container = document.getElementById("bookingsList");
    container.textContent = "Loading bookings...";

    try {
        const bookings = await apiRequest("/events/bookings/me/", "GET", null, token);

        container.innerHTML = "";

        if (!bookings.length) {
            container.textContent = "You have no bookings yet.";
            return;
        }

        bookings.forEach(booking => {
            const card = document.createElement("div");
            card.className = "event-card";

            const event = booking.event;
            const eventName = typeof event === "object" ? event.name : `Event #${event}`;

            const title = document.createElement("h3");
            title.textContent = eventName;
            card.appendChild(title);

            const details = [
                `Tickets: ${booking.ticket_count}`,
                `Total price: ₹${booking.total_price}`,
                `Booking date: ${new Date(booking.booking_date).toLocaleString()}`,
                `Status: ${booking.status}`
            ];

            details.forEach(detail => {
                const p = document.createElement("p");
                p.textContent = detail;
                card.appendChild(p);
            });

            if (booking.status === "confirmed") {
                const cancelButton = document.createElement("button");
                cancelButton.className = "btn";
                cancelButton.textContent = "Cancel Booking";
                cancelButton.style.background = "#dc2626";

                cancelButton.addEventListener("click", () => {
                    cancelBooking(booking.id);
                });

                card.appendChild(cancelButton);
            }

            container.appendChild(card);
        });

    } catch (error) {
        console.error(error);
        container.textContent = "Unable to load bookings.";
    }
}

async function cancelBooking(id) {
    if (!confirm("Are you sure you want to cancel this booking?")) {
        return;
    }

    try {
        await apiRequest(`/events/bookings/${id}/cancel/`, "POST", {}, token);
        alert("Booking cancelled successfully!");
        loadBookings();

    } catch (error) {
        console.error(error);
        alert("Unable to cancel booking.");
    }
}

function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    window.location.href = "index.html";
}

loadBookings();