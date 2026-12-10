
const API_URL = "http://127.0.0.1:8000";

const ANALYSIS_KEY = "skinTriageAnalysisCount";
const HISTORY_KEY = "skinTriageHistory";

const token = localStorage.getItem("token");

if (!token) {
    alert("Please login first!");
    window.location.href = "../Authentication/auth.html";
}

// =====================================
// DOM ELEMENTS
// =====================================

const uploadBtn = document.getElementById("uploadBtn");
const imageInput = document.getElementById("imageInput");
const analyzeBtn = document.getElementById("analyzeBtn");
const removeImageBtn = document.getElementById("removeImageBtn");

const previewContainer = document.getElementById("previewContainer");
const previewImage = document.getElementById("previewImage");
const fileName = document.getElementById("fileName");

const resultContainer = document.getElementById("resultContainer");
const statusMessage = document.getElementById("statusMessage");

let selectedFile = null;
let latestReport = null;

// =====================================
// CLASS INFORMATION
// =====================================

const classInformation = {
    AK: {
        name: "Actinic Keratosis",
        short: "A skin condition associated with long-term sun exposure.",
        info: "Actinic keratosis can appear as rough or scaly patches, often on sun-exposed skin. A dermatologist can assess whether treatment or monitoring is needed.",
        attention: "MEDIUM",
        attentionText: "This model prediction deserves professional attention. Arrange a dermatologist evaluation, particularly if the area is changing or persistent.",
        actions: [
            "Arrange an appointment with a dermatologist.",
            "Protect the affected area from excessive sun exposure.",
            "Do not scratch or attempt to remove the lesion.",
            "Follow professional advice about monitoring or treatment."
        ]
    },

    BCC: {
        name: "Basal Cell Carcinoma",
        short: "A type of skin cancer that requires medical evaluation.",
        info: "Basal cell carcinoma is a common type of skin cancer. It can appear in different forms, including a shiny bump or a sore that does not heal.",
        attention: "HIGH",
        attentionText: "Please arrange a prompt evaluation by a qualified dermatologist. This AI prediction cannot confirm whether the lesion is cancerous.",
        actions: [
            "Consult a dermatologist promptly.",
            "Get the lesion clinically examined.",
            "Do not delay evaluation of a changing or non-healing lesion.",
            "Follow the dermatologist's treatment recommendations."
        ]
    },

    BKL: {
        name: "Benign Keratosis",
        short: "A category that commonly includes benign skin growths.",
        info: "Benign keratosis includes non-cancerous skin growths. However, an AI image classification cannot establish that a particular lesion is harmless.",
        attention: "LOW",
        attentionText: "The model classified this image in a category commonly associated with benign lesions. Seek medical advice if it changes, bleeds, hurts or concerns you.",
        actions: [
            "Observe any changes in the lesion.",
            "Avoid scratching or picking the affected area.",
            "Consult a dermatologist if it changes or causes concern.",
            "Do not rely on the AI result to rule out disease."
        ]
    },

    DF: {
        name: "Dermatofibroma",
        short: "A commonly benign type of skin nodule.",
        info: "Dermatofibroma is generally a benign skin growth that may feel firm. A clinical examination is needed if the diagnosis is uncertain.",
        attention: "LOW",
        attentionText: "This prediction belongs to a category commonly associated with benign lesions. It is not a confirmed diagnosis.",
        actions: [
            "Monitor for changes in size, color or shape.",
            "Avoid irritating or scratching the lesion.",
            "Seek medical advice if it becomes painful or changes.",
            "Consult a dermatologist if you are unsure."
        ]
    },

    MEL: {
        name: "Melanoma",
        short: "A potentially serious type of skin cancer.",
        info: "Melanoma develops from pigment-producing cells. Changes in the size, shape, color or appearance of a skin lesion should be assessed by a qualified dermatologist.",
        attention: "HIGH",
        attentionText: "Please arrange a prompt dermatologist evaluation. A model prediction of melanoma is not a diagnosis, but it should not be ignored.",
        actions: [
            "Consult a dermatologist promptly.",
            "Get a professional clinical examination.",
            "Do not attempt self-treatment or removal.",
            "Follow medical advice about further tests and treatment."
        ]
    },

    NV: {
        name: "Melanocytic Nevus",
        short: "A common type of mole.",
        info: "Melanocytic nevi are commonly known as moles. Many are benign, but changes in appearance should be evaluated by a dermatologist.",
        attention: "LOW",
        attentionText: "The model classified this image as a melanocytic nevus. This does not confirm that the lesion is harmless. Seek evaluation if it changes or looks unusual.",
        actions: [
            "Observe changes in size, shape and color.",
            "Take note of any bleeding or itching.",
            "Use sun protection.",
            "Consult a dermatologist if the mole changes."
        ]
    },

    SCC: {
        name: "Squamous Cell Carcinoma",
        short: "A type of skin cancer that needs professional assessment.",
        info: "Squamous cell carcinoma can appear as a scaly patch, firm bump or non-healing sore. Clinical evaluation is important.",
        attention: "HIGH",
        attentionText: "Please arrange a prompt dermatologist evaluation. This AI result cannot confirm cancer or determine its stage.",
        actions: [
            "Consult a dermatologist promptly.",
            "Get the affected area professionally examined.",
            "Do not pick or attempt to remove the lesion.",
            "Follow the clinician's treatment plan."
        ]
    },

    VASC: {
        name: "Vascular Lesion",
        short: "A skin lesion associated with blood vessels.",
        info: "Vascular lesions can have different appearances and causes. A healthcare professional can determine whether further evaluation is needed.",
        attention: "MEDIUM",
        attentionText: "Consider a dermatologist evaluation, especially if the lesion is new, changing, painful or bleeding.",
        actions: [
            "Observe changes in appearance.",
            "Avoid scratching or irritating the lesion.",
            "Seek medical advice if it bleeds or changes.",
            "Consult a dermatologist for an accurate assessment."
        ]
    }
};

