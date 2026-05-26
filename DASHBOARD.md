# COVID-19 Dashboard

A simple interactive Streamlit dashboard for exploring COVID-19 epidemic data across 150 countries.

## Features

- **Key Metrics**: Display total cases, deaths, vaccination rates, and case fatality rates
- **Trend Analysis**: Visualize new cases and deaths over time
- **Country Comparison**: Compare cases and deaths per million across countries
- **Vaccination Tracking**: Monitor vaccination rate trends over time
- **Policy Analysis**: Analyze the relationship between policy and mobility indices
- **Wave Analysis**: Breakdown of cases by COVID variant waves
- **Interactive Filters**: Filter by country and date range
- **Data Table**: View detailed records with sorting and pagination

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

## Running Locally

```bash
streamlit run app.py
```

The dashboard will open at `http://localhost:8501`

## Deployment

### Deploy to Streamlit Cloud (Recommended)

1. Push your code to GitHub
2. Go to [Streamlit Cloud](https://share.streamlit.io/)
3. Sign in with GitHub
4. Click "New app" and select your repository
5. Select the branch and main file (`app.py`)
6. Click "Deploy"

### Deploy to Heroku

1. Create a `Procfile`:
```
web: streamlit run --server.port=$PORT --server.enableXsrfProtection=false app.py
```

2. Create a `.streamlitconfig.toml`:
```
[server]
headless = true
port = $PORT
enableXsrfProtection = false
```

3. Deploy:
```bash
heroku create your-app-name
git push heroku main
```

### Deploy to AWS or Azure

Use Docker with this Dockerfile:
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY . /app
RUN pip install -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py"]
```

## Data Structure

- `data/full/covid_full.csv/covid_processed.csv`: Main dataset with 210,000 records
- `metadata/metadata.json`: Dataset metadata and column descriptions

## Dataset Info

- **Coverage**: 150 countries across all continents
- **Time Period**: 1400+ days
- **Records**: 210,000
- **Columns**: 79 (cases, deaths, vaccinations, policy indices, mobility data, and more)

## Usage Tips

- Use the sidebar filters to focus on specific countries and time periods
- Hover over charts to see detailed values
- Click legend items to show/hide data series
- Download chart data by clicking the camera icon in the top-right of each chart

