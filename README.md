# Demand-Graph
> Real-time market demand visualization powered by FastAPI and Alpine.js

![Language](https://img.shields.io/badge/language-Python-blue)
![License](https://img.shields.io/badge/license-MIT-green)

> _The numbers were jumping across the console, a blurred stream of raw data. He couldn't see the pattern until he pushed the graph. The red bars climbed, the blue dips revealed the gap. Finally, the market made perfect, visual sense._

Demand-Graph is a lightweight, high-performance data visualization tool designed for tracking market demand fluctuations in real-time. It solves the problem of data density by aggregating job signals and skill trends into intuitive, reactive dashboards. Designed for analysts and developers who need instant visual insights from complex MongoDB datasets without heavy library overhead.

| Layer | Technology |
| :--- | :--- |
| Backend | FastAPI |
| Database | MongoDB (Motor) |
| Frontend | Alpine.js |
| Deployment | Vercel |

```bash
# 1. Clone
git clone https://github.com/ayushjhaa1187-spec/Demand-Graph

# 2. Install
pip install -r requirements.txt

# 3. Run
uvicorn app.main:app --reload
```
Expected output: "Uvicorn running on http://127.0.0.1:8000"

| Feature | Why it matters |
| :--- | :--- |
| Skill Aggregation | Automatically discovers top-demanded skills from job data |
| Real-time Visuals | Instant feedback on market shifts with Alpine.js |
| MongoDB Integration | Efficiently handles large-scale signal storage and retrieval |
| Vercel Deployment | Serverless ready for rapid scaling and global access |
| Custom Normalization | Cleanses and standardizes raw data for clear trend analysis |

```mermaid
graph TD
    A[Raw Job Data] --> B[FastAPI Normalizer]
        B --> C[(MongoDB)]
            C --> D[Aggregation Pipeline]
                D --> E[FastAPI Trends API]
                    E --> F[Alpine.js Dashboard]
                    ```
                    The system ingests raw market signals, standardizes them through a backend normalizer, and stores them in MongoDB.

                    repo-root/
                    |-- api/          # Vercel serverless functions
                    |-- app/          # Core FastAPI backend logic
                    |-- frontend/     # Alpine.js interactive dashboard
                    |-- tests/        # Backend unit and integration tests
                    |-- requirements.txt # Project dependencies
                    `-- vercel.json   # Deployment configuration

                    | Variable | Description |
                    | :--- | :--- |
                    | MONGODB_URL | Connection string for the MongoDB instance |
                    | DATABASE_NAME | Name of the primary database for demand data |

                    | Feature | Status | Priority |
                    | :--- | :--- | :--- |
                    | Core Trend API | [Done] | High |
                    | Alpine Dashboard | [Done] | High |
                    | Automated Seeding | [Done] | Medium |
                    | Historical Comparison | [In Progress] | Medium |
                    | Predictive Analysis | [Planned] | Low |

                    This project is open for contributions!
                    1. Fork the repo
                    2. Create your feature branch (git checkout -b feature/AmazingFeature)
                    3. Commit your changes (git commit -m 'Add some AmazingFeature')
                    4. Push to the branch (git push origin feature/AmazingFeature)
                    5. Open a Pull Request

                    License: MIT
                    Built by ayushjhaa1187-spec. Give it a star if it helped you
                    