// =====================================
// STORAGE FUNCTIONS
// =====================================

function getHistory() {
    try {
        const history = JSON.parse(
            localStorage.getItem(HISTORY_KEY) || "[]"
        );

        return Array.isArray(history) ? history : [];

    } catch (error) {
        console.error("History read error:", error);
        return [];
    }
}

function getAnalysisCount() {
    const savedCount = localStorage.getItem(ANALYSIS_KEY);

    if (savedCount === null) {
        // Existing saved reports are a minimum baseline.
        const oldHistoryCount = getHistory().length;

        localStorage.setItem(
            ANALYSIS_KEY,
            String(oldHistoryCount)
        );

        return oldHistoryCount;
    }

    const count = Number(savedCount);

    return Number.isFinite(count) && count >= 0
        ? count
        : 0;
}

function incrementAnalysisCount() {
    const count = getAnalysisCount() + 1;

    localStorage.setItem(
        ANALYSIS_KEY,
        String(count)
    );

    updateDashboardStats();
}

// =====================================
// UPDATE DASHBOARD COUNTERS
// =====================================

function updateDashboardStats() {

    const analysisCountElement =
        document.getElementById("analysisCount");

    const reportCountElement =
        document.getElementById("reportCount");

    const history = getHistory();

    analysisCountElement.textContent =
        getAnalysisCount();

    reportCountElement.textContent =
        history.length;
}

// =====================================
// CURRENT USER
// =====================================

async function getCurrentUser() {

    try {

        const response = await fetch(`${API_URL}/auth/me`, {
            method: "GET",
            headers: {
                Authorization: `Bearer ${token}`
            }
        });

        const data = await response.json();

        if (!response.ok) {
            localStorage.removeItem("token");

            alert("Session expired. Please login again!");

            window.location.href =
                "../Authentication/auth.html";

            return;
        }

        const username = data.username || "User";

        document.getElementById("welcomeUser").textContent =
            `Hello, ${username}`;

        document.getElementById("userName").textContent =
            username;

        document.querySelector(".profile-circle").textContent =
            username.charAt(0).toUpperCase();

    } catch (error) {

        console.error("User error:", error);

        statusMessage.textContent =
            "Unable to load user information.";
    }
}

// =====================================
// LOGOUT
// =====================================

document.getElementById("logoutBtn").addEventListener("click", () => {

    localStorage.removeItem("token");

    window.location.href =
        "../Authentication/auth.html";
});

// =====================================
// IMAGE UPLOAD
// =====================================

uploadBtn.addEventListener("click", () => {
    imageInput.click();
});

imageInput.addEventListener("change", () => {

    const file = imageInput.files[0];

    if (!file) return;

    if (!file.type.startsWith("image/")) {

        alert("Please select a valid image.");

        imageInput.value = "";

        return;
    }

    if (file.size > 5 * 1024 * 1024) {

        alert("Image size must be less than 5MB.");

        imageInput.value = "";

        return;
    }

    selectedFile = file;

    previewImage.src = URL.createObjectURL(file);

    fileName.textContent = file.name;

    previewContainer.hidden = false;

    resultContainer.hidden = true;

    statusMessage.textContent =
        "Image selected successfully. Click Analyze Image.";
});

