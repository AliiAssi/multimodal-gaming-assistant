/**
 * Main application script
 */

// DOM Elements
const videoElement = document.getElementById("videoElement");
const canvasElement = document.getElementById("canvasElement");
const startSessionBtn = document.getElementById("startSessionBtn");
const stopSessionBtn = document.getElementById("stopSessionBtn");
const connectionStatus = document.getElementById("connectionStatus");
const microphoneStatus = document.getElementById("microphoneStatus");
const screenShareStatus = document.getElementById("screenShareStatus");
const gameTypeSelect = document.getElementById("game-type");
const voiceNameSelect = document.getElementById("voice-name");

// Session state
let isSessionActive = false;
let microphoneEnabled = true; // New flag to track if microphone should be used

// Initialize canvas context
context = canvasElement.getContext("2d");

/**
 * Update UI status elements
 */
function updateConnectionStatus(status, state) {
    connectionStatus.textContent = status;
    connectionStatus.className = `status-indicator status-${state}`;
}

function updateMicrophoneStatus(status, state) {
    microphoneStatus.textContent = status;
    microphoneStatus.className = `status-indicator status-${state}`;
}

function updateScreenShareStatus(status, state) {
    screenShareStatus.textContent = status;
    screenShareStatus.className = `status-indicator status-${state}`;
}

/**
 * Show/Hide select controls based on session state
 */
function toggleSelectControls(show) {
    if (gameTypeSelect && voiceNameSelect) {
        gameTypeSelect.style.display = show ? 'block' : 'block';
        voiceNameSelect.style.display = show ? 'block' : 'block';
    }
}

/**
 * Start application session
 */
async function startSession() {
    if (isSessionActive) return;
    
    // Show select controls when session starts
    toggleSelectControls(true);
    
    // Initialize socket if not already done
    if (!socket) {
        initializeSocket();
        // Wait for connection
        await new Promise(resolve => {
            const checkInterval = setInterval(() => {
                if (socket && socket.connected) {
                    clearInterval(checkInterval);
                    resolve();
                }
            }, 100);
        });
    }
    
    // Initialize audio worklet for playback
    await initializeAudioContext();
    
    // Start screen sharing
    const screenSuccess = await startScreenShare();
    if (!screenSuccess) {
        alert("Screen sharing is required for this application to work.");
        // Hide select controls if session fails to start
        toggleSelectControls(false);
        return;
    }
    
    // Try to start audio input, but continue even if it fails
    if (microphoneEnabled) {
        const audioSuccess = await startAudioInput();
        if (!audioSuccess) {
            console.log("Microphone access failed, continuing without audio input");
            updateMicrophoneStatus('Not Available', 'disconnected');
        }
    } else {
        updateMicrophoneStatus('Disabled', 'disconnected');
    }
    
    // Setup regular screen capture and sending
    setupScreenOnlyMessages();
    
    // Update UI
    startSessionBtn.disabled = true;
    stopSessionBtn.disabled = false;
    isSessionActive = true;
}

/**
 * Set up regular sending of screen captures when microphone is not available
 */
function setupScreenOnlyMessages() {
    if (!window.screenMessageInterval) {
        window.screenMessageInterval = setInterval(() => {
            if (isSessionActive && currentFrameB64) {
                sendScreenOnlyMessage();
            }
        }, 3000);
    }
}

/**
 * End application session
 */
function endSession() {
    stopAudioInput();
    stopScreenShare();
    
    if (socket) {
        socket.disconnect();
    }
    
    if (window.screenMessageInterval) {
        clearInterval(window.screenMessageInterval);
        window.screenMessageInterval = null;
    }
    
    // Hide select controls when session ends
    toggleSelectControls(false);
    
    // Update UI
    startSessionBtn.disabled = false;
    stopSessionBtn.disabled = true;
    isSessionActive = false;
}

// Toggle microphone usage
function toggleMicrophone() {
    microphoneEnabled = !microphoneEnabled;
    const status = microphoneEnabled ? 'Enabled' : 'Disabled';
    const state = microphoneEnabled ? 'ready' : 'disconnected';
    updateMicrophoneStatus(status, state);
    
    if (isSessionActive) {
        if (microphoneEnabled) {
            startAudioInput();
        } else {
            stopAudioInput();
        }
    }
}

// Event listeners
startSessionBtn.addEventListener('click', startSession);
stopSessionBtn.addEventListener('click', endSession);

// Initialize connection but wait for user to start session
document.addEventListener('DOMContentLoaded', () => {
    initializeSocket();
    // Hide select controls initially
    toggleSelectControls(false);
});

document.getElementById("voice-name").addEventListener("change", function () {
    const selectedValue = this.value;
    // You can call a function here
    handleVoiceSelection(selectedValue);
});
document.getElementById("game-type").addEventListener("change", function () {
    const selectedValue = this.value;
    // You can call a function here
    handleAnalyzerSelection(selectedValue);
});

function handleVoiceSelection(value) {
    // Send the selected voice to the server
    if (socket) {
        const payload = {
        voice_name_index: value,
        analyzer_index: document.getElementById("game-type").value,
        };
        socket.emit('voice_name', payload);
        console.log("Sent voice name");
    }
}
function handleAnalyzerSelection(value) {
    // Send the selected analyzer index to the server
    if (socket) {
        const payload = {
            analyzer_index: value,
            voice_name_index: document.getElementById("voice-name").value,
        };
        socket.emit('analyzer_index', payload);
        console.log("Sent analyzer index");
    }
}