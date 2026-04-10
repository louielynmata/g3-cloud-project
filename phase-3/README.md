# Cloud Dashboard – Phase 3

## 📌 Overview

This project enhances the Cloud Dashboard from Phase 2 by improving:

- Performance using caching
- Security using authentication
- User interaction with filtering and pagination

The system uses Azure services including:

- Azure Functions (Backend)
- Azure Blob Storage (Dataset)
- Azure Static Web App (Frontend)

---

## 🚀 Features

### ⚡ Performance Optimization

- Data cleaning runs only when `All_Diets.csv` is updated
- Precomputed analytics results stored in cache (Redis)
- Faster API responses using cached data

### 🔐 Authentication & Security

- Email/Password login system
- Password hashing using bcrypt
- JWT-based authentication
- OAuth login (Google / GitHub)
- Encrypted database storage

### 📊 Data Interaction

- Filter recipes by diet type
- Search recipes using keywords
- Pagination for large datasets

### 🖥️ Dashboard UI

- Login required before accessing dashboard
- User name displayed on top right
- Logout functionality

---

## 🏗️ Architecture

### Backend (Azure Functions)

- Blob Trigger → detects CSV updates
- Data Processing → cleans and aggregates data
- Cache Layer → Redis stores results
- API Endpoints → serve analytics data

### Frontend (React + Vite)

- Authentication pages (Login/Register)
- Dashboard with charts
- Filter + search + pagination UI

### Storage

- Azure Blob Storage → raw & cleaned data
- Redis → cached results
- Database → user data

---

## 🛠️ Setup Instructions

### 1. Backend

```bash
cd backend
pip install -r requirements.txt
func start
```
