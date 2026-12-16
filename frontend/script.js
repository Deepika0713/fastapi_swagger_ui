
const API = "";

let accessToken = sessionStorage.getItem("access_token");

const loginSection = document.getElementById("login-section");
const dashboard = document.getElementById("dashboard");

function authHeaders() {
    return {
        Authorization: `Bearer ${accessToken}`
    };
}

function showDashboard() {
    loginSection.hidden = true;
    dashboard.hidden = false;
    loadDocuments();
}

function showLogin() {
    loginSection.hidden = false;
    dashboard.hidden = true;
}

async function apiRequest(url, options = {}) {
    const headers = new Headers(options.headers || {});

    if (accessToken) {
        headers.set("Authorization", `Bearer ${accessToken}`);
    }

    const response = await fetch(API + url, {
        ...options,
        headers
    });

    if (response.status === 401) {
        logout();
        throw new Error("Session expired. Please login again.");
    }

    if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || "Request failed");
    }

    return response;
}

// LOGIN
document.getElementById("login-form")
.addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;

    const body = new URLSearchParams();
    body.append("username", username);
    body.append("password", password);

    try {
        const response = await fetch("/token", {
            method: "POST",
            headers: {
                "Content-Type": "application/x-www-form-urlencoded"
            },
            body
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Login failed");
        }

        accessToken = data.access_token;
        sessionStorage.setItem("access_token", accessToken);

        showDashboard();

    } catch (error) {
        document.getElementById("login-message").textContent =
            error.message;
    }
});

// UPLOAD
document.getElementById("upload-form")
.addEventListener("submit", async (event) => {
    event.preventDefault();

    const file = document.getElementById("document-file").files[0];

    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
        const response = await apiRequest("/documents/upload", {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        document.getElementById("upload-message").textContent =
            data.message;

        event.target.reset();
        loadDocuments();

    } catch (error) {
        document.getElementById("upload-message").textContent =
            error.message;
    }
});

// LIST DOCUMENTS
async function loadDocuments() {
    const container = document.getElementById("document-list");

    try {
        const response = await apiRequest("/documents");
        const documents = await response.json();

        container.replaceChildren();

        documents.forEach((doc) => {
            const card = document.createElement("div");
            card.className = "document-card";

            const title = document.createElement("strong");
            title.textContent = doc.filename;

            const details = document.createElement("p");
            details.textContent =
                `${doc.file_type} | Uploaded by ${doc.uploaded_by}`;

            const download = document.createElement("button");
            download.textContent = "Download";
            download.addEventListener("click", () =>
                downloadDocument(doc.id)
            );

            card.append(title, details, download);
            container.appendChild(card);
        });

    } catch (error) {
        container.textContent = error.message;
    }
}

// SEARCH
document.getElementById("search-form")
.addEventListener("submit", async (event) => {
    event.preventDefault();

    const query = document.getElementById("search-query").value;

    try {
        const response = await apiRequest(
            `/documents/search?q=${encodeURIComponent(query)}`
        );

        const data = await response.json();
        const container = document.getElementById("search-results");

        container.replaceChildren();

        const count = document.createElement("p");
        count.textContent = `Found ${data.total_results} documents`;
        container.appendChild(count);

        data.results.forEach((doc) => {
            const item = document.createElement("div");
            item.className = "document-card";

            const title = document.createElement("strong");
            title.textContent = doc.filename;

            const snippet = document.createElement("p");
            snippet.textContent = doc.snippet;

            item.append(title, snippet);
            container.appendChild(item);
        });

    } catch (error) {
        document.getElementById("search-results").textContent =
            error.message;
    }
});

// DOWNLOAD
async function downloadDocument(id) {
    try {
        const response = await apiRequest(
            `/documents/${id}/download`
        );

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.download = `document-${id}`;
        link.click();

        URL.revokeObjectURL(url);

    } catch (error) {
        alert(error.message);
    }
}

// LOGOUT
function logout() {
    accessToken = null;
    sessionStorage.removeItem("access_token");
    showLogin();
}

document.getElementById("logout-button")
.addEventListener("click", logout);

document.getElementById("refresh-button")
.addEventListener("click", loadDocuments);

if (accessToken) {
    showDashboard();
} else {
    showLogin();
}
