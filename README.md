# Project 1 — Cloud-Native Nutritional Insights Application

## Introduction

In this project, you will design and develop a cloud-native application that processes and analyzes the `All_Diets.csv` dataset using Azure cloud services. The focus is on extracting nutritional insights related to macronutrient content (protein, carbs, fat) for various diet types and cuisines, with the data stored in a NoSQL database such as Cosmos DB (Azure). You will also explore serverless architecture, cloud storage, and CI/CD pipelines for automating deployments, ensuring scalability and efficiency throughout the development process.

By the end of the project, you'll gain experience in processing large datasets, performing nutritional analysis, and automating deployments with cloud-native technologies.

---

## Prerequisites

- [ ] Begin Project 1 while working on Lab 1 and Lab 2.
- [ ] Use the preconfigured Ubuntu VM provided in the labs (includes Python, Docker, essential Python packages such as Pandas, Matplotlib, Seaborn, and Visual Studio Code).
- [ ] Complete Project 1 after finishing both Lab 1 and Lab 2.
- [ ] Review Units 1 and 2 to reinforce foundational knowledge and support your project work.

---

## Dataset — `All_Diets.csv`

The `All_Diets.csv` dataset contains recipes from various diets and cuisines, with essential nutritional information for each recipe, such as protein, carbs, and fat.

Dataset source:

- Kaggle (Healthy Diet Recipes: A Comprehensive Dataset) or Course Resources

### Columns

- `Diet_type`: Type of diet (e.g., Vegan, Keto, Mediterranean)
- `Recipe_name`: Name of the recipe
- `Cuisine_type`: Cuisine the recipe belongs to (e.g., Italian, Mexican, Indian)
- `Protein (g)`: Amount of protein in grams
- `Carbs (g)`: Amount of carbohydrates in grams
- `Fat (g)`: Amount of fat in grams
- `Extraction_day`: The day the recipe was extracted

---

## Tasks and Instructions

## ✅ Task 1: Dataset Analysis and Insights

Analyze the dataset to calculate and visualize key nutritional statistics and insights.

### Data Processing (Python in Ubuntu VM using Pandas)

- [ ] Calculate the average macronutrient content (protein, carbs, fat) for each diet type.
- [ ] Identify the top 5 protein-rich recipes for each diet type.
- [ ] Find the diet type with the highest protein content across all recipes.
- [ ] Identify the most common cuisines for each diet type.
- [ ] Create new metrics:
  - [ ] protein-to-carbs ratio per recipe
  - [ ] carbs-to-fat ratio per recipe
- [ ] Clean the data by handling missing values (e.g., null entries in protein, carbs, or fat).

### Visualizations (Matplotlib or Seaborn)

- [ ] Bar charts: average macronutrients (Protein, Carbs, Fat) for each diet type
- [ ] Heatmaps: relationship between macronutrient content and diet types
- [ ] Scatter plots: top 5 protein-rich recipes and distribution across cuisines

### Deliverables

- [ ] `data_analysis.py` (Python script)
- [ ] Screenshots or embedded images of bar charts, heatmaps, and scatter plots
- [ ] Screenshots **with date and time visible** capturing:
  - [ ] data processing
  - [ ] calculations
  - [ ] visualizations

---

## ✅ Task 2: Dockerizing the Data Processing Application

Containerize your data processing application using Docker and simulate deployment locally without relying on real Azure resources.

### Instructions

- [ ] Write a `Dockerfile` to containerize the Python application (use provided example as starting point).
- [ ] Build the Docker image locally:
  - [ ] `docker build -t diet-analysis .`
- [ ] Run the container locally to verify processing works inside the container:
  - [ ] `docker run -it diet-analysis`
- [ ] (Optional) Push to a container registry (simulation):
  - [ ] Docker Hub, or
  - [ ] local registry simulation (e.g., Harbor)
- [ ] Simulate deployment locally:
  - [ ] run container locally, and/or
  - [ ] Docker Compose or Kubernetes Minikube (to mimic orchestration)

### Deliverables

- [ ] `Dockerfile`
- [ ] Screenshots **with date and time visible** demonstrating:
  - [ ] Docker container(s) run locally and process data
  - [ ] (If used) Docker Compose / Minikube deployment simulation

---

## ✅ Task 3: Cloud-Native Data Processing with Serverless Functions

In Ubuntu VM, implement a simulated serverless function to process the `All_Diets.csv` dataset, calculate insights, and store results in a simulated NoSQL database, using **Azurite** as a local Blob Storage emulator (instead of real Azure resources).

### Instructions

#### 1) Set up Azurite (Blob Storage emulator)

- [ ] Install Azurite (Ubuntu VM):
  - [ ] npm: `npm install -g azurite`
  - [ ] OR Docker: `docker run -p 10000:10000 -p 10001:10001 mcr.microsoft.com/azure-storage/azurite`
