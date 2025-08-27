# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install uv && \
    uv pip install --system --no-cache-dir -r requirements.txt

# Copy the rest of the application's code
COPY main.py .

# Expose the port Streamlit runs on
EXPOSE 8501

# Set a health check to verify the app is running
HEALTHCHECK CMD streamlit hello

# Run main.py when the container launches
CMD ["streamlit", "run", "main.py", "--server.port=8501", "--server.address=0.0.0.0"]