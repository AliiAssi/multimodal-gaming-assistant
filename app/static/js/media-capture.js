/**
 * Media capture utilities for screen and audio
 */

// Variables for media capture
let videoStream = null;
let audioStream = null;
let context = null;
let currentFrameB64 = null;

// At the top of your file
let captureInterval = 3000;
let captureIntervalId = null;

// Replace your setInterval with this
function startCaptureInterval() {
    captureIntervalId = setInterval(() => {
        const start = performance.now();
        captureImage();
        
        // Measure how long the processing took
        const processingTime = performance.now() - start;
        
        // Adjust interval based on processing time
        if (processingTime > 1000) {
            // If processing is slow, increase the interval
            captureInterval = Math.min(captureInterval + 500, 5000);
            resetCaptureInterval();
        } else if (processingTime < 200 && captureInterval > 1500) {
            // If processing is fast, gradually decrease the interval
            captureInterval = Math.max(captureInterval - 300, 1500);
            resetCaptureInterval();
        }
    }, captureInterval);
}

function resetCaptureInterval() {
    clearInterval(captureIntervalId);
    startCaptureInterval();
}

/**
 * Start screen sharing
 * @returns {Promise<boolean>} Whether screen sharing was successfully started
 */
async function startScreenShare() {
    try {
        updateScreenShareStatus('Requesting...', 'connecting');
        videoStream = await navigator.mediaDevices.getDisplayMedia({
            video: {
                width: { ideal: 1280 },
                height: { ideal: 720 },
                frameRate : {max: 5},
            },
        });

        videoElement.srcObject = videoStream;
        await new Promise(resolve => {
            videoElement.onloadedmetadata = () => {
                console.log("Video loaded metadata");
                resolve();
            }
        });
        
        // Set up screen capture interval
        startCaptureInterval();

        updateScreenShareStatus('Active', 'ready');
        
        // Listen for the end of screen sharing
        videoStream.getVideoTracks()[0].addEventListener('ended', () => {
            updateScreenShareStatus('Ended', 'disconnected');
            if (isSessionActive) {
                endSession();
            }
        });

        return true;
    } catch (err) {
        console.error("Error accessing the screen: ", err);
        updateScreenShareStatus('Access Denied', 'disconnected');
        return false;
    }
}

/**
 * Capture an image from the video stream
 */
function captureImage() {
    if (videoStream && videoElement.videoWidth > 0 && videoElement.videoHeight > 0) {
        canvasElement.width = videoElement.videoWidth;
        canvasElement.height = videoElement.videoHeight;
        context.drawImage(videoElement, 0, 0, canvasElement.width, canvasElement.height);
        const imageData = canvasElement.toDataURL("image/jpeg", 0.6).split(",")[1].trim();
        currentFrameB64 = imageData;
    }
}

/**
 * Stop screen sharing
 */
function stopScreenShare() {
    if (videoStream) {
        videoStream.getTracks().forEach(track => track.stop());
    }

    if (captureIntervalId) {
        clearInterval(captureIntervalId);
        captureIntervalId = null;
    }
    
    videoElement.srcObject = null;
    updateScreenShareStatus('Not Active', 'disconnected');
}