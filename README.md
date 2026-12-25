# AI gaming assistant

An assistant that watches your game through screen sharing, listens to you, and answers out loud with coaching advice. Built with Flask, Socket.IO and the Gemini 2.0 Flash Live API.

I built it during my AI engineering internship at Fakker.AI (May to June 2025). In QA testing, it ran with under 150 ms end-to-end latency across 50+ concurrent sessions.

## What it does

- **Chess coach:** reads the board from your screen and guides your thinking. It suggests a specific move only when it is certain.
- **Football coach:** gives short tactical advice while you play.
- **Voice:** you can talk to it and pick from 8 Gemini voices.

## How it works

1. The browser captures your screen and microphone and sends them to Flask over Socket.IO.
2. Each player gets a separate session, so games don't mix.
3. The session streams the audio and frames to Gemini and plays the spoken answer back.
4. An analyzer also checks the latest frame at a set interval, so advice comes without being asked.

## Run it

You need Python 3.9 or later and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/AliiAssi/multimodal-gaming-assistant.git
cd multimodal-gaming-assistant
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp app/.env.example app/.env   # then add your key
python run.py
```

Then open http://localhost:5001. If the default model is no longer available, set `MODEL` to a current Gemini Live model.

## Where things are

| Path | What it is |
|---|---|
| `app/analysis` | Chess and football analyzers |
| `app/gemini` | Gemini session, prompts and voices |
| `app/socket` | Socket.IO events |
| `docs` | Developer notes and diagrams |

To add a game, write an analyzer in `app/analysis` and list it in `app/gemini/available_analyzers.py`.

## License

[MIT](LICENSE)
