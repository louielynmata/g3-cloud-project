# Phase 2 - Diet Analytics Dashboard

## Overview

Phase 2 is a full-stack analytics application with:

- a Python Azure Functions backend
- a React + Vite frontend
- chart-based visualization of diet analytics

## Architecture

### High-Level Flow

1. The frontend requests analytics data
2. The backend downloads the dataset from blob storage
3. The backend processes the dataset into chart-friendly JSON
4. The frontend renders the data using charts

### Backend Components

- [`phase-2/backend/function_app.py`](phase-2/backend/function_app.py)  
  Exposes the HTTP endpoints:
  - `analyze`
  - `health`

- [`phase-2/backend/utils/blob_storage.py`](phase-2/backend/utils/blob_storage.py)  
  Downloads CSV data from Azure Blob Storage or Azurite

- [`phase-2/backend/utils/data_processor.py`](phase-2/backend/utils/data_processor.py)  
  Cleans and aggregates the diet dataset

### Frontend Components

- [`phase-2/frontend/src/pages/Dashboard.jsx`](phase-2/frontend/src/pages/Dashboard.jsx)  
  Main dashboard page with filter controls and charts

- [`phase-2/frontend/src/services/api/analytics.js`](phase-2/frontend/src/services/api/analytics.js)  
  Loads and normalizes analytics data

- [`phase-2/frontend/src/utils/filter-data.js`](phase-2/frontend/src/utils/filter-data.js)  
  Filters analytics by selected diet type

## Services

### Azure Services

- Azure Functions
- Azure Blob Storage
- Azure Static Web Apps

### Local Development Services

- Vite
- React
- Chart.js
- Tailwind CSS
- Azurite for local storage emulation

## API Endpoints

### `GET /api/health`

Returns a health check response.

### `GET /api/analyze`

Returns analytics data for the dashboard.

## Contributors

| Name             | GitHub Username                    |
| ---------------- | ---------------------------------- |
| Louie Mata       | `@louielynmata`                    |
| Rocky McGoey     | `@https://github.com/rocky-mcgoey` |
| Maxwell Anaruagu | `@https://github.com/Maxwell9-9`   |

| Maxwell Anaruagu | `<github-username>` |

## Screenshots

Add screenshots for:

- backend function startup
- `/api/health` response
- `/api/analyze` response
- dashboard loading state
- dashboard with charts
- diet filter dropdown in use

## Deployment Notes

### Backend

The backend logic is implemented in [`phase-2/backend/function_app.py`](phase-2/backend/function_app.py).

### Frontend

The frontend is configured with Vite and Tailwind CSS in:

- [`phase-2/frontend/vite.config.js`](phase-2/frontend/vite.config.js)
- [`phase-2/frontend/tailwind.config.js`](phase-2/frontend/tailwind.config.js)
- [`phase-2/frontend/src/index.css`](phase-2/frontend/src/index.css)

## Related Phase 1 Work

Phase 1 analysis and simulation are documented in:

- [`phase-1/data_analysis.py`](phase-1/data_analysis.py)
- [`phase-1/lambda_function.py`](phase-1/lambda_function.py)
- [`phase-1/dietfunction.py`](phase-1/dietfunction.py)