// =====================================
// REMOVE IMAGE
// =====================================

removeImageBtn.addEventListener("click", () => {

    selectedFile = null;

    imageInput.value = "";

    previewImage.removeAttribute("src");

    previewContainer.hidden = true;

    resultContainer.hidden = true;

    latestReport = null;

    statusMessage.textContent = "Image removed.";
});

// =====================================
// ANALYZE IMAGE
// =====================================

analyzeBtn.addEventListener("click", async () => {

    if (!selectedFile) {

        alert("Please upload an image first.");

        return;
    }

    const formData = new FormData();

    formData.append("file", selectedFile);

    analyzeBtn.disabled = true;

    uploadBtn.disabled = true;

    analyzeBtn.textContent = "Analyzing...";

    statusMessage.textContent =
        "Please wait. AI model is analyzing your image...";

    resultContainer.hidden = true;

    try {

        const response = await fetch(
            `${API_URL}/prediction/predict`,
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                data.detail || "Prediction failed."
            );
        }

        // Reject non-skin image

        if (data.validator_result === "Non-Skin") {

            latestReport = null;

            statusMessage.textContent =
                "Invalid image. Please upload a suitable skin image.";

            alert(
                "This image is not recognized as a skin image.\n\n" +
                "Please upload a suitable skin lesion image."
            );

            return;
        }

        // Validate successful response

        if (
            data.validator_result !== "Skin" ||
            !data.predicted_class ||
            typeof data.model_score !== "number" ||
            !data.class_scores
        ) {
            throw new Error(
                data.message ||
                "Invalid prediction response received from backend."
            );
        }

        // Create report

        latestReport = {
            predicted_class: data.predicted_class,
            model_score: data.model_score,
            class_scores: data.class_scores,
            file_name: selectedFile.name,
            date: new Date().toLocaleString()
        };

        // Display prediction

        displayResult(latestReport, selectedFile);

        // IMPORTANT: Increment after successful prediction only

        incrementAnalysisCount();

        statusMessage.textContent =
            "Image validated successfully. Analysis completed.";

        resultContainer.hidden = false;

        resultContainer.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {

        console.error("Prediction error:", error);

        statusMessage.textContent = error.message;

        alert(error.message);

    } finally {

        analyzeBtn.disabled = false;

        uploadBtn.disabled = false;

        analyzeBtn.textContent = "Analyze Image";
    }
});

// =====================================
// DISPLAY RESULT
// =====================================

function displayResult(report, imageFile = null) {

    const classCode =
        report.predicted_class.toUpperCase();

    const condition = classInformation[classCode];

    if (!condition) {
        throw new Error(
            "Unknown class returned by the model: " + classCode
        );
    }

    document.getElementById("predictionName").textContent =
        `${condition.name} (${classCode})`;

    document.getElementById("conditionShort").textContent =
        condition.short;

    document.getElementById("confidenceValue").textContent =
        `${Number(report.model_score).toFixed(2)}%`;

    document.getElementById("confidenceBar").style.width =
        `${Math.min(100, Math.max(0, report.model_score))}%`;

    document.getElementById("conditionInfo").textContent =
        condition.info;

    document.getElementById("attentionBadge").textContent =
        condition.attention;

    document.getElementById("attentionText").textContent =
        condition.attentionText;

    const attentionCard =
        document.getElementById("attentionCard");

    attentionCard.classList.remove(
        "attention-low",
        "attention-medium"
    );

    if (condition.attention === "LOW") {
        attentionCard.classList.add("attention-low");
    } else if (condition.attention === "MEDIUM") {
        attentionCard.classList.add("attention-medium");
    }

    // Recommended actions

    const recommendationList =
        document.getElementById("recommendationList");

    recommendationList.innerHTML = "";

    condition.actions.forEach(action => {

        const li = document.createElement("li");

        li.textContent = action;

        recommendationList.appendChild(li);
    });

    // Uploaded image

    if (imageFile) {

        const resultImage =
            document.getElementById("resultImage");

        resultImage.src =
            URL.createObjectURL(imageFile);

        document.getElementById("resultFileName").textContent =
            imageFile.name;
    }

    // Class probabilities

    const scoresContainer =
        document.getElementById("classScores");

    scoresContainer.innerHTML = "";

    const sortedScores = Object.entries(report.class_scores)
        .sort((a, b) => Number(b[1]) - Number(a[1]));

    sortedScores.forEach(([className, score]) => {

        const numericScore = Number(score);

        if (!Number.isFinite(numericScore)) return;

        const row = document.createElement("div");

        row.className = "score-row";

        const label = document.createElement("div");

        label.className = "score-label";

        const name = document.createElement("span");

        name.textContent =
            `${className} (${classInformation[className]?.name || className})`;

        const value = document.createElement("strong");

        value.textContent =
            `${numericScore.toFixed(2)}%`;

        label.append(name, value);

        const track = document.createElement("div");

        track.className = "score-track";

        const fill = document.createElement("div");

        fill.className = "score-fill";

        fill.style.width =
            `${Math.min(100, Math.max(0, numericScore))}%`;

        track.appendChild(fill);

        row.append(label, track);

        scoresContainer.appendChild(row);
    });
}

