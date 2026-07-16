# Architecture Diagram

```mermaid
graph TD
    classDef highrisk fill:#ff4444,color:#fff,stroke:#cc0000
    classDef warning fill:#ff9900,color:#fff,stroke:#cc7700
    classDef clean fill:#2da44e,color:#fff,stroke:#1a7a35
    classDef neutral fill:#0f62fe,color:#fff,stroke:#0043ce

    subgraph Public["Public Internet"]
        user(["Buyer / Seller"])
        admin_user(["Admin"])
        paypal_ext(["PayPal"])
    end

    subgraph AWS_Cloud["AWS eu-west-2 — BookSwap Marketplace"]

        subgraph Edge["Edge / CDN"]
            cloudfront["CloudFront"]
            waf["AWS WAF"]
            s3_static["S3 — SPA + Photos"]
        end

        subgraph Identity["Identity"]
            cognito["Amazon Cognito
OIDC/SAML SSO"]
        end

        subgraph API["API Layer"]
            apigw["API Gateway
PUBLIC — HIGH: No throttling"]
            apigw_priv["API Gateway
PRIVATE — Admin only"]
        end

        subgraph Compute["Compute — Lambda"]
            lambda_listings["Listings Lambda"]
            lambda_orders["Orders Lambda
HIGH: No provisioned concurrency"]
            lambda_coupon["Coupon Lambda
HIGH: No DLQ"]
            lambda_notify["Notification Lambda"]
            lambda_webhook["PayPal Webhook Lambda
HIGH: No HMAC verify"]
            lambda_admin["Admin Lambda"]
            lambda_dsr["DSR Service Lambda
GDPR Erasure"]
        end

        subgraph Messaging["Messaging / Events"]
            eventbridge["EventBridge"]
            sqs_coupon["SQS + DLQ
Coupon Queue"]
            sqs_notify["SQS + DLQ
Notification Queue"]
            sqs_webhook["SQS FIFO
PayPal Webhook Buffer"]
        end

        subgraph Storage["Storage"]
            rds_listings["RDS PostgreSQL
Listings Multi-AZ"]
            rds_orders["RDS PostgreSQL
Orders Multi-AZ"]
            dynamo_coupon["DynamoDB
Coupon Engine"]
            dynamo_history["DynamoDB
Transaction History"]
            dynamo_consent["DynamoDB
Consent Store"]
            opensearch["OpenSearch
t3.medium — WARNING: single node"]
            secrets["Secrets Manager"]
        end

        subgraph Notif["Notification Delivery"]
            ses["Amazon SES"]
            sns["Amazon SNS"]
        end

    end

    user -->|HTTPS| cloudfront
    cloudfront --> waf
    waf --> apigw
    cloudfront --> s3_static
    user -->|Login / SSO| cognito
    cognito -->|JWT| apigw

    apigw -->|GET /listings| lambda_listings
    lambda_listings --> opensearch
    lambda_listings --> rds_listings

    apigw -->|POST /listings JWT| lambda_listings
    lambda_listings -->|pre-signed URL| s3_static

    apigw -->|POST /orders JWT| lambda_orders
    lambda_orders -->|create checkout| paypal_ext
    paypal_ext -->|webhook| sqs_webhook
    sqs_webhook --> lambda_webhook
    lambda_webhook -->|order.completed| eventbridge
    lambda_orders --> rds_orders
    lambda_orders -->|read credentials| secrets

    eventbridge -->|order.completed| sqs_coupon
    sqs_coupon --> lambda_coupon
    lambda_coupon -->|conditional write| dynamo_coupon
    lambda_coupon -->|append| dynamo_history

    eventbridge -->|order.completed| sqs_notify
    sqs_notify --> lambda_notify
    lambda_notify --> ses
    lambda_notify --> sns
    lambda_notify -->|check consent| dynamo_consent

    apigw -->|POST /checkout/redeem JWT| lambda_orders
    lambda_orders -->|validate coupon| lambda_coupon
    lambda_coupon -->|mark redeemed| dynamo_coupon

    admin_user --> apigw_priv
    apigw_priv --> lambda_admin
    lambda_admin --> rds_listings
    lambda_admin --> dynamo_coupon

    apigw -->|DELETE /users/me JWT| lambda_dsr
    lambda_dsr -->|erase PII| rds_listings
    lambda_dsr -->|erase PII| rds_orders
    lambda_dsr -->|tombstone| dynamo_history
    lambda_dsr -->|delete| dynamo_coupon
    lambda_dsr -->|delete| dynamo_consent

    lambda_webhook -->|read credentials| secrets

    class apigw,lambda_orders,lambda_coupon,lambda_webhook highrisk
    class lambda_listings,opensearch,rds_orders warning
    class cloudfront,cognito,waf,s3_static,eventbridge,sqs_coupon,sqs_notify,sqs_webhook,lambda_dsr,dynamo_consent,secrets clean
    class rds_listings,dynamo_coupon,dynamo_history,ses,sns,lambda_notify,lambda_admin,apigw_priv neutral
```
