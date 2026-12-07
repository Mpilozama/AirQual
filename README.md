# AirQual

**Exposing the invisible inequality in the air we breathe.**

AirQual is an environmental data project exploring air quality and monitoring coverage across South Africa. It brings together data from multiple environmental APIs to help users understand local air quality, explore carbon footprints, and identify gaps in publicly accessible monitoring networks.

South Africa has more than 200 reference-grade monitoring records listed in OpenAQ. Yet the existence of monitoring stations does not necessarily mean that they are active, measuring PM2.5, or publishing accessible data.

This project asks a simple question:

**Who is actually being measured?**

---

## 🚩 The Problem: Not Just a Monitoring Gap, but a Monitoring Maintenance Gap

Discussions about air quality often focus on the need for more monitoring stations. However, the availability of monitoring infrastructure is only part of the problem. Stations also need to remain operational, measure relevant pollutants, and make their data accessible.

According to the OpenAQ data retrieved and analysed by this project's pipeline:

- **221 reference-grade monitoring records** were identified across South Africa.
- Only **131 were reporting PM2.5 data and considered active** within the pipeline's 30-day activity window.
- **George**, a city with approximately 200,000 residents, has five reference-grade monitors in the dataset. All five stopped reporting between 2023 and 2024. The nearest working monitor identified by the analysis was approximately 110 km away.
- **AirQo**, a low-cost monitoring network providing publicly accessible readings, had 21 monitors listed in South Africa, with 18 located in Gauteng.
- Four provinces had no AirQo monitors in the dataset: Limpopo, Mpumalanga, Eastern Cape, and Northern Cape.
- **WAQI** returned no ground-monitoring station within 15 km of either Soweto or Sandton in the comparison performed by the project.

These findings are based on the monitoring networks and API records available to this project. They should not be interpreted as a complete inventory of every monitoring station operating in South Africa.

The issue is not necessarily that monitoring infrastructure does not exist. It is also about whether that infrastructure remains operational, what it measures, and whether the resulting information is accessible.

---

## 💡 The Solution

AirQual is an environmental data exploration and monitoring coverage tool.

Users can enter a location and explore:

- **Air quality information:** PM2.5 and ozone information, with clear labels identifying whether values come from ground measurements or atmospheric models.
- **Monitoring availability:** An indication of whether the networks queried by the application have monitoring coverage near a location.
- **Nearest monitoring stations:** Station names, distances, network information, and reporting status where available.
- **Carbon footprint estimates:** Daily CO₂-equivalent estimates based on transport, diet, and household energy habits.
- **Environmental context:** AI-generated health context and future scenarios covering 2030–2100, clearly distinguished from measured environmental data.

Every reading is associated with its source and measurement type where available.

When reliable ground measurements are unavailable, the application distinguishes model estimates from actual measurements rather than presenting them as equivalent.

---

## 📊 The Evidence

The following figures come from the project's data pipeline and the API datasets available when the analysis was performed.

| Metric | Value | Source |
|---|---:|---|
| South African reference-grade monitoring records | **221** | OpenAQ |
| Reference-grade monitors active within the last 30 days | **131** | OpenAQ |
| AirQo monitors listed in South Africa | **21** | AirQo |
| AirQo monitors in Gauteng | **18** | AirQo |
| Provinces with no AirQo monitors in the dataset | **4** | AirQo |
| George reference monitors identified | **5** | OpenAQ |
| George reference monitors no longer reporting | **5** | OpenAQ |
| Distance to nearest working monitor from George | **110 km** | OpenAQ |

The figures are based on the project's retrieved datasets and may change as monitoring networks update their records.

### Reproducing the analysis

The coverage report can be generated using:

```bash
python -m pipeline.coverage_report
```

To refresh the monitoring datasets:

```bash
python -m pipeline.sync_openaq_sites
python -m pipeline.sync_airqo_sites
```

---

## ⚙️ How It Works

AirQual combines external environmental data sources, backend calculations, geospatial analysis, and AI-generated explanations.

### 1. Data retrieval

The application integrates four primary environmental data sources:

