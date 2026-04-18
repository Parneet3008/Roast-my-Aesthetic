# 🔥 Roast My Aesthetic

> Drop your moodboard. Get diagnosed. Receive a meme. Touch grass.

AI-powered aesthetic roasting app that analyzes your room, outfit, or desktop and delivers a brutally honest (but fun) diagnosis.

## Features

- 📸 **Image Upload** — Drop up to 6 images of your aesthetic
- ✍️ **Text Mode** — Describe your vibe if you're camera shy
- 🎚️ **Intensity Slider** — From gentle nudge to unhinged chaos
- 🤖 **AI Analysis** — Powered by Google Gemini Vision API
- 🏆 **Hall of Fame** — Community leaderboard of the best roasts
- 🔐 **Auth** — Sign up to save and share your roasts

## Tech Stack

- **Backend**: Python FastAPI + SQLite
- **Frontend**: Vanilla HTML/CSS/JS
- **AI**: Google Gemini 2.0 Flash (Vision)
- **Auth**: JWT tokens + bcrypt

## Quick Start

### 1. Get a Gemini API Key (free)
Visit [Google AI Studio](https://aistudio.google.com/app/apikey) and create a key.

### 2. Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Add your API key to .env
# Edit .env and replace 'your_gemini_api_key_here' with your actual key
```

### 3. Run
```bash
cd backend
python main.py
```

Open **http://localhost:8000** in your browser. That's it! 🎉

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/roast` | POST | Analyze aesthetic, get AI roast |
| `/api/auth/signup` | POST | Create account |
| `/api/auth/login` | POST | Login |
| `/api/hall-of-fame` | GET | List published roasts |
| `/api/hall-of-fame/publish` | POST | Publish a roast |
| `/api/hall-of-fame/{id}/vote` | POST | Vote on a roast |
| `/api/health` | GET | Health check |

## License

MIT
