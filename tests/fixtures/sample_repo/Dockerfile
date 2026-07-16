FROM public.ecr.aws/docker/library/python:3.11-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

RUN adduser --disabled-password --no-create-home --uid 1001 appuser

COPY --chown=appuser:appuser . .

USER 1001

EXPOSE 5000

CMD ["python", "app.py"]
