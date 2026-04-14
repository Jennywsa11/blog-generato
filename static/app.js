const topicInput = document.getElementById("topic");
const apiKeyInput = document.getElementById("apiKey");
const result = document.getElementById("result");
const statusText = document.getElementById("status");
const generateBtn = document.getElementById("generateBtn");

function formatError(data) {
    if (!data) return "Request failed.";
    if (typeof data.detail === "string") return data.detail;
    if (Array.isArray(data.detail)) {
        return data.detail.map((e) => e.msg || JSON.stringify(e)).join(" ");
    }
    return JSON.stringify(data.detail || data);
}

async function generateBlog() {
    const topic = topicInput.value.trim();
    const apiKey = apiKeyInput.value.trim();

    if (!topic) {
        statusText.textContent = "Please enter a topic first.";
        statusText.className = "status error";
        return;
    }

    generateBtn.disabled = true;
    statusText.className = "status";
    statusText.textContent = "Generating… saving to Supabase… sending HTML to Discord…";
    result.textContent = "";

    try {
        const response = await fetch("/generate", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ topic, api_key: apiKey || null }),
        });

        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new Error(formatError(data));
        }

        result.textContent = data.message || "";
        statusText.className = "status ok";
        statusText.textContent =
            "Done. Check Supabase (Table Editor) and your Discord channel for the .html file.";
    } catch (error) {
        statusText.className = "status error";
        statusText.textContent = `Error: ${error.message}`;
    } finally {
        generateBtn.disabled = false;
    }
}

generateBtn.addEventListener("click", generateBlog);
