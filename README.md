
# 🌱 AgriSmart AI – Smart Agriculture Analytics

## Project Overview

AgriSmart AI is an agricultural analytics platform
that combines real-world datasets, data processing,
statistical analysis, machine learning and weather APIs.

## Technology Stack

- Python 3.12
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Plotly
- Scikit-learn
- FastAPI
- Streamlit
- SQLite
- Open-Meteo API

## Main Modules

1. Dashboard Home
2. Crop Analytics
3. Soil Analytics
4. Weather Analytics
5. Crop Recommendation
6. Dataset Explorer

## Installation

### Step 1: Create virtual environment

Windows CMD:

py -3.12 -m venv venv

### Step 2: Activate environment

venv\Scripts\activate

### Step 3: Install backend dependencies

cd backend

pip install -r requirements.txt

cd ..

### Step 4: Install frontend dependencies

pip install streamlit plotly matplotlib seaborn

### Step 5: Start FastAPI

python -m uvicorn app.main:app --reload --app-dir backend

Backend:
http://127.0.0.1:8000

API documentation:
http://127.0.0.1:8000/docs

### Step 6: Start Streamlit

Open another terminal.

Activate the same environment.

Run:

python -m streamlit run frontend/app.py

Frontend:
http://localhost:8501

## Dataset Requirements

### Crop Production

data/crop_production.csv

Columns:

year, state, district, crop, area,
production, yield

### Soil

data/soil_data.csv

Columns:

location, state, district, soil_type,
ph, nitrogen, phosphorus, potassium,
organic_carbon

### Crop Recommendation

data/crop_recommendation.csv

Columns:

N, P, K, temperature, humidity,
ph, rainfall, label

## API Endpoints

GET /health

GET /api/dashboard/

GET /api/crops/

GET /api/crops/yield

GET /api/crops/summary

GET /api/soil/

GET /api/soil/summary

GET /api/weather/

POST /api/recommendation/

## Machine Learning

Algorithm:
Random Forest Classifier

Input:
N, P, K, temperature, humidity, pH, rainfall

Output:
Top five predicted crop classes and model probabilities.

The model requires a valid labelled dataset before predictions.

## Data Analytics

- Data cleaning
- Missing value analysis
- Duplicate removal
- Descriptive statistics
- Correlation analysis
- Crop yield analysis
- Soil nutrient analysis
- Weather forecasting

## Future Enhancements

- IoT soil moisture sensor integration
- Satellite crop monitoring
- Pest and disease detection
- Farm-level weather alerts
- Agricultural market price analytics
- User authentication
- Cloud deployment
