FROM python:3.12-slim
WORKDIR /srv
COPY apps/api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . /srv
CMD ["uvicorn","apps.api.main:app","--host","0.0.0.0"]