// =====================================
// RECENT ANALYSES
// =====================================

function updateHistoryUI() {

    const history = getHistory();

    const recentContainer =
        document.getElementById("recentAnalyses");

    recentContainer.innerHTML = "";

    if (history.length === 0) {

        recentContainer.innerHTML = `
            <div class="empty-state">
                <div>▤</div>
                <h3>No saved reports yet</h3>
                <p>Your saved analysis reports will appear here.</p>
            </div>
        `;

        updateDashboardStats();

        return;
    }

    history.slice(0, 5).forEach(item => {

        const entry = document.createElement("div");

        entry.className = "recent-entry";

        const left = document.createElement("div");

        const heading = document.createElement("h4");

        heading.textContent =
            `${item.condition} (${item.predicted_class})`;

        const date = document.createElement("p");

        date.textContent = item.date;

        left.append(heading, date);

        const confidence = document.createElement("strong");

        confidence.textContent =
            `${Number(item.model_score).toFixed(2)}%`;

        entry.append(left, confidence);

        recentContainer.appendChild(entry);
    });

    updateDashboardStats();
}

// =====================================
// SAVE TO HISTORY
// =====================================

document.getElementById("saveHistoryBtn")
    .addEventListener("click", () => {

        if (!latestReport) {

            alert("Please analyze an image first.");

            return;
        }

        const history = getHistory();

        const alreadySaved = history.some(item =>
            item.report_id === latestReport.report_id
        );

        if (alreadySaved) {

            alert("This report is already saved.");

            return;
        }

        const condition =
            classInformation[
                latestReport.predicted_class.toUpperCase()
            ];

        const reportToSave = {
            ...latestReport,

            report_id:
                latestReport.report_id || crypto.randomUUID(),

            condition: condition.name
        };

        history.unshift(reportToSave);

        localStorage.setItem(
            HISTORY_KEY,
            JSON.stringify(history)
        );

        updateHistoryUI();

        alert("Analysis report saved successfully!");
    });

// =====================================
// DOWNLOAD REPORT
// =====================================

document.getElementById("downloadBtn")
    .addEventListener("click", () => {

        if (!latestReport) {

            alert("Please analyze an image first.");

            return;
        }

        const condition =
            classInformation[
                latestReport.predicted_class.toUpperCase()
            ];

        const scoreText = Object.entries(
            latestReport.class_scores
        )
            .map(([name, score]) =>
                `${name}: ${Number(score).toFixed(2)}%`
            )
            .join("\n");

        const reportText = `
SKINTRIAGE - SKIN ANALYSIS REPORT

Date: ${latestReport.date}
Image: ${latestReport.file_name}

MODEL PREDICTION
Condition: ${condition.name}
Class: ${latestReport.predicted_class}
Model Confidence: ${Number(latestReport.model_score).toFixed(2)}%

ATTENTION GUIDANCE
${condition.attention}

${condition.attentionText}

CONDITION INFORMATION
${condition.info}

RECOMMENDED ACTIONS
${condition.actions.map((action, index) =>
    `${index + 1}. ${action}`
).join("\n")}

CLASS PROBABILITIES
${scoreText}

IMPORTANT DISCLAIMER
This is an AI-based educational screening result, not a medical diagnosis.
The model may make incorrect predictions. Consult a qualified dermatologist
for clinical evaluation and treatment.
`;

        const blob = new Blob([reportText], {
            type: "text/plain"
        });

        const url = URL.createObjectURL(blob);

        const link = document.createElement("a");

        link.href = url;

        link.download = "SkinTriage_Report.txt";

        document.body.appendChild(link);

        link.click();

        link.remove();

        URL.revokeObjectURL(url);
    });

// =====================================
// INITIALIZE DASHBOARD
// =====================================

async function initializeDashboard() {

    updateDashboardStats();

    updateHistoryUI();

    await getCurrentUser();
}

initializeDashboard();