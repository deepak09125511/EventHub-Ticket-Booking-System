const token = localStorage.getItem("access");

if (!token) {
    window.location.href = "index.html";
}

async function loadEvents(search = "") {
    const container = document.getElementById("eventsList");
    container.textContent = "Loading events...";

    try {
        let endpoint = "/events/";

        if (search) {
            endpoint += "search/?name=" + encodeURIComponent(search);
        }

        const events = await apiRequest(endpoint, "GET", null, token);

        container.innerHTML = "";

        if (!events.length) {
            container.textContent = "No upcoming events found.";
            return;
        }

        events.forEach(event => {
            const card = document.createElement("div");
            card.className = "event-card";

            const title = document.createElement("h3");
            title.textContent = event.name;

            const details = [
                `Venue: ${event.venue}`,
                `Category: ${event.category}`,
                `Date: ${new Date(event.date_time).toLocaleString()}`,
                `Price: ₹${event.ticket_price}`,
                `Available seats: ${event.available_seats}`
            ];

            card.appendChild(title);

            details.forEach(detail => {
                const p = document.createElement("p");
                p.textContent = detail;
                card.appendChild(p);
            });

            const count = document.createElement("input");
            count.type = "number";
            count.min = "1";
            count.max = event.available_seats;
            count.value = "1";
            count.id = `tickets-${event.id}`;

            const bookButton = document.createElement("button");
            bookButton.className = "btn";
            bookButton.textContent = "Book Tickets";
            bookButton.disabled = event.available_seats < 1;

            bookButton.addEventListener("click", () => {
                bookTickets(event.id);
            });

            card.appendChild(count);
            card.appendChild(bookButton);
            container.appendChild(card);
        });

    } catch (error) {
        console.error(error);
        container.textContent = "Unable to load events. Please login again or check the backend.";
    }
}

async function bookTickets(eventId) {
    const count = Number(document.getElementById(`tickets-${eventId}`).value);

    if (!Number.isInteger(count) || count < 1) {
        alert("Enter a valid ticket quantity.");
        return;
    }

    try {
    const result = await apiRequest(
        `/events/${eventId}/book/`,
        "POST",
        { ticket_count: count },
        token
    );

    const message = document.createElement("p");
    message.textContent = "✓ Tickets booked successfully!";
    message.style.color = "green";
    message.style.marginTop = "10px";

    const container = document.getElementById("eventsList");
    container.prepend(message);

    await loadEvents();

} catch (error) {
    console.error(error);
    alert("Booking failed. Please check ticket availability.");
}
}

function searchEvents() {
    const name = document.getElementById("searchName").value.trim();
    loadEvents(name);
}

function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    window.location.href = "index.html";
}

function clearSearch() {
    document.getElementById("searchName").value = "";
    loadEvents();
}
loadEvents();