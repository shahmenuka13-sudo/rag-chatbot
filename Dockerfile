# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file to the working directory
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
# --no-cache-dir ensures that pip doesn't store packages in cache, reducing image size
# --upgrade pip ensures we have the latest version of pip
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy the application code into the container
# The first 'app' is the source directory on the host, the second is the destination in the container
COPY ./app /app/app

# Make port 8000 available to the world outside this container
EXPOSE 8000

# Define the command to run the application
# Uvicorn is the ASGI server that will run the FastAPI application.
# --host 0.0.0.0 makes the server accessible from outside the container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