- [ ] Start Azurite on the Ubuntu VM.
- [ ] Use Azure Storage Explorer (configured for Azurite) to upload `All_Diets.csv` to a local Blob container.
- [ ] Note default Blob endpoint:
  - [ ] `http://127.0.0.1:10000/devstoreaccount1`

#### 2) Create and run the simulated serverless function locally

- [ ] Use Azure Functions Core Tools **or** a Python script to simulate a function that:
  - [ ] reads CSV from Azurite using Azure Blob Storage SDK (configured to point to Azurite)
  - [ ] calculates average protein, carbs, and fat per diet type
  - [ ] stores results in simulated NoSQL storage (e.g., local MongoDB or JSON file)

#### 3) Trigger simulation

- [ ] Since Azurite does not support real event triggers:
  - [ ] manually invoke the function after uploading the file, OR
  - [ ] use a file watcher tool (e.g., Python package `watchdog`) to simulate event-driven invocation

### Deliverables

- [ ] Serverless function code (e.g., `lambda_function.py` or equivalent) showing Azure Blob Storage access via Azurite
- [ ] Screenshots **with date and time visible** showing:
  - [ ] Azurite running and `All_Diets.csv` uploaded
  - [ ] function running locally and processing data from Azurite
  - [ ] results saved in simulated NoSQL storage (JSON file, MongoDB, etc.)
- [ ] Explanation of how cloud storage + serverless workflow was simulated using Azurite

---

## ✅ Task 4: Set up CI/CD Pipeline

Automate deployment of your simulated serverless function or containerized application using a CI/CD pipeline with GitHub Actions, without relying on real Azure/cloud infrastructure.

### Instructions

- [ ] Create a GitHub repository to store your code (serverless function, Dockerfile, scripts)
- [ ] Configure GitHub Actions CI/CD pipeline to:
  - [ ] build Docker image (if using Docker)
  - [ ] run tests/checks on Python code
  - [ ] push image to a Docker registry (local or Docker Hub)
  - [ ] optionally trigger local simulation deployment scripts via SSH
- [ ] Commit and push updates:
  - [ ] `git add .`
  - [ ] `git commit -m "Setup CI/CD pipeline simulation"`
  - [ ] `git push origin main`
- [ ] Monitor GitHub Actions and confirm build/test success

### Deliverables

- [ ] `.github/workflows/deploy.yml`
- [ ] Screenshots of GitHub Actions run logs **with date and time visible** showing successful build/test
- [ ] Evidence of simulated deployment (e.g., running container output)

---

## ✅ Task 5: Search for Enhancement

Select **two** enhancement options to research and apply improvements to **any one** of Tasks 1–4.

### Choose 2 (research + apply)

- [ ] Explore multi-stage Docker builds (or other techniques) for smaller, more efficient images
- [ ] Reduce cold start latency / improve serverless execution speed (Azure Functions or local simulation alternatives)
- [ ] Optimize database queries/indexing/data processing logic to speed up handling and reduce computing costs

### Deliverable

- [ ] **1-page report** explaining:
  - [ ] which two options you chose
  - [ ] what research you conducted
  - [ ] what improvements you applied
  - [ ] impact or expected benefits

---

## Marking Criteria (100 marks)

- **Task 1: Dataset Analysis & Insights** — 20
- **Task 2: Dockerizing the Data Processing** — 20
- **Task 3: Serverless Data Processing (Azurite Simulation)** — 20
- **Task 4: CI/CD Pipeline with GitHub Actions** — 20
- **Task 5: Enhancement Research & Implementation** — 5
- **Video Presentation** — 10
- **Contribution Report** — 5

---

## Submission Requirements

Zip and submit the following together:

### 1) Code Files

- [ ] `data_analysis.py` — Python script for data processing and analysis
- [ ] `lambda_function.py` — Python script for your serverless function (simulated Azure Function)
- [ ] `Dockerfile` — Dockerfile used to containerize the application
- [ ] `.github/workflows/deploy.yml` — CI/CD pipeline configuration (GitHub Actions)

### 2) PDF Report

- [ ] Include all required screenshots demonstrating your work (outputs, deployments, logs)
- [ ] Include the **1-page enhancement report**
- [ ] Ensure the document displays **date and time** in designated areas
- [ ] Save/convert the file to PDF before submission

### 3) Team Video Presentation

- [ ] All team members present their respective parts
- [ ] Each team member’s face is clearly visible during their presentation
- [ ] Recorded using MS Teams or similar tool

### 4) Contribution Report

Provide detailed breakdown per team member:

- [ ] tasks and steps completed
- [ ] GitHub evidence (commits, PRs submitted/reviewed)
- [ ] meeting attendance records
- [ ] hours spent working on the project
- [ ] agreements on task distribution/responsibilities
- [ ] communication methods + frequency (weekly meetings, GitHub Issues, email, etc.)
