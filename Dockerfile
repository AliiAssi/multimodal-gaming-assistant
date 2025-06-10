# Use Python 3.11 as base image
FROM python:3.11-slim

# Set the working directory
WORKDIR /app

# Copy requirements file and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY . .

# Expose the port (adjust if your app uses another one)
EXPOSE 5001

# Run the main app
CMD ["python", "run.py"]
