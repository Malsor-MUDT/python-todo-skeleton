# Use Python image
            FROM python:3.14.1

            # Set working directory inside the container
            WORKDIR /app

            # Copy and install dependencies
            COPY requirements.txt .
            RUN pip install --no-cache-dir -r requirements.txt

            # Copy frontend app code
            COPY . .

            # Expose the port your frontend uses (e.g., 8500 if using Streamlit, or 8001)
            EXPOSE 8500

            # Command to run your frontend app
            # Adjust according to your frontend app (uvicorn, streamlit, etc.)
            CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8500"]