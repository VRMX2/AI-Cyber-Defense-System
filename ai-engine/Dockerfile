FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY train.py .
COPY detect.py .

# Pre-train the model during build to ensure it exists
RUN python train.py

CMD ["python", "detect.py"]
