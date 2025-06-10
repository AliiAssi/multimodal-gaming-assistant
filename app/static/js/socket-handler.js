// Global socket variable
let socket = null;

/**
 * Initialize WebSocket connection
 */
function initializeSocket() {
    socket = io(); // by default: connects to the same host that serves the page

    socket.on('connect', () => {
        console.log('Connected to server');
        updateConnectionStatus('Connected', 'ready');
        sendInitialSetupMessage();
    });

    socket.on('disconnect', () => {
        console.log('Disconnected from server');
        updateConnectionStatus('Disconnected', 'disconnected');
    });

    socket.on('message', (data) => {
        console.log('Received message:', data);
        if (data.audio) {
            injestAudioChuckToPlay(data.audio);
        }
    });
    
    socket.on('status', (data) => {
        if (data.status) {
            console.log('Status update:', data.status);
        }
    });
}

/**
 * Send initial setup message to configure the server
 */
function sendInitialSetupMessage() {
    console.log("Sending setup message");
    const setup_client_message = {
        setup: {
            generation_config: { response_modalities: ["AUDIO"] },
        },
    };

    socket.emit('setup', setup_client_message);
}

/**
 * Send voice and screen data to the server
 * @param {string} b64PCM - Base64 encoded PCM audio data
 */
function sendVoiceMessage(b64PCM) {
    if (!currentFrameB64 || !isSessionActive) return;
    
    const payload = {
        realtime_input: {
            media_chunks: [{
                mime_type: "audio/pcm",
                data: b64PCM,
            },
            {
                mime_type: "image/jpeg",
                data: currentFrameB64,
            }],
        },
    };

    socket.emit('message', payload);
    console.log("Sent voice and screen data");
}

/**
 * Send only screen data to the server when microphone is not available
 */
function sendScreenOnlyMessage() {
    if (!currentFrameB64 || !isSessionActive) return;
    
    const payload = {
        realtime_input: {
            media_chunks: [{
                mime_type: "image/jpeg",
                data: currentFrameB64,
            }],
        },
    };

    socket.emit('message', payload);
    console.log("Sent screen-only data");
}
