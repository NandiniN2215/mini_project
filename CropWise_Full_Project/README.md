# CropWise — Full Working Local Project

CropWise is a bilingual (English/Kannada) agriculture web app with a React/Vite frontend and Flask API.

## What works immediately
- Dashboard with weather, crop recommendations, soil health tips, crop library, and saved reports.
- Weather from Open-Meteo (no API key required); use the browser location permission button to fetch for your current device GPS latitude/longitude. Until location is granted, the API falls back to its default demo coordinates.
- Crop advisor inputs include place/village, soil type, farm area in acres, irrigation type, soil pH, NPK, rainfall, and temperature. The transparent rule-based ranking uses soil pH, weather, NPK, selected soil type, and irrigation type. Place is recorded for context but is not geocoded; acreage is recorded for the farm plan and is not treated as a crop-suitability signal. This is not a trained ML model.
- Leaf photo upload plus a live camera preview and Take Photo button using browser camera permission. **Actual AI diagnosis still requires a configured Hugging Face Inference API token/model**; without it the app clearly says diagnosis is not configured and does not invent a disease.
- APMC/mandi market search using data.gov.in. **Live prices require a data.gov.in API key and a valid resource ID**.
- Voice assistant controls on every page using browser speech synthesis and (where supported) speech recognition.
- English/Kannada UI toggle.
- SQLite storage for saved reports.
- Health endpoint and API errors surfaced clearly.

## Requirements
- Python 3.10+
- Node.js 18+
- Internet connection for weather, live market data, and configured AI model.

## Windows setup (PowerShell)
Open two VS Code terminals from the project root.

### Terminal 1 — backend
```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```
If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal and activate again.

### Terminal 2 — frontend
```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```
Open the exact `Local` URL Vite prints (usually `http://localhost:5173`). Do not assume it is 5174; use the printed port.

## macOS/Linux setup
Backend:
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```
Frontend:
```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

## Optional integrations (credentials required)

### Live mandi/APMC prices
1. Get an API key from https://data.gov.in/.
2. Find the correct AGMARKNET/mandi dataset resource ID in the dataset page/API docs.
3. Put the values in `backend/.env`:
```env
DATA_GOV_IN_API_KEY=your_key
DATA_GOV_IN_RESOURCE_ID=your_resource_id
```
Restart Flask. If the resource ID is incorrect or the API is unavailable, the app reports the problem instead of showing fake live prices.

### AI crop disease analysis
1. Configure a Hugging Face Inference API token and a model that supports image classification / plant disease labels.
2. Set `HF_API_TOKEN` and `HF_IMAGE_MODEL` in `backend/.env`. Model availability and provider access can vary; check the selected model's current inference support.
3. Restart Flask. If the model is not configured or rejects inference, the app reports that clearly.
4. Never use a model's output as a substitute for local agricultural expert advice. For pesticide treatment, follow product labels and local agricultural extension guidance.

## Useful endpoints
- `GET http://localhost:5000/api/health`
- `GET http://localhost:5000/api/weather?lat=15.85&lon=75.72`
- `POST http://localhost:5000/api/recommend` with JSON soil/weather fields
- `POST http://localhost:5000/api/disease/analyze` multipart field `image`
- `GET http://localhost:5000/api/market?commodity=Tomato&state=Karnataka`
- `GET/POST http://localhost:5000/api/reports`

## Important transparency
This is a working local application with usable weather, crop recommendations, crop library, reporting, and voice/UI features. It is not a certified agronomy product. The recommendation engine is a transparent rule-based baseline, not a trained ML model. True disease diagnosis and official live mandi prices depend on external services and credentials as described above.

## Updated feature notes (October 2026)

- The voice assistant now gives different contextual answers for greetings, weather, current crop recommendations, soil inputs, disease results, market searches, and saved reports. It uses browser speech recognition/speech synthesis and local intent logic; it is **not** a general-purpose LLM chat bot.
- Crop recommendations include broad rule-based adjustments for soil type and irrigation, plus pH, weather and NPK screening. The returned match percentage is a relative ranking score, not a calibrated probability or yield prediction. Farm acreage is carried into each result as context; location is not geocoded.
- Saved reports render farm/soil metrics and crop recommendations as readable cards, support plant-health and market reports, and format Print / Save PDF output as sections and tables instead of a raw JSON dump. Market records are shown only when retrieved from the configured official data source.
- Disease checks show model-dependent guidance only after a real configured image-classification model returns a label. No offline image-based disease diagnosis is claimed.
- Weather uses Open-Meteo. On the dashboard, click **Use My Location** and grant browser location permission to request current device coordinates. If you do not grant permission, the initial view uses the fallback coordinates documented in `backend/app.py`.

### Integrations that need credentials

Real AI image diagnosis needs `HF_API_TOKEN` and a compatible image classification model in `HF_IMAGE_MODEL` in `backend/.env`. Live official mandi prices need a valid `DATA_GOV_IN_API_KEY` and a matching `DATA_GOV_IN_RESOURCE_ID`. These are third-party credentials and cannot be generated or configured on a user's behalf by this source package. If they are missing, the app reports that the integration is not configured rather than inventing a diagnosis or a market price.

### Verification status for this package

- Python syntax check: passed after edits.
- Backend unit tests: could not run in the packaging environment because Flask is not installed.
- Frontend build: not verified in this environment. Run the setup steps above on a machine with internet access, then test the endpoints locally. Do not consider external AI/market integrations verified until they return real data in your environment.

## Official farmer resources added

- Karnataka ReMS market-price information: https://www.remsl.in/
- e-NAM / AGMARKNET price dashboard: https://www.enam.gov.in/web/dashboard/agmarknet
- Karnataka Open Government Data mandi-price dataset: https://karnataka.data.gov.in/catalog/current-daily-price-various-commodities-various-markets-mandi
- Soil Health Card portal: https://soilhealth.dac.gov.in/
- Karnataka Agriculture Department laboratory information: https://www.india.gov.in/category/infrastructure-industries/subcategory/agri-industries/details/agricultural-laboratories-of-karnataka-state-department-of-agriculture

## Important integration limits

The official market links are available in the UI even if API credentials are absent. The app's in-app live mandi search still needs a valid data.gov.in API key and matching resource ID. The disease endpoint can show cause/prevention/next-step guidance only after a configured image-classification model returns a label; set `HF_API_TOKEN` and `HF_IMAGE_MODEL` in `backend/.env`. This project does not include secret API credentials, and no AI diagnosis or live market result should be treated as configured until verified at runtime. Disease guidance is general and is not a pesticide prescription.

The crop advisor is a transparent rule-based baseline, not a trained crop-yield ML model. For fertilizer quantities and soil amendments, use a Soil Health Card / recognised lab report and local agricultural extension advice.
