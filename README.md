# Cloud Resource Health Monitoring & Alerting System

## 📘 Project Overview
The **Cloud Resource Health Monitoring & Alerting System** is a lightweight cloud-operations tool designed to automatically monitor key health metrics of cloud resources (AWS EC2), detect anomalies, and alert users when resources reach unhealthy or critical thresholds.

This system automates daily health checks and provides actionable insights for troubleshooting, simulating real-world DevOps operational workflows.

## 🎯 Objectives
- **Real-time Monitoring**: Monitor compute resources (AWS EC2).
- **Automated Health Checks**: Replace manual checks with automated scripts.
- **Alerting**: Trigger SNS email alerts for critical issues.
- **Operational Efficiency**: Reduce manual overhead and response time.

## 🧩 Key Features

### Functional Requirements
1.  **Resource Health Monitoring**:
    - CPU Utilization (%)
    - Instance Status (running/stopped/impaired)
    - *Note: Disk & Memory usage require CloudWatch Agent installation on EC2 instances.*
2.  **Alerts & Notifications**:
    - Triggers when: CPU > 80%, Instance != running.
    - Notification via AWS SNS (Email).
3.  **Automation**:
    - Runs via AWS Lambda triggered by EventBridge (CloudWatch Events).
4.  **Logging**:
    - Execution logs and alert history stored in CloudWatch Logs.

### Non-Functional Requirements
- **Scalability**: Supports multiple instances.
- **Reliability**: Fail-safe execution.
- **Security**: Least privilege IAM roles.
- **Cost Optimization**: Uses AWS Free Tier eligible resources.

## 🏛️ System Architecture

```mermaid
graph TD
    A[EventBridge Schedule] -->|Triggers| B[AWS Lambda Function];
    B -->|Fetch Metrics| C[CloudWatch Metrics];
    B -->|Check Status| D[EC2 API];
    B -->|Evaluate Thresholds| E{Is Healthy?};
    E -- No -->|Publish Alert| F[SNS Topic];
    F -->|Send Email| G[User];
    E -- Yes --> H[Log Success];
    B -->|Log Execution| I[CloudWatch Logs];
```

## 🖥️ Technical Implementation
- **Language**: Python 3.x
- **SDK**: Boto3 (AWS SDK for Python)
- **Services**: Lambda, CloudWatch, SNS, EventBridge.

## 🚀 Getting Started

### Prerequisites
- AWS Account
- Python 3.x installed locally
- AWS CLI configured (optional, for local testing)

### Installation
1.  Clone the repository.
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  Configure `config.json` with your Instance IDs and thresholds.
4.  Deploy to AWS Lambda (see [SETUP_GUIDE.md](SETUP_GUIDE.md)).

## 📄 Documentation
- [Setup Guide](SETUP_GUIDE.md) - Detailed instructions for IAM, Lambda, and SNS setup.
- [Implementation Plan](implementation_plan.md) - Technical roadmap.
