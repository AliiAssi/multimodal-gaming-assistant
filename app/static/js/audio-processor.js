/**
 * Audio processing utilities for handling audio input and output
 */

// Audio processing variables
let audioContext = null;
let audioInputContext = null;
let processor = null;
let workletNode = null;
let pcmData = [];
let interval = null;
let initialized = false;

/**
 * Initialize audio worklet for audio playback
 * @returns {Promise<boolean>} Whether initialization was successful
 */
async function initializeAudioContext() {
    if (initialized) return true;

    audioInputContext = new (window.AudioContext || window.webkitAudioContext)({
        sampleRate: 24000
    });
    
    try {
        await audioInputContext.audioWorklet.addModule("/static/js/pcm-processor.js");
        workletNode = new AudioWorkletNode(audioInputContext, "pcm-processor");
        workletNode.connect(audioInputContext.destination);
        initialized = true;
        return true;
    } catch (err) {
        console.error("Error initializing audio worklet:", err);
        return false;
    }
}

/**
 * Start audio input capture
 * @returns {Promise<boolean>} Whether audio capture was successfully started
 */
async function startAudioInput() {
    updateMicrophoneStatus('Requesting...', 'connecting');
    
    try {
        audioContext = new AudioContext({
            sampleRate: 16000,
        });

        audioStream = await navigator.mediaDevices.getUserMedia({
            audio: {
                channelCount: 1,
                sampleRate: 16000,
                echoCancellation: true,
                noiseSuppression: true,
            },
        });

        const source = audioContext.createMediaStreamSource(audioStream);
        processor = audioContext.createScriptProcessor(4096, 1, 1);

        processor.onaudioprocess = (e) => {
            const inputData = e.inputBuffer.getChannelData(0);
            const pcm16 = new Int16Array(inputData.length);
            for (let i = 0; i < inputData.length; i++) {
                pcm16[i] = inputData[i] * 0x7fff;
            }
            pcmData.push(...pcm16);
        };

        source.connect(processor);
        processor.connect(audioContext.destination);

        interval = setInterval(recordChunk, 3000);
        updateMicrophoneStatus('Active', 'listening');
        return true;
    } catch (error) {
        console.error("Error starting audio input:", error);
        updateMicrophoneStatus('Access Denied', 'disconnected');
        return false;
    }
}

/**
 * Stop audio input capture
 */
function stopAudioInput() {
    if (processor) {
        processor.disconnect();
    }
    
    if (audioContext) {
        audioContext.close();
    }
    
    if (audioStream) {
        audioStream.getTracks().forEach(track => track.stop());
    }

    clearInterval(interval);
    updateMicrophoneStatus('Not Active', 'disconnected');
}

/**
 * Record a chunk of audio and send it to the server
 */
function recordChunk() {
    if (pcmData.length === 0) return;
    
    const buffer = new ArrayBuffer(pcmData.length * 2);
    const view = new DataView(buffer);
    pcmData.forEach((value, index) => {
        view.setInt16(index * 2, value, true);
    });

    const base64 = btoa(
        String.fromCharCode.apply(null, new Uint8Array(buffer))
    );

    sendVoiceMessage(base64);
    pcmData = [];
}

/**
 * Convert Base64 string to ArrayBuffer
 * @param {string} base64 - Base64 encoded string
 * @returns {ArrayBuffer} Decoded array buffer
 */
function base64ToArrayBuffer(base64) {
    const binaryString = window.atob(base64);
    const bytes = new Uint8Array(binaryString.length);
    for (let i = 0; i < binaryString.length; i++) {
        bytes[i] = binaryString.charCodeAt(i);
    }
    return bytes.buffer;
}

/**
 * Convert PCM16LE to Float32 format
 * @param {ArrayBuffer} pcmData - PCM audio data
 * @returns {Float32Array} Float32 formatted audio data
 */
function convertPCM16LEToFloat32(pcmData) {
    const inputArray = new Int16Array(pcmData);
    const float32Array = new Float32Array(inputArray.length);

    for (let i = 0; i < inputArray.length; i++) {
        float32Array[i] = inputArray[i] / 32768;
    }

    return float32Array;
}

/**
 * Process and play received audio chunk
 * @param {string} base64AudioChunk - Base64 encoded audio data
 */
async function injestAudioChuckToPlay(base64AudioChunk) {
    try {
        if (!initialized) {
            await initializeAudioContext();
        }
        
        if (audioInputContext.state === "suspended") {
            await audioInputContext.resume();
        }
        
        const arrayBuffer = base64ToArrayBuffer(base64AudioChunk);
        const float32Data = convertPCM16LEToFloat32(arrayBuffer);

        workletNode.port.postMessage(float32Data);
    } catch (error) {
        console.error("Error processing audio chunk:", error);
    }
}