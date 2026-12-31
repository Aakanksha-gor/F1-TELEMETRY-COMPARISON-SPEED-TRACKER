# F1 Telemetry Comparison & Speed Tracker

Compare simulated speed telemetry of three drivers over a 5 km lap.
This is sample data, not official Formula 1 telemetry.

## Files
| File | Purpose |
|---|---|
| `telemetry.py` | Data simulation and comparison logic |
| `app.py` | Flask web app (deployed on Vercel) |
| `ui.py` | Streamlit dashboard (local) |
| `generate_dataset.py` | Exports the telemetry to CSV |
| `requirements.txt` | Packages for the Flask app |
| `requirements-ui.txt` | Extra packages for the Streamlit dashboard |
| `vercel.json`, `.vercelignore` | Vercel deployment settings |

## Run locally
    pip install -r requirements-ui.txt
    streamlit run ui.py        # Streamlit dashboard
    python app.py              # Flask app at http://127.0.0.1:5000
    python generate_dataset.py # creates telemetry_data.csv

## Deploy
Push to GitHub, then import the repository in Vercel.

## Team
G. Aakanksha (25R11A6219), N. Kashvi (25R11A6243), T. Yasaswini (25R11A6258)
