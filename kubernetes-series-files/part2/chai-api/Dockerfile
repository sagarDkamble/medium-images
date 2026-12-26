# 1. Start from a small official Python image
FROM python:3.12-slim
# 2. Work inside /code in the container
WORKDIR /code
# 3. Install the packages first (cached between builds)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# 4. Copy the application code
COPY app/ app/
# 5. Start the production server on port 8000
EXPOSE 8000
CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
