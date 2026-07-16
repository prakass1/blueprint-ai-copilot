# Architecture Diagram

```mermaid
graph TD
    subgraph Public["Public Internet"]
        AnonUser(["Anonymous User"])
        AuthUser(["Authenticated User"])
    end

    subgraph AWS["AWS Cloud us-east-1"]
        subgraph APILayer["API Layer"]
            APIGW["API Gateway
myapp-api"]
            CognitoAuth["Cognito Authorizer
HIGH: Token unverified in app"]
        end
        subgraph Identity["Identity"]
            Cognito["Cognito User Pool
myapp-users"]
        end
        subgraph Compute["Compute"]
            LambdaViewer["Lambda
myapp-image-viewer
HIGH: No timeout or DLQ"]
            LambdaUploader["Lambda
myapp-image-uploader
HIGH: No concurrency limit"]
        end
        subgraph Storage["Storage"]
            S3Private["S3
myapp-private-images
HIGH: No encryption"]
            S3Public["S3
myapp-public-uploads
MEDIUM: No bucket policy"]
        end
        subgraph IAMGroup["IAM"]
            IAMRole["IAM Role
myapp-lambda-exec
HIGH: s3-star on star"]
        end
        subgraph Runtime["Container Runtime"]
            Docker["Docker
python:3.11-slim
HIGH: Runs as root"]
        end
    end

    AnonUser -->|"POST /upload no auth"| APIGW
    AuthUser -->|"GET/DELETE /images Bearer token"| APIGW
    APIGW -->|"POST /upload NONE auth"| LambdaUploader
    APIGW -->|"GET/DELETE /images"| CognitoAuth
    CognitoAuth -->|"validates token"| Cognito
    CognitoAuth -->|"HIGH: app bypasses verify"| LambdaViewer
    LambdaViewer -->|"list/delete no retry"| S3Private
    LambdaUploader -->|"put object no retry no timeout"| S3Public
    LambdaViewer -.->|"assumes"| IAMRole
    LambdaUploader -.->|"assumes"| IAMRole
    Docker -.->|"hosts"| LambdaViewer
    Docker -.->|"hosts"| LambdaUploader

    classDef highrisk fill:#ff4444,color:#fff,stroke:#cc0000
    classDef warning fill:#ff9900,color:#fff,stroke:#cc7700
    classDef clean fill:#2da44e,color:#fff,stroke:#1a7a35
    classDef neutral fill:#0f62fe,color:#fff,stroke:#0043ce

    class CognitoAuth,LambdaViewer,LambdaUploader,S3Private,IAMRole,Docker highrisk
    class S3Public,APIGW warning
    class Cognito clean
    class AnonUser,AuthUser neutral
```
