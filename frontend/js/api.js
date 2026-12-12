const API_BASE_URL = "http://127.0.0.1:8000/api";

async function apiRequest(endpoint, method = "GET", data = null, token = null) {
    const headers = {
        "Content-Type": "application/json"
    };

    if (token) {
        headers["Authorization"] = `Bearer ${token}`;
    }

    const options = {
        method,
        headers
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
    const result = await response.json().catch(() => ({}));

    if (!response.ok) {
        throw new Error(JSON.stringify(result));
    }

    return result;
}