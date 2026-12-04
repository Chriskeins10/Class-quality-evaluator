# 🎓 8x8 Online Class Quality Assessor

An AI-powered multimodal evaluation prototype built for the **Humaniti AI Build Challenge**. It analyzes online children's class recordings across **Transcript, Audio, Video, and Screen Signals**, classifies overall class quality (`Poor`, `Average`, `Good`, or `Excellent`), and provides timestamped, actionable feedback.

## 🧠 How It Works
Instead of relying solely on text transcripts—which miss vocal energy, awkward silences, facial expressions, and slide interactivity—this app uses **Google Gemini (`gemini-3.5-flash-lite` / `gemini-2.5-pro`)** to process video frames and raw audio natively in a single pass:
1. **Transcript (Pedagogy & Dialogue):** Open-ended questioning, concept clarity, and positive reinforcement.
2. **Audio (Tone & Participation):** Teacher vocal warmth, student talk-time ratio, and pacing.
3. **Video (Camera & Body Language):** Teacher expressiveness, props/gestures, and student engagement.
4. **Screen-Signals (Slides & Interactivity):** Slide visual clarity and smooth use of interactive tools.

## 🔒 Child Privacy & Data Handling
* Recordings are processed inside ephemeral `tempfile` directories and wiped immediately after inference.
* Uploaded media assets are purged from Gemini's File API servers in a `finally` cleanup block immediately upon completion.
* No recordings or API keys are stored in this repository.

## 🚀 Local Setup & Usage
1. **Clone the repository:**
   ```bash
   git clone https://github.com<your-username>/<your-repo-name>.git
   cd <your-repo-name>
   ```
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Set your API key and run:**
   ```bash
   export GEMINI_API_KEY="your-google-ai-studio-key"
   streamlit run app.py
   ```
4. Upload a video recording (or paste a shareable Google Drive link), optionally attach a `.vtt` subtitle file for extra dialogue precision, and click **Assess Class Quality**.
