# Dockerfile

# Container image
FROM python:3.13-slim

#Work directory
WORKDIR /app

# Install prereqs
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Exposes port 8000 for FastAPI
EXPOSE 8000

#Start commands

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]