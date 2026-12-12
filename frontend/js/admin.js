
const token = localStorage.getItem("access");

if (!token) {
    window.location.href = "index.html";
}

let editingEventId = null;

async function checkAdmin() {
    try {
        const user = await apiRequest("/auth/me/", "GET", null, token);

        if (!user.is_staff) {
            alert("Access denied. Admin only.");
            window.location.href = "dashboard.html";
            return false;
        }

        return true;

    } catch (error) {
        localStorage.removeItem("access");
        localStorage.removeItem("refresh");
        window.location.href = "index.html";
        return false;
    }
}

// Convert ISO date to datetime-local format
function formatDateForInput(dateString) {
    const date = new Date(dateString);
    const localDate = new Date(
        date.getTime() - date.getTimezoneOffset() * 60000
    );

    return localDate.toISOString().slice(0, 16);
}

// Create or update event
document.getElementById("eventForm").addEventListener("submit", async function(e) {
    e.preventDefault();

    const eventData = {
        event_code: document.getElementById("event_code").value,
        name: document.getElementById("name").value,
        venue: document.getElementById("venue").value,
        category: document.getElementById("category").value,
        date_time: new Date(
            document.getElementById("date_time").value
        ).toISOString(),
        ticket_price: document.getElementById("ticket_price").value,
        available_seats: Number(
            document.getElementById("available_seats").value
        )
    };

    try {
        if (editingEventId) {
            await apiRequest(
                `/events/${editingEventId}/`,
                "PUT",
                eventData,
                token
            );

            alert("Event updated successfully!");
        } else {
            await apiRequest("/events/", "POST", eventData, token);

            alert("Event created successfully!");
        }

        editingEventId = null;

        document.getElementById("eventForm").reset();
        document.getElementById("message").textContent = "";

        document.querySelector(
            '#eventForm button[type="submit"]'
        ).textContent = "Create Event";

        document.getElementById("cancelEditButton").style.display = "none";

        loadAdminEvents();

    } catch (error) {
        console.error(error);

        document.getElementById("message").textContent =
            editingEventId
                ? "Failed to update event. Check your details."
                : "Failed to create event. Check your details and admin permissions.";

        document.getElementById("message").style.color = "red";
    }
});

// Add cancel editing button
const cancelEditButton = document.createElement("button");
cancelEditButton.type = "button";
cancelEditButton.id = "cancelEditButton";
cancelEditButton.className = "clear-btn";
cancelEditButton.textContent = "Cancel Editing";
cancelEditButton.style.display = "none";

document.getElementById("eventForm").appendChild(cancelEditButton);

cancelEditButton.addEventListener("click", function() {
    editingEventId = null;

    document.getElementById("eventForm").reset();
    document.getElementById("message").textContent = "";

    document.querySelector(
        '#eventForm button[type="submit"]'
    ).textContent = "Create Event";

    cancelEditButton.style.display = "none";
});

// Load events
async function loadAdminEvents() {
    const container = document.getElementById("adminEventsList");

    try {
        const events = await apiRequest("/events/", "GET", null, token);

        container.innerHTML = "";

        if (!events.length) {
            container.textContent = "No events available.";
            return;
        }

        events.forEach(event => {
            const card = document.createElement("div");
            card.className = "event-card";

            const title = document.createElement("h3");
            title.textContent = event.name;
            card.appendChild(title);

            const details = document.createElement("p");
            details.textContent =
                `Code: ${event.event_code} | Venue: ${event.venue} | Seats: ${event.available_seats}`;
            card.appendChild(details);

            // EDIT EVENT BUTTON
            const editButton = document.createElement("button");
            editButton.className = "btn";
            editButton.textContent = "Edit Event";

            editButton.addEventListener("click", function() {
                editingEventId = event.id;

                document.getElementById("event_code").value = event.event_code;
                document.getElementById("name").value = event.name;
                document.getElementById("venue").value = event.venue;
                document.getElementById("category").value = event.category;
                document.getElementById("date_time").value =
                    formatDateForInput(event.date_time);
                document.getElementById("ticket_price").value = event.ticket_price;
                document.getElementById("available_seats").value =
                    event.available_seats;

                document.querySelector(
                    '#eventForm button[type="submit"]'
                ).textContent = "Update Event";

                cancelEditButton.style.display = "inline-block";

                document.getElementById("message").textContent =
                    "Editing: " + event.name;

                document.getElementById("eventForm").scrollIntoView({
                    behavior: "smooth"
                });
            });

            // ADD SEATS
            const seatsInput = document.createElement("input");
            seatsInput.type = "number";
            seatsInput.min = "1";
            seatsInput.placeholder = "Seats to add";

            const addButton = document.createElement("button");
            addButton.className = "btn";
            addButton.textContent = "Add Seats";

            addButton.addEventListener("click", async () => {
                const seats = Number(seatsInput.value);

                if (!Number.isInteger(seats) || seats < 1) {
                    alert("Enter a valid seat count.");
                    return;
                }

                try {
                    await apiRequest(
                        `/events/${event.id}/add-seats/`,
                        "POST",
                        { seats },
                        token
                    );

                    alert("Seats added successfully!");
                    loadAdminEvents();

                } catch (error) {
                    console.error(error);
                    alert("Unable to add seats.");
                }
            });

            // DELETE EVENT
            const deleteButton = document.createElement("button");
            deleteButton.className = "btn";
            deleteButton.style.background = "#dc2626";
            deleteButton.textContent = "Delete Event";

            deleteButton.addEventListener("click", async () => {
                if (!confirm("Are you sure you want to delete this event?")) {
                    return;
                }

                try {
                    await apiRequest(
                        `/events/${event.id}/delete/`,
                        "DELETE",
                        null,
                        token
                    );

                    alert("Event deleted successfully!");
                    loadAdminEvents();

                } catch (error) {
                    console.error(error);
                    alert("Unable to delete event.");
                }
            });

            card.appendChild(editButton);
            card.appendChild(seatsInput);
            card.appendChild(addButton);
            card.appendChild(deleteButton);

            container.appendChild(card);
        });

    } catch (error) {
        console.error(error);
        container.textContent = "Unable to load events.";
    }
}

function logout() {
    localStorage.removeItem("access");
    localStorage.removeItem("refresh");
    window.location.href = "index.html";
}

async function initializeAdmin() {
    const isAdmin = await checkAdmin();

    if (isAdmin) {
        loadAdminEvents();
    }
}

initializeAdmin();
