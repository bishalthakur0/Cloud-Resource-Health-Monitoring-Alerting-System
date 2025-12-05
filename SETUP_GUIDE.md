# Setup Guide: Cloud Resource Health Monitoring & Alerting System

This guide walks you through setting up the monitoring system on AWS using Lambda, CloudWatch, and SNS.

## Prerequisites
- AWS Account
- AWS CLI installed and configured (optional, but recommended)

## Step 1: Create SNS Topic for Alerts
1.  Go to the **Amazon SNS** console.
2.  Click **Topics** -> **Create topic**.
3.  Select **Standard**.
4.  Name: `CloudHealthAlerts`.
5.  Click **Create topic**.
6.  Copy the **Topic ARN** (e.g., `arn:aws:sns:us-east-1:123456789012:CloudHealthAlerts`).
7.  Click **Create subscription**.
8.  Protocol: **Email**.
9.  Endpoint: Enter your email address.
10. Click **Create subscription**.
11. **Check your email** and confirm the subscription.

## Step 2: Create IAM Role for Lambda
1.  Go to the **IAM** console.
2.  Click **Roles** -> **Create role**.
3.  Trusted entity type: **AWS service**.
4.  Service or use case: **Lambda**.
5.  Click **Next**.
6.  Add permissions:
    - `CloudWatchReadOnlyAccess` (to read metrics)
    - `AmazonEC2ReadOnlyAccess` (to list instances)
    - `AmazonSNSFullAccess` (or create a custom policy to publish to your specific topic)
    - `AWSLambdaBasicExecutionRole` (for logging)
7.  Click **Next**.
8.  Role name: `CloudHealthMonitorRole`.
9.  Click **Create role**.

## Step 3: Deploy Lambda Function
1.  Go to the **Lambda** console.
2.  Click **Create function**.
3.  Select **Author from scratch**.
4.  Function name: `CloudHealthMonitor`.
5.  Runtime: **Python 3.12** (or latest).
6.  Architecture: **x86_64**.
7.  **Change default execution role** -> **Use an existing role** -> Select `CloudHealthMonitorRole`.
8.  Click **Create function**.
9.  In the **Code** source tab:
    - Copy the content of `monitor.py` into `lambda_function.py`.
    - Create a new file named `config.json` and paste your configuration.
10. Click **Deploy**.

## Step 4: Configure Schedule (EventBridge)
1.  In the Lambda function overview, click **Add trigger**.
2.  Select **EventBridge (CloudWatch Events)**.
3.  Rule: **Create a new rule**.
4.  Rule name: `DailyHealthCheck`.
5.  Schedule expression: `rate(1 hour)` or `cron(0 12 * * ? *)` (Daily at 12 PM UTC).
6.  Click **Add**.

## Step 5: Test
1.  In the Lambda console, click the **Test** tab.
2.  Create a new event (name: `TestEvent`, template: `apigateway-aws-proxy` - content doesn't matter much as we don't use the event body).
3.  Click **Test**.
4.  Check the **Execution results** and **CloudWatch Logs**.
