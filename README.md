# Vertical Demand Graph

[![Python](https://img.shields.io/badge/Python-3.x-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.129.0-009688.svg)](https://fastapi.tiangolo.com)
[![MongoDB](https://img.shields.io/badge/MongoDB-Motor_Async-47A248.svg)](https://mongodb.com)
[![Alpine.js](https://img.shields.io/badge/Alpine.js-3.x-8BC0D0.svg)](https://alpinejs.dev)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Short Description
The Vertical Demand Graph is a real-time hiring intent and market trend analysis system. It aggregates job data, extracts specific technical skills using a custom ontology, and surfaces trending technologies and high-growth companies.

---

## Demo / Screenshot
![Dashboard Screenshot Placeholder](https://via.placeholder.com/800x400?text=Dashboard+Screenshot)

---

## Features
* **Real-Time Intent Signals:** Tracks and calculates hiring intent signals based on job postings.
* **Skill Extraction Engine:** Leverages a configurable ontology to accurately extract and categorize technical skills from raw text descriptions.
* **Market Trends Dashboard:** Provides an interactive, real-time overview of the most demanded skills across different tech categories.
* **REST API:** Serves structured data via FastAPI for seamless integration.
* **Async MongoDB Integration:** Uses the Motor async driver for high-performance, non-blocking database operations.

---

## Tech Stack
* **Backend:** Python, FastAPI, Motor (Async MongoDB Driver), Pydantic
* **Frontend:** HTML5, Alpine.js (via CDN), Tailwind CSS (via CDN)
* **Database:** MongoDB
* **Deployment:** Designed for serverless environments (e.g., Vercel)

---

## Project Structure
```text
.
├── api/
│   └── index.py         # Entry point for Vercel serverless deployment
├── app/
│   ├── database.py      # MongoDB connection and client management
│   ├── main.py          # FastAPI application, CORS setup, and API endpoints
│   ├── models.py        # Pydantic data validation and response models
│   └── normalizer.py    # Skill extraction logic and ontology configuration
├── frontend/
│   └── index.html       # Alpine.js and Tailwind-powered static UI dashboard
├── tests/               # Pytest suite for API endpoints and logic
├── seed_data.py         # Async script for populating the MongoDB database
├── requirements.txt     # Python dependencies with pinned versions
└── vercel.json          # Deployment configuration for Vercel
```

---

## Prerequisites
Before you begin, ensure you have the following installed:
* Python 3.8+
* MongoDB (Local instance or MongoDB Atlas)

---

## Installation & Setup

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd vertical-demand-graph
   ```

2. **Create and activate a virtual environment:**
   ```bash
   virtualenv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Seed the database:**
   *Make sure your MongoDB instance is running.*
   ```bash
   python seed_data.py
   ```
   *Warning: The seed script contains a safeguard. It will abort if the `ENVIRONMENT` variable is set to 'production' or 'prod'.*

---

## Usage

### Running the API Server
Start the FastAPI server using Uvicorn:
```bash
uvicorn app.main:app --reload
```
The API will be accessible at `http://127.0.0.1:8000`.

### Running the Frontend Dashboard
Since the frontend consists of static assets, you can view the dashboard by simply opening `frontend/index.html` in your web browser, or by serving it via a simple HTTP server:
```bash
python -m http.server 8080 --directory frontend
```
Navigate to `http://localhost:8080`.

**Note:** The frontend dashboard (`index.html`) assumes the API is running at `http://localhost:8000` by default. You can change the API URL directly in the UI header.

---

## Environment Variables

| Variable | Description | Default | Example |
| :--- | :--- | :--- | :--- |
| `MONGODB_URL` | The connection string for the MongoDB instance. | `mongodb://localhost:27017` | `mongodb+srv://user:pass@cluster.mongodb.net/` |
| `DB_NAME` | The name of the MongoDB database to use. | `demand_graph` | `production_db` |
| `ENVIRONMENT` | The current deployment environment. Prevents accidental DB seeding if set to `production` or `prod`. | `development` | `production` |
| `ALLOWED_ORIGINS` | Comma-separated list of allowed CORS origins (planned implementation). | `*` (hardcoded for MVP) | `https://example.com,https://dashboard.example.com` |

---

## API Reference

### List Companies
`GET /api/companies`

Returns a list of companies aggregated with their open job counts, signal counts, and top skills.

**Response Example:**
```json
[
  {
    "_id": "64b1f...",
    "name": "TechCorp",
    "industry": "Software",
    "domain": "techcorp.com",
    "job_count": 5,
    "signal_count": 2,
    "top_skills": ["Python", "FastAPI", "AWS"]
  }
]
```

### Market Trends
`GET /api/trends`

Returns an aggregated count of the top 10 most demanded skills across all job postings.

**Response Example:**
```json
[
  {
    "name": "Python",
    "category": "Language",
    "count": 42
  }
]
```

### Health Check
`GET /`

Returns the operational status of the API.

---

## Configuration

* **CORS:** Cross-Origin Resource Sharing is configured in `app/main.py`. For the MVP, it allows all origins (`["*"]`).
* **Skill Ontology:** The list of recognized technical skills and their categorizations can be customized in `app/normalizer.py` within the `SKILL_ONTOLOGY` dictionary.

---

## Contributing

1. Fork the repository.
2. Create a new feature branch (`git checkout -b feature/amazing-feature`).
3. Commit your changes (`git commit -m 'Add amazing feature'`).
4. Ensure tests pass (`PYTHONPATH=. pytest tests/`).
5. Push to the branch (`git push origin feature/amazing-feature`).
6. Open a Pull Request.

---

## License

This project is licensed under the MIT License - see the `LICENSE` file for details.
