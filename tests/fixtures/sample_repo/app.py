"""
Sample AWS Image Sharing App — Flask API
"""

import logging
import os

import boto3
import jwt
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from flask import Flask, jsonify, request
from jwt import PyJWKClient

# ---- Structured logging ------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format='{"level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

S3_PRIVATE_BUCKET = os.environ.get("BUCKET_NAME", "myapp-private-images")
S3_PUBLIC_BUCKET = os.environ.get("PUBLIC_BUCKET", "myapp-public-uploads")
COGNITO_USER_POOL_ID = os.environ.get("USER_POOL_ID", "")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")

# Adaptive retry: up to 3 attempts with exponential back-off
_BOTO_CONFIG = Config(retries={"mode": "adaptive", "max_attempts": 3})
s3 = boto3.client("s3", region_name=AWS_REGION, config=_BOTO_CONFIG)

# Cognito JWKS client — caches the public keys; refreshes automatically
_JWKS_URL = (
    f"https://cognito-idp.{AWS_REGION}.amazonaws.com"
    f"/{COGNITO_USER_POOL_ID}/.well-known/jwks.json"
)
_jwks_client = PyJWKClient(_JWKS_URL) if COGNITO_USER_POOL_ID else None


# ---- Auth helper -------------------------------------------------------

def _get_token_from_header():
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    return auth_header[len("Bearer "):]


def _verify_jwt(token: str) -> dict | None:
    """Verify Cognito JWT against the pool's JWKS endpoint (RS256)."""
    if _jwks_client is None:
        logger.error("USER_POOL_ID not configured — cannot verify JWT")
        return None
    try:
        signing_key = _jwks_client.get_signing_key_from_jwt(token)
        decoded = jwt.decode(
            token,
            signing_key.key,
            algorithms=["RS256"],
            options={"require": ["exp", "iss", "sub"]},
        )
        return decoded
    except jwt.InvalidTokenError:
        return None


def _require_auth():
    """Return (claims, None) on success or (None, error_response) on failure."""
    token = _get_token_from_header()
    if not token:
        return None, (jsonify({"error": "Unauthorized"}), 401)
    claims = _verify_jwt(token)
    if not claims:
        return None, (jsonify({"error": "Unauthorized"}), 401)
    return claims, None


# ---- Routes ------------------------------------------------------------

@app.route("/health", methods=["GET"])
def health():
    """Liveness + S3 connectivity check."""
    try:
        s3.head_bucket(Bucket=S3_PRIVATE_BUCKET)
        return jsonify({"status": "ok"}), 200
    except (ClientError, BotoCoreError) as exc:
        logger.error("Health check failed", extra={"error": type(exc).__name__})
        return jsonify({"status": "degraded"}), 503


@app.route("/images", methods=["GET"])
def list_images():
    """List private images — requires Cognito JWT."""
    claims, err = _require_auth()
    if err:
        return err

    try:
        response = s3.list_objects_v2(Bucket=S3_PRIVATE_BUCKET)
    except (ClientError, BotoCoreError) as exc:
        logger.error("S3 list failed", extra={"error": type(exc).__name__})
        return jsonify({"error": "Service unavailable"}), 503

    keys = [obj["Key"] for obj in response.get("Contents", [])]
    return jsonify({"images": keys})


@app.route("/images/<image_id>", methods=["DELETE"])
def delete_image(image_id: str):
    """Delete a private image — requires Cognito JWT."""
    claims, err = _require_auth()
    if err:
        return err

    try:
        s3.delete_object(Bucket=S3_PRIVATE_BUCKET, Key=image_id)
    except (ClientError, BotoCoreError) as exc:
        logger.error("S3 delete failed", extra={"error": type(exc).__name__})
        return jsonify({"error": "Service unavailable"}), 503

    return jsonify({"deleted": image_id})


@app.route("/upload", methods=["POST"])
def upload_image():
    """Upload an image to the public bucket — requires Cognito JWT."""
    claims, err = _require_auth()
    if err:
        return err

    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    filename = file.filename

    try:
        s3.upload_fileobj(file, S3_PUBLIC_BUCKET, filename)
    except (ClientError, BotoCoreError) as exc:
        logger.error("S3 upload failed", extra={"error": type(exc).__name__})
        return jsonify({"error": "Service unavailable"}), 503

    logger.info("File uploaded", extra={"filename": filename, "bucket": S3_PUBLIC_BUCKET})
    return jsonify({"uploaded": filename}), 201


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
