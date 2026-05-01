/**
 * AgriAdvisor Pro — AI Bot & Voice Interface Logic
 * Implements the floating assistant and voice simulation.
 */

const botState = {
    isOpen: false,
    isListening: false
};

/**
 * Handle AI Bot Interactions
 */
function setupBot() {
    const botToggle = document.getElementById('ai-bot-toggle');
    const voiceOverlay = document.getElementById('voice-overlay');

    if (botToggle) {
        botToggle.addEventListener('click', () => {
            // Check if we start voice or open chat
            // For this design system mockup, we toggle the voice UI
            toggleVoiceOverlay();
        });
    }
}

/**
 * Toggle the AI Voice Overlay
 */
function toggleVoiceOverlay() {
    const overlay = document.getElementById('voice-overlay');
    if (!overlay) return;

    botState.isListening = !botState.isListening;
    overlay.style.display = botState.isListening ? 'flex' : 'none';

    if (botState.isListening) {
        console.log(" Voice Interface Active: Listening in Kannada/Hindi/English...");
    } else {
        console.log(" Voice Interface Closed.");
    }
}

/**
 * Stop Listening simulation
 */
function toggleVoiceOutput() {
    toggleVoiceOverlay();
    alert("AI Agri-Bot is processing your voice request... (Simulation mode)");
}

/**
 * Start Detection (Advisor Page)
 */
function startDetection() {
    const issue = document.getElementById('adv-issue');
    const severity = document.getElementById('adv-severity');
    const conf = document.getElementById('adv-conf');

    if (issue) {
        alert(" AI Vision is scanning your crop image...");
        setTimeout(() => {
            issue.innerText = "Leaf Spot (Fungal Action)";
            severity.innerText = "Severity: High";
            conf.innerText = "96.5% (Gemini Vision Core)";
            alert(" Diagnosis Complete. Check the Analysis Feed for the verified organic solution.");
        }, 1500);
    } else {
        alert("Starting AI Diagnosis...");
    }
}

// Initialize on load
document.addEventListener('DOMContentLoaded', () => {
    setupBot();
});
