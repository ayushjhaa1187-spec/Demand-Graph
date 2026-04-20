# Deployment Instructions for Vertical Demand Graph

## Prerequisites

*   A [Vercel](https://vercel.com/) account.
*   A [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) cluster (or any MongoDB instance).

## Environment Variables

The application requires the following environment variable to be set in your Vercel project settings:

*   `MONGODB_URI`: The connection string for your MongoDB database.

## Deployment Steps

1.  **Push to GitHub/GitLab/Bitbucket**: Ensure this repository is pushed to your git provider.
2.  **Import to Vercel**:
    *   Go to your Vercel dashboard.
    *   Click "Add New..." -> "Project".
    *   Select your repository.
3.  **Configure Project**:
    *   **Framework Preset**: Other (or Python if detected).
    *   **Root Directory**: `.` (default).
    *   **Environment Variables**: Add `MONGODB_URI` with your connection string.
4.  **Deploy**: Click "Deploy".

## Verification

Once deployed, visit your Vercel URL (e.g., `https://your-project.vercel.app`).

*   You should see the dashboard.
*   It should automatically fetch data from `/api/companies` and `/api/trends`.
*   If you see "Error fetching data", check the browser console and verify your `MONGODB_URI`.

## Local Development

1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Run the server:
    ```bash
    uvicorn app.main:app --reload
    ```
3.  Serve the frontend (optional, or just open `frontend/index.html` and set API URL manually if not on port 8000).
