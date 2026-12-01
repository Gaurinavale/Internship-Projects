
(function () {
    // Get configuration from the script tag
    const script = document.currentScript;

    const websiteId = script.dataset.websiteId || "medical_001";
    const language = script.dataset.language || "en";

    // Find chatbot frontend URL
    const chatbotUrl = new URL(
        script.dataset.chatbotUrl || "index.html",
        script.src
    );

    // Pass website and language settings to the chatbot
    chatbotUrl.searchParams.set("website_id", websiteId);
    chatbotUrl.searchParams.set("language", language);
    chatbotUrl.searchParams.set("embed", "true");

    // Create floating launcher button
    const launcher = document.createElement("button");

    launcher.textContent = "Chat with us";
    launcher.setAttribute("aria-label", "Open chatbot");

    Object.assign(launcher.style, {
        position: "fixed",
        bottom: "20px",
        right: "20px",
        zIndex: "999998",
        padding: "15px 22px",
        border: "none",
        borderRadius: "30px",
        background: "#243b64",
        color: "white",
        fontSize: "15px",
        fontWeight: "bold",
        cursor: "pointer",
        boxShadow: "0 4px 15px rgba(0,0,0,0.2)"
    });

    // Create chatbot window
    const panel = document.createElement("div");

    Object.assign(panel.style, {
        display: "none",
        position: "fixed",
        bottom: "85px",
        right: "20px",
        width: "min(400px, calc(100vw - 30px))",
        height: "min(620px, calc(100vh - 110px))",
        zIndex: "999999",
        background: "white",
        borderRadius: "15px",
        overflow: "hidden",
        boxShadow: "0 5px 25px rgba(0,0,0,0.2)"
    });

    // Create iframe
    const iframe = document.createElement("iframe");

    iframe.src = chatbotUrl.toString();
    iframe.title = "Multilingual customer support chatbot";

    Object.assign(iframe.style, {
        width: "100%",
        height: "100%",
        border: "none"
    });

    panel.appendChild(iframe);

    // Toggle chatbot window
    launcher.addEventListener("click", function () {
        const isOpen = panel.style.display === "block";

        panel.style.display = isOpen ? "none" : "block";
        launcher.textContent = isOpen ? "Chat with us" : "Close chat";
    });

    // Add elements to website
    document.body.appendChild(panel);
    document.body.appendChild(launcher);

})();
