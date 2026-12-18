
const API = "";

let accessToken = sessionStorage.getItem("access_token");

const loginSection = document.getElementById("loginSection");
const dashboard = document.getElementById("appSection");

// SHOW DASHBOARD
function showDashboard() {
    loginSection.hidden = true;
    dashboard.hidden = false;

    document.getElementById("userStatus").textContent = "Logged in";
    document.getElementById("logoutBtn").hidden = false;

    loadDocuments();
}

// SHOW LOGIN
function showLogin() {
    loginSection.hidden = false;
    dashboard.hidden = true;

    document.getElementById("userStatus").textContent = "Not logged in";
    document.getElementById("logoutBtn").hidden = true;
}

// API REQUEST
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

function getUserRole() {
    if (!accessToken) return null;

    try {
        const payload = accessToken.split(".")[1];
        const decoded = JSON.parse(
            atob(payload.replace(/-/g, "+").replace(/_/g, "/"))
        );

        return decoded.role;
    } catch (error) {
        console.error("Unable to read user role:", error);
        return null;
    }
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
document.getElementById("uploadForm")
    .addEventListener("submit", async (event) => {
        event.preventDefault();

        const file = document.getElementById("documentFile").files[0];

        if (!file) return;

        const formData = new FormData();
        formData.append("file", file);

        try {
            const response = await apiRequest("/documents/upload", {
                method: "POST",
                body: formData
            });

            const data = await response.json();

            document.getElementById("uploadMessage").textContent =
                data.message || "Upload successful!";

            event.target.reset();
            loadDocuments();

        } catch (error) {
            document.getElementById("uploadMessage").textContent =
                error.message;
        }
    });

// LIST DOCUMENTS

async function loadDocuments() {
    const container = document.getElementById("documentList");

    try {
        const response = await apiRequest("/documents");
        const documents = await response.json();

        container.replaceChildren();

        const role = getUserRole();

        documents.forEach((doc) => {
            const card = document.createElement("div");
            card.className = "document-card";

            const title = document.createElement("strong");
            title.textContent = doc.filename;

            const details = document.createElement("p");
            details.textContent =
                `${doc.file_type} | Uploaded by ${doc.uploaded_by}`;

            // DOWNLOAD BUTTON
            const download = document.createElement("button");
            download.textContent = "Download";
            download.addEventListener("click", () =>
                downloadDocument(doc.id, doc.filename)
            );

            card.append(title, details, download);

            // DELETE BUTTON - ADMIN ONLY
            if (role === "admin") {
                const deleteBtn = document.createElement("button");
                deleteBtn.textContent = "Delete";
                deleteBtn.style.backgroundColor = "#dc2626";

                deleteBtn.addEventListener("click", () =>
                    deleteDocument(doc.id)
                );

                card.appendChild(deleteBtn);
            }

            container.appendChild(card);
        });

    } catch (error) {
        container.textContent = error.message;
    }
}

async function deleteDocument(id) {
    const confirmed = confirm(
        "Are you sure you want to delete this document?"
    );

    if (!confirmed) return;

    try {
        const response = await apiRequest(
            `/documents/${id}`,
            {
                method: "DELETE"
            }
        );

        const data = await response.json();

        alert(data.message || "Document deleted successfully!");

        loadDocuments();

    } catch (error) {
        alert(error.message);
    }
}

// SEARCH
document.getElementById("searchForm")
    .addEventListener("submit", async (event) => {
        event.preventDefault();

        const query = document.getElementById("searchQuery").value;

        try {
            const response = await apiRequest(
                `/documents/search?q=${encodeURIComponent(query)}`
            );

            const data = await response.json();
            const container = document.getElementById("searchResults");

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
            document.getElementById("searchResults").textContent =
                error.message;
        }
    });

// DOWNLOAD

async function downloadDocument(id, filename) {
    try {
        const response = await apiRequest(
            `/documents/${id}/download`
        );

        const blob = await response.blob();
        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.download = filename;
        document.body.appendChild(link);
        link.click();
        link.remove();

        setTimeout(() => URL.revokeObjectURL(url), 1000);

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

document.getElementById("logoutBtn")
    .addEventListener("click", logout);

// REFRESH DOCUMENTS
document.getElementById("refreshBtn")
    .addEventListener("click", loadDocuments);

// INITIAL STATE
if (accessToken) {
    showDashboard();
} else {
    showLogin();
}
