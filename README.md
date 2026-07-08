# GourmetGuide AI - Food & Nutrition Chatbot

Welcome to your newly designed, fully interactive **GourmetGuide AI** Food & Nutrition Chatbot! The project features a premium, food-themed responsive interface, real food photography assets, and a fully functional integration with Google Gemini AI (both via a secure Python backend or direct browser client-side REST call).

## Key Features

1. **Food Domain Aesthetics**: Transformed the interface with warm, appetizing colors (spicy orange branding, fresh salad green status indicators, and cozy vanilla cream/charcoal backgrounds).
2. **Real Food Photography**: Replaced standard emoji icons with high-resolution food images for Suggestion Cards and the Meal Image Upload Simulator.
3. **Double-Ended API Integration**:
   - **Local Backend Mode**: Running a local server feeds conversations to Gemini AI securely, without exposing your API Key.
   - **Static Fallback Mode (GitHub Pages)**: If hosted statically, users can enter their Gemini API key in the sidebar Settings panel. It calls Gemini directly using browser REST fetch.
   - **Smart Simulator Mode**: If no API key is set and the server is offline, the app falls back to interactive mock guides so it remains usable.
4. **Interactive Cards**: Real AI responses are parsed on-the-fly and rendered as visual nutrition bars, print-ready weekly calendars, recipe checklists, and street food stalls cards.

---

## Getting Started (Local Setup)

### Prerequisites
You only need **Python 3.x** installed. No extra package installations (`npm install`, `pip install`) are required!

### Setup Steps
1. Open the project folder.
2. Open the `.env` file and insert your Google Gemini API Key:
   ```env
   GEMINI_API_KEY=AIzaSy...your_gemini_key_here...
   ```
   *If you don't have an API key, you can get a free one in seconds from [Google AI Studio](https://aistudio.google.com/).*

3. Run the zero-dependency Python server:
   ```bash
   python server.py
   ```
4. Open your browser and navigate to **`http://localhost:3000`**.

---

## Deploying to GitHub Pages (Static Mode)

Since GitHub Pages only hosts static files, your Python backend server won't run there. That is perfectly fine! The chatbot is designed to support client-side operation:

1. Commit your changes and push them to your repository (`manideepkonada-ship-it/chatbot`).
2. Go to your GitHub Pages site.
3. Open the sidebar and click on the **Gemini API Key** button in the footer.
4. Paste your **Gemini API Key** and click **Save Configuration**.
5. Your chatbot will now make direct REST calls to Gemini AI from your browser, rendering real-time food reviews, recipes, and schedules instantly!

---

## Project Structure & Modified Files

- [index.html](file:///C:/Users/birla/.gemini/antigravity/scratch/food-chatbot/index.html): Added settings elements, updated typography, and replaced emoji icons with real images.
- [style.css](file:///C:/Users/birla/.gemini/antigravity/scratch/food-chatbot/style.css): Redesigned variables with warm spice, honey, and garden colors. Added layout rules for images, modal controls, and focus states.
- [app.js](file:///C:/Users/birla/.gemini/antigravity/scratch/food-chatbot/app.js): Programmed secure server-side calls, direct browser API fallback, history tracing, and custom card parser for real AI outputs.
- [server.py](file:///C:/Users/birla/.gemini/antigravity/scratch/food-chatbot/server.py): Zero-dependency Python server that serves pages locally and proxies requests to Gemini securely.
- [.env](file:///C:/Users/birla/.gemini/antigravity/scratch/food-chatbot/.env) & [.env.example](file:///C:/Users/birla/.gemini/antigravity/scratch/food-chatbot/.env.example): Server environment configuration templates.
- **`assets/`**: High-quality generated food photography (`avocado_toast.jpg`, `cheeseburger.jpg`, `buddha_bowl.jpg`, `smoothie_bowl.jpg`, `street_food.jpg`).