- **Open-Meteo:** Geocoding and air-quality information, including CAMS atmospheric model estimates for PM2.5 and ozone.
- **AirQo API:** Low-cost ground-monitor readings across African cities.
- **WAQI (World Air Quality Index Project):** Nearest-station lookups using geographic coordinates.
- **OpenAQ:** Monitoring station information and reporting activity for South African reference-grade monitoring networks.

### 2. Personal carbon-footprint calculations

A Flask backend calculates daily CO₂-equivalent estimates using information about:

- Transport habits.
- Diet.
- Household energy consumption.

### 3. AI narrative engine

Google Gemini is integrated to generate environmental context, health-related explanations, and future scenarios.

The generated content includes a 2030 forecast and alternative future scenarios extending towards 2100.

These outputs are treated as AI-generated interpretations, not scientific predictions or measured environmental outcomes.

### 4. Data reliability and source labelling

The application distinguishes between three reading types:

- `model` — values obtained from atmospheric models.
- `measured` — readings obtained from ground-monitoring stations.
- `unavailable` — when the required data cannot be retrieved.

The application also avoids presenting distant monitoring readings as though they represent the air quality at the requested location.

For example, a ground monitor located 30 km away may be displayed as a nearby reference point rather than as a direct measurement of the requested location.

---

## 🛠️ Tech Stack

| Category | Technology |
|---|---|
| Language | Python 3.12 |
| Backend framework | Flask |
| AI integration | Google Gemini API |
| Environmental APIs | Open-Meteo, AirQo, WAQI, OpenAQ |
| Database | SQLite |
| Data storage | CSV snapshots |
| Frontend | HTML5, CSS3, JavaScript |
| Mapping | Leaflet |
| Geospatial calculations | Coordinate-based distance calculations |
| Environment management | python-dotenv |

---

## 🏃 Installation and Setup

### Prerequisites

- Python 3.12
- Git
- API credentials for the services used by the application

### 1. Clone the repository

```bash
git clone https://github.com/Mpilozama/AirQual.git
cd AirQual
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**Linux / macOS**

```bash
source venv/bin/activate
```

**Windows**

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GOOGLE_API_KEY=your_gemini_key
WAQI_TOKEN=your_waqi_token
AIRQO_TOKEN=your_airqo_token
OPENAQ_API_KEY=your_openaq_key
GEMINI_MODEL=gemini-2.5-flash
```

Replace the placeholder values with your own API credentials.

Keep your `.env` file private. Never commit API keys or other credentials to GitHub.

### 5. Initialise the monitoring datasets

```bash
python -m pipeline.sync_airqo_sites
python -m pipeline.sync_openaq_sites
python -m pipeline.coverage_report
```

### 6. Run the ingestion pipeline

```bash
python -m pipeline.ingest
```

### 7. Start the application

```bash
python app.py
```

Open the application in your browser:

```text
http://localhost:5000
```

---

## 📁 Project Structure

