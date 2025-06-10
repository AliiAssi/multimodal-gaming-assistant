from google.genai import types

voice_name_map = {
    0: "Puck",
    1: "Charon",
    2: "Kore",
    3: "Fenrir",
    4: "Aoede",
    5: "Leda",
    6: "Orus",
    7: "Zephyr",
}

def speech_config(voice_name_index: int):
    """Returns the configuration for Gemini speech synthesis."""
    print(f"Using voice name index: {voice_name_index}")
    if voice_name_index not in voice_name_map:
        voice_name_index = 0  
    return types.SpeechConfig(
        voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_name_map[voice_name_index]),
        ),
    )

context_window_compression=( 
    # reference: https://ai.google.dev/gemini-api/docs/live#context-window-compression
    # Why? to allow for more context in the conversation
    # How? by compressing the context window
    # So the technique? by using a sliding window
    # Goal: to allow for longer sessions with more context
    types.ContextWindowCompressionConfig(
        sliding_window=types.SlidingWindow(),
    )
)

