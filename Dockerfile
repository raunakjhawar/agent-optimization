FROM python:3.13-slim

ENV PYTHONNOUSERSITE=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app/user_agent
COPY . .
RUN pip install --no-cache-dir ".[hosted]"

EXPOSE 8088
CMD ["python", "main.py"]

