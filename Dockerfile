# Use the Python 3.11 base image
FROM python:3.11

# Set the working directory
WORKDIR /app

# Copy the requirements file to the working directory
COPY requirements.txt .

# Install requirements via pip
RUN pip install --root-user-action=ignore --no-cache-dir --upgrade -r requirements.txt
