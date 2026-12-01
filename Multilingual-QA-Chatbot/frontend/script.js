
const API_BASE_URL = "http://127.0.0.1:8000/api";

// Current conversation session
let sessionId = null;

// HTML elements
const chatForm = document.getElementById("chatForm");
const messageInput = document.getElementById("messageInput");
const chatMessages = document.getElementById("chatMessages");
const websiteSelect = document.getElementById("website");
const languageSelect = document.getElementById("language");
const typingIndicator = document.getElementById("typingIndicator");
const sendButton = document.getElementById("sendButton");
const welcomeMessage = document.getElementById("welcomeMessage");

const feedbackSection = document.getElementById("feedbackSection");
const feedbackButton = document.getElementById("feedbackButton");
const feedbackStatus = document.getElementById("feedbackStatus");
// Read widget configuration from URL parameters
const urlParams = new URLSearchParams(window.location.search);

const configuredWebsite = urlParams.get("website_id");
const configuredLanguage = urlParams.get("language");

if (configuredWebsite) {
    websiteSelect.value = configuredWebsite;
}

if (configuredLanguage) {
    languageSelect.value = configuredLanguage;
}

// Display a message safely
function displayMessage(text, sender) {

    const messageDiv = document.createElement("div");
    messageDiv.classList.add("message");

    if (sender === "user") {
        messageDiv.classList.add("user-message");
    } else {
        messageDiv.classList.add("bot-message");
    }

    const label = document.createElement("div");
    label.classList.add("message-label");
    label.textContent = sender === "user" ? "You" : "Assistant";

    const content = document.createElement("div");
    content.textContent = text;

    messageDiv.appendChild(label);
    messageDiv.appendChild(content);

    chatMessages.appendChild(messageDiv);

    // Scroll to the latest message
    const container = document.querySelector(".chat-container");
    container.scrollTop = container.scrollHeight;
}


// Send a message to FastAPI
async function sendMessage(message) {

    if (!message.trim()) {
        return;
    }

    welcomeMessage.style.display = "none";

    displayMessage(message, "user");

    messageInput.value = "";

    sendButton.disabled = true;
    typingIndicator.classList.remove("hidden");

    feedbackSection.style.display = "none";

    try {

        const requestData = {
            message: message,
            website_id: websiteSelect.value,
            language: languageSelect.value
        };

        // Reuse the existing conversation session
        if (sessionId) {
            requestData.session_id = sessionId;
        }

        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(requestData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to get a response.");
        }

        // Save the returned session ID
        sessionId = data.session_id;

        displayMessage(data.answer, "assistant");

        feedbackSection.style.display = "block";
        feedbackStatus.textContent = "";

    } catch (error) {

        console.error("Chat error:", error);

        displayMessage(
            "Sorry, something went wrong. Please check that the backend server is running and try again.",
            "assistant"
        );

    } finally {

        typingIndicator.classList.add("hidden");
        sendButton.disabled = false;
        messageInput.focus();

    }
}


// Handle chat form submission
chatForm.addEventListener("submit", function(event) {

    event.preventDefault();

    const message = messageInput.value.trim();

    sendMessage(message);

});


// Handle suggested questions
document.querySelectorAll(".suggestion").forEach(button => {

    button.addEventListener("click", function() {

        const question = this.dataset.question;

        sendMessage(question);

    });

});


// Reset conversation when website changes
websiteSelect.addEventListener("change", function() {

    sessionId = null;

    chatMessages.innerHTML = "";

    welcomeMessage.style.display = "block";

    feedbackSection.style.display = "none";

    feedbackStatus.textContent = "";

});


// Submit feedback
feedbackButton.addEventListener("click", async function() {

    if (!sessionId) {
        feedbackStatus.textContent = "Please start a conversation first.";
        return;
    }

    feedbackButton.disabled = true;

    try {

        const feedbackData = {
            session_id: sessionId,
            rating: Number(document.getElementById("rating").value),
            comment: document.getElementById("feedbackComment").value.trim() || null
        };

        const response = await fetch(`${API_BASE_URL}/feedback`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(feedbackData)
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Feedback submission failed.");
        }

        feedbackStatus.textContent = "Thank you! Your feedback was submitted.";

        document.getElementById("feedbackComment").value = "";

    } catch (error) {

        console.error("Feedback error:", error);

        feedbackStatus.textContent = error.message;

    } finally {

        feedbackButton.disabled = false;

    }

});
