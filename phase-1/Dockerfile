# G3 DOCKERFILE - TASK 2
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY data_analysis.py .
COPY data ./data
CMD ["python", "data_analysis.py"]