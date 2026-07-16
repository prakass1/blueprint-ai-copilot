# Architecture Diagram

```mermaid
graph TD
    classDef compute  fill:#FFF2E8,color:#232F3E,stroke:#ED7100
    classDef storage  fill:#E8F5E9,color:#232F3E,stroke:#3F8624
    classDef network  fill:#EDE7F6,color:#232F3E,stroke:#8C4FFF
    classDef integrate fill:#FCE4EC,color:#232F3E,stroke:#E7157B
    classDef database fill:#F5E6F7,color:#232F3E,stroke:#C925D1
    classDef security fill:#FFEBEE,color:#232F3E,stroke:#DD344C
    classDef aiml     fill:#E0F2F1,color:#232F3E,stroke:#01A88D
    classDef monitor  fill:#F5F5F5,color:#232F3E,stroke:#666666
    classDef actor    fill:#232F3E,color:#fff,stroke:#000
    classDef extern   fill:#dae8fc,color:#232F3E,stroke:#6c8ebf

    subgraph Factory["Factory Network"]
        cameras(["IP Cameras
4K @ 1fps"])
        greengrass["IoT Greengrass
Edge Agent"]
    end

    subgraph AWS_Cloud["AWS eu-west-2"]

        subgraph Ingestion["Stream Ingestion"]
            kvs["Kinesis Video Streams"]
        end

        subgraph Processing["Image Processing"]
            lambda_proc["Lambda
Image Processor"]
            sqs_infer["SQS
Inference Queue"]
            kms["KMS
Encryption Keys"]
        end

        subgraph Storage_Layer["Storage"]
            s3_raw["S3 Raw Store
4K Originals → Glacier 30d"]
            s3_compressed["S3 Compressed Store
Portal Images → Expire 90d"]
        end

        subgraph ML["ML Platform"]
            sagemaker_ep["SageMaker
Crack Detection Endpoint"]
            sagemaker_train["SageMaker
Training Jobs"]
        end

        subgraph DataStores["Data Stores"]
            dynamodb["DynamoDB
Detection Results"]
            rds["RDS PostgreSQL
Equipment Registry"]
        end

        subgraph Portal["Web Portal"]
            cloudfront["CloudFront"]
            s3_spa["S3
React SPA"]
            apigw["API Gateway
+ WebSocket"]
            lambda_api["Lambda
Portal API"]
            cognito["Cognito
Staff Auth"]
        end

        subgraph Alerting["Alerting"]
            sns["SNS"]
            ses["SES"]
        end

        subgraph Monitoring["Auxiliary Services"]
            cloudwatch["CloudWatch"]
        end

    end

    staff(["Quality / Factory Staff"])
    datascientist(["Data Scientist"])

    cameras -->|1fps 4K stream| greengrass
    greengrass -->|secure HTTPS| kvs

    kvs -->|frame trigger| lambda_proc
    lambda_proc -->|store original| s3_raw
    lambda_proc -->|store compressed| s3_compressed
    lambda_proc -->|enqueue frame| sqs_infer
    lambda_proc -->|encrypt via| kms

    sqs_infer -->|frame ref| sagemaker_ep
    sagemaker_ep -->|result + confidence| dynamodb
    sagemaker_ep -->|crack detected| sns
    sns --> ses
    sns -->|push alert| apigw

    staff -->|HTTPS| cloudfront
    cloudfront --> s3_spa
    cloudfront --> apigw
    cognito -->|JWT| apigw
    apigw --> lambda_api
    lambda_api --> dynamodb
    lambda_api --> rds
    lambda_api -->|pre-signed URL| s3_compressed

    datascientist -->|trigger training| sagemaker_train
    sagemaker_train -->|read labelled images| s3_raw
    sagemaker_train -->|deploy updated model| sagemaker_ep

    cloudwatch -.->|monitors| kvs
    cloudwatch -.->|monitors| sagemaker_ep
    cloudwatch -.->|monitors| lambda_proc

    class greengrass compute
    class kvs integrate
    class lambda_proc,lambda_api compute
    class sqs_infer integrate
    class s3_raw,s3_compressed,s3_spa storage
    class kms security
    class sagemaker_ep,sagemaker_train aiml
    class dynamodb,rds database
    class cloudfront,apigw,cognito network
    class sns,ses integrate
    class cloudwatch monitor
    class staff,datascientist actor
    class cameras extern
```
