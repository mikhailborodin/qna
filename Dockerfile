# Stage 1: Build the application
FROM python:3.13-slim AS builder

WORKDIR /app

# Install uv
RUN pip install uv

# Copy only necessary files to leverage Docker cache
COPY pyproject.toml uv.lock ./

# Export the locked dependencies and install them into a virtual environment
RUN uv export --frozen --format requirements.txt --no-emit-project --output-file requirements.txt
RUN apt-get update && apt-get install -y build-essential
RUN python -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY . .

# Stage 2: Create the final image
FROM python:3.13-slim

WORKDIR /app

# Create a non-root user
RUN addgroup --system app && adduser --system --group app

# Copy the virtual environment created in the builder stage
COPY --from=builder /opt/venv /opt/venv

# Ensure the virtual environment is used inside the container
ENV PATH="/opt/venv/bin:$PATH"

# Copy application code
COPY . .

# Change ownership of the app directory
RUN chown -R app:app /app

# Switch to the non-root user
USER app

# Expose the port the app runs on
EXPOSE 8000

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
