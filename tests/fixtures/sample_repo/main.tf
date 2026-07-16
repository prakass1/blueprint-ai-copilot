# ============================================================
# Sample Repo: AWS Image Sharing App
# ============================================================

terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "us-east-1"
}

# ---- S3 Buckets -------------------------------------------------------

# Private bucket for authenticated image access
resource "aws_s3_bucket" "private_images" {
  bucket = "myapp-private-images"

  tags = {
    Name        = "private-images"
    Environment = "production"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "private_images" {
  bucket = aws_s3_bucket.private_images.id

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "aws:kms"
    }
  }
}

resource "aws_s3_bucket_versioning" "private_images" {
  bucket = aws_s3_bucket.private_images.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_public_access_block" "private_images" {
  bucket = aws_s3_bucket.private_images.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Public bucket for authenticated uploads
resource "aws_s3_bucket" "public_uploads" {
  bucket = "myapp-public-uploads"

  tags = {
    Name        = "public-uploads"
    Environment = "production"
  }
}

resource "aws_s3_bucket_versioning" "public_uploads" {
  bucket = aws_s3_bucket.public_uploads.id

  versioning_configuration {
    status = "Enabled"
  }
}

# ---- Cognito User Pool ------------------------------------------------

resource "aws_cognito_user_pool" "main" {
  name = "myapp-users"

  password_policy {
    minimum_length    = 8
    require_uppercase = true
    require_numbers   = true
  }

  mfa_configuration = "OPTIONAL"

  software_token_mfa_configuration {
    enabled = true
  }
}

resource "aws_cognito_user_pool_client" "main" {
  name         = "myapp-client"
  user_pool_id = aws_cognito_user_pool.main.id

  explicit_auth_flows = [
    "ALLOW_USER_PASSWORD_AUTH",
    "ALLOW_REFRESH_TOKEN_AUTH",
  ]
}

# ---- IAM Roles for Lambda (least-privilege, one role per function) ----

resource "aws_iam_role" "lambda_viewer" {
  name = "myapp-lambda-viewer"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "lambda_viewer_s3" {
  name = "viewer-s3-read"
  role = aws_iam_role.lambda_viewer.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:ListBucket"]
      Resource = [
        aws_s3_bucket.private_images.arn,
        "${aws_s3_bucket.private_images.arn}/*",
      ]
    }]
  })
}

resource "aws_iam_role" "lambda_uploader" {
  name = "myapp-lambda-uploader"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action    = "sts:AssumeRole"
      Effect    = "Allow"
      Principal = { Service = "lambda.amazonaws.com" }
    }]
  })
}

resource "aws_iam_role_policy" "lambda_uploader_s3" {
  name = "uploader-s3-write"
  role = aws_iam_role.lambda_uploader.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect   = "Allow"
      Action   = ["s3:PutObject"]
      Resource = "${aws_s3_bucket.public_uploads.arn}/*"
    }]
  })
}

# ---- Lambda Functions -------------------------------------------------

resource "aws_sqs_queue" "viewer_dlq" {
  name = "myapp-image-viewer-dlq"
}

resource "aws_sqs_queue" "uploader_dlq" {
  name = "myapp-image-uploader-dlq"
}

resource "aws_lambda_function" "image_viewer" {
  function_name                  = "myapp-image-viewer"
  role                           = aws_iam_role.lambda_viewer.arn
  handler                        = "app.lambda_handler"
  runtime                        = "python3.11"
  filename                       = "lambda.zip"
  reserved_concurrent_executions = 100

  dead_letter_config {
    target_arn = aws_sqs_queue.viewer_dlq.arn
  }

  environment {
    variables = {
      BUCKET_NAME  = aws_s3_bucket.private_images.bucket
      USER_POOL_ID = aws_cognito_user_pool.main.id
    }
  }
}

resource "aws_lambda_function" "image_uploader" {
  function_name                  = "myapp-image-uploader"
  role                           = aws_iam_role.lambda_uploader.arn
  handler                        = "app.lambda_handler"
  runtime                        = "python3.11"
  filename                       = "lambda.zip"
  reserved_concurrent_executions = 100

  dead_letter_config {
    target_arn = aws_sqs_queue.uploader_dlq.arn
  }

  environment {
    variables = {
      PUBLIC_BUCKET = aws_s3_bucket.public_uploads.bucket
    }
  }
}