```text
AirQual/
│
├── app.py
│
├── data/
│   ├── locations.json
│   ├── airqo_sites.json
│   ├── openaq_sites.json
│   ├── za_coverage.json
│   ├── readings.db
│   └── snapshots/
│
├── pipeline/
│   ├── ingest.py
│   ├── snapshot.py
│   ├── sync_airqo_sites.py
│   ├── sync_openaq_sites.py
│   ├── coverage_report.py
│   └── airqo_explore.py
│
├── templates/
│   ├── index.html
│   ├── footprint.html
│   └── coverage.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
│
├── utils/
│   ├── ai_functions.py
│   └── stations.py
│
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

### Key components

| Component | Responsibility |
|---|---|
| `app.py` | Flask application and routes |
| `pipeline/ingest.py` | Retrieves and stores environmental readings |
| `pipeline/snapshot.py` | Creates daily CSV snapshots |
| `pipeline/coverage_report.py` | Analyses monitoring coverage |
| `pipeline/sync_airqo_sites.py` | Retrieves AirQo monitoring locations |
| `pipeline/sync_openaq_sites.py` | Retrieves OpenAQ monitoring locations |
| `utils/ai_functions.py` | Environmental calculations and Gemini integration |
| `utils/stations.py` | Monitoring station lookups and geospatial distance calculations |
| `templates/` | Application pages |
| `static/` | Frontend styles and JavaScript |

The SQLite database and generated data files are managed separately from the application source code where configured in `.gitignore`.

---

## 🔍 What This Project Does Not Claim

Data reliability matters, particularly when environmental information is used to understand potential health and community impacts.

AirQual is designed with several limitations in mind.

### 1. Monitoring coverage is not the same as total monitoring availability

A location being uncovered by the networks queried in this application does not mean that no monitoring takes place there.

Government, private, academic, and other monitoring networks may exist outside the APIs integrated into AirQual.

### 2. Model estimates are not ground measurements

Open-Meteo provides CAMS atmospheric model estimates at approximately 11–45 km resolution.

These estimates are useful for understanding broader atmospheric conditions but cannot reliably describe every neighbourhood's air quality.

Where nearby ground-monitor readings are available, they are displayed separately.

### 3. Installed monitors are not necessarily active monitors

A monitoring station can exist in a dataset without currently reporting useful readings.

AirQual's coverage analysis uses a 30-day activity window to distinguish recently reporting monitors from stations that may be offline or stale.

### 4. AI-generated scenarios are not scientific forecasts

Google Gemini generates environmental context and future scenarios using available information.

These outputs are interpretations generated by an AI model. They should not be treated as validated scientific predictions or substitutes for environmental modelling.

### 5. API coverage is not a complete representation of South Africa

The findings depend on the availability, accuracy, and reporting behaviour of the integrated data providers.

API records may change, and different networks may use different definitions of station activity and measurement availability.

---

## 🚧 Limitations and Future Work

AirQual is an ongoing project, and there are several areas I would like to improve.

- **Map rendering:** The `/coverage` page has a known map-rendering issue involving Leaflet container sizing and/or OpenStreetMap tile availability.
- **Alternative map tiles:** Investigate fallback tile providers such as Carto or MapTiler for environments where OpenStreetMap tiles are unavailable.
- **Historical analysis:** Daily CSV snapshots are being collected. A dedicated `/history` page with per-monitor time-series visualisations is a planned improvement.
- **Expanded geographic coverage:** The monitoring coverage report currently focuses on 15 South African cities. Extending the analysis to other African countries is a potential next step.
- **Additional monitoring networks:** Direct SAAQIS integration could improve the completeness of South African monitoring coverage analysis beyond the OpenAQ records currently queried.
- **Environmental inequality analysis:** Investigate whether monitoring stations are distributed differently across communities with different socioeconomic conditions.
- **Automated data pipeline:** Further develop the ingestion process into a scheduled pipeline for regular data collection and historical monitoring analysis.

---

## 📚 Data Sources

AirQual uses data and services provided by:

- [OpenAQ](https://openaq.org/) — Open air-quality data and monitoring station information.
- [AirQo](https://airqo.net/) — Air-quality monitoring and data across Africa.
- [WAQI](https://aqicn.org/) — World Air Quality Index and station information.
- [Open-Meteo](https://open-meteo.com/) — Weather, geocoding and atmospheric model data.
- [Google Gemini](https://ai.google.dev/) — AI-generated environmental context and scenarios.

Each provider has its own data coverage, reporting behaviour and limitations. Refer to the respective providers for their data and API documentation.

---

## 🤝 Feedback and Contributions

AirQual is an open-source project, and feedback is welcome.

I'm particularly interested in hearing from people working in:

- Environmental technology.
- Air-quality monitoring.
- Data engineering.
- Geospatial systems.
- Environmental data analysis.
- Open-data initiatives.

Suggestions, bug reports and contributions are welcome through GitHub Issues and Pull Requests.

---

## 📄 License

This project is licensed under the MIT License. See [LICENSE](LICENSE) for details.

---

**Built for the 2030 AI Challenge | 2026**

*Air-quality data from Open-Meteo, AirQo, WAQI and OpenAQ. AI-generated environmental context by Google Gemini.*