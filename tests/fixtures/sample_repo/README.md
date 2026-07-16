# Image Sharing App

A simple AWS-hosted image sharing service.

## Running locally

```bash
pip install -r requirements.txt
python app.py
```

## API

| Method | Path | Auth |
|--------|------|------|
| GET | /images | Bearer token |
| DELETE | /images/:id | Bearer token |
| POST | /upload | None |