# ---- API Gateway -------------------------------------------------------

resource "aws_api_gateway_rest_api" "main" {
  name        = "myapp-api"
  description = "Image sharing API"
}

resource "aws_api_gateway_resource" "images" {
  rest_api_id = aws_api_gateway_rest_api.main.id
  parent_id   = aws_api_gateway_rest_api.main.root_resource_id
  path_part   = "images"
}

resource "aws_api_gateway_resource" "upload" {
  rest_api_id = aws_api_gateway_rest_api.main.id
  parent_id   = aws_api_gateway_rest_api.main.root_resource_id
  path_part   = "upload"
}

# GET /images - Cognito authorizer attached
resource "aws_api_gateway_method" "get_images" {
  rest_api_id   = aws_api_gateway_rest_api.main.id
  resource_id   = aws_api_gateway_resource.images.id
  http_method   = "GET"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

# DELETE /images - Cognito authorizer attached
resource "aws_api_gateway_method" "delete_image" {
  rest_api_id   = aws_api_gateway_rest_api.main.id
  resource_id   = aws_api_gateway_resource.images.id
  http_method   = "DELETE"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

# POST /upload - Cognito authorizer required
resource "aws_api_gateway_method" "post_upload" {
  rest_api_id   = aws_api_gateway_rest_api.main.id
  resource_id   = aws_api_gateway_resource.upload.id
  http_method   = "POST"
  authorization = "COGNITO_USER_POOLS"
  authorizer_id = aws_api_gateway_authorizer.cognito.id
}

resource "aws_api_gateway_authorizer" "cognito" {
  name          = "cognito-authorizer"
  rest_api_id   = aws_api_gateway_rest_api.main.id
  type          = "COGNITO_USER_POOLS"
  provider_arns = [aws_cognito_user_pool.main.arn]
}

# ---- API Gateway Usage Plan (throttle on /upload) ----------------------

resource "aws_api_gateway_usage_plan" "main" {
  name = "myapp-usage-plan"

  throttle_settings {
    rate_limit  = 100
    burst_limit = 50
  }
}

# ---- CloudTrail --------------------------------------------------------

resource "aws_s3_bucket" "cloudtrail_logs" {
  bucket        = "myapp-cloudtrail-logs"
  force_destroy = false

  tags = {
    Name        = "cloudtrail-logs"
    Environment = "production"
  }
}

resource "aws_s3_bucket_public_access_block" "cloudtrail_logs" {
  bucket = aws_s3_bucket.cloudtrail_logs.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_policy" "cloudtrail_logs" {
  bucket = aws_s3_bucket.cloudtrail_logs.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "AWSCloudTrailAclCheck"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = "s3:GetBucketAcl"
        Resource  = aws_s3_bucket.cloudtrail_logs.arn
      },
      {
        Sid       = "AWSCloudTrailWrite"
        Effect    = "Allow"
        Principal = { Service = "cloudtrail.amazonaws.com" }
        Action    = "s3:PutObject"
        Resource  = "${aws_s3_bucket.cloudtrail_logs.arn}/AWSLogs/*"
        Condition = {
          StringEquals = { "s3:x-amz-acl" = "bucket-owner-full-control" }
        }
      },
    ]
  })
}

resource "aws_cloudtrail" "main" {
  name                          = "myapp-trail"
  s3_bucket_name                = aws_s3_bucket.cloudtrail_logs.id
  include_global_service_events = true
  is_multi_region_trail         = true
  enable_log_file_validation    = true

  event_selector {
    read_write_type           = "All"
    include_management_events = true

    data_resource {
      type   = "AWS::S3::Object"
      values = ["${aws_s3_bucket.private_images.arn}/", "${aws_s3_bucket.public_uploads.arn}/"]
    }
  }

  depends_on = [aws_s3_bucket_policy.cloudtrail_logs]
}
