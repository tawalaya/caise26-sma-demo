FROM python:3.12-slim

WORKDIR /app

RUN pip install --no-cache-dir pipenv

# Install deps from the lockfile into the system interpreter (no nested venv).
COPY Pipfile Pipfile.lock ./
RUN pipenv install --deploy --system

COPY auth.py ./
COPY main.py ./
COPY resources ./resources

ENTRYPOINT ["python", "main.py"]
