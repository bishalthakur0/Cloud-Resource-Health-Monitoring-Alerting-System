import boto3
import json
import logging
import datetime
import os

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        raise

def get_ec2_metrics(cw_client, instance_id, metric_name, namespace='AWS/EC2'):
    """Fetch a specific metric from CloudWatch for the last 5 minutes"""
    end_time = datetime.datetime.utcnow()
    start_time = end_time - datetime.timedelta(minutes=5)
    
    try:
        response = cw_client.get_metric_statistics(
            Namespace=namespace,
            MetricName=metric_name,
            Dimensions=[{'Name': 'InstanceId', 'Value': instance_id}],
            StartTime=start_time,
            EndTime=end_time,
            Period=300,
            Statistics=['Average']
        )
        
        datapoints = response.get('Datapoints', [])
        if datapoints:
            # Return the most recent data point
            return sorted(datapoints, key=lambda x: x['Timestamp'])[-1]['Average']
        return None
    except Exception as e:
        logger.error(f"Error fetching {metric_name} for {instance_id}: {e}")
        return None

def send_alert(sns_client, topic_arn, subject, message):
    """Publish alert to SNS"""
    try:
        sns_client.publish(
            TopicArn=topic_arn,
            Subject=subject,
            Message=message
        )
        logger.info(f"Alert sent: {subject}")
    except Exception as e:
        logger.error(f"Failed to send alert: {e}")

def lambda_handler(event, context):
    """Main Lambda entry point"""
    logger.info("Starting health check...")
    
    config = load_config()
    region = config.get('aws_region', 'us-east-1')
    thresholds = config.get('thresholds', {})
    target_instances = config.get('instance_ids', [])
    sns_topic_arn = config.get('sns_topic_arn')
    
    ec2 = boto3.client('ec2', region_name=region)
    cw = boto3.client('cloudwatch', region_name=region)
    sns = boto3.client('sns', region_name=region)
    
    # If no instances specified in config, fetch all running instances
    if not target_instances:
        try:
            response = ec2.describe_instances(Filters=[{'Name': 'instance-state-name', 'Values': ['running']}])
            for reservation in response['Reservations']:
                for instance in reservation['Instances']:
                    target_instances.append(instance['InstanceId'])
        except Exception as e:
            logger.error(f"Failed to describe instances: {e}")
            return
            
    logger.info(f"Checking instances: {target_instances}")
    
    for instance_id in target_instances:
        issues = []
        
        # 1. Check Instance Status
        try:
            status_resp = ec2.describe_instance_status(InstanceIds=[instance_id])
            if status_resp['InstanceStatuses']:
                state = status_resp['InstanceStatuses'][0]['InstanceState']['Name']
                status_check = status_resp['InstanceStatuses'][0]['InstanceStatus']['Status']
                system_check = status_resp['InstanceStatuses'][0]['SystemStatus']['Status']
                
                if state != 'running':
                    issues.append(f"Instance State is {state}")
                if status_check != 'ok' or system_check != 'ok':
                    issues.append(f"Status Checks failed: Instance={status_check}, System={system_check}")
            else:
                 # Instance might be stopped or not found
                 issues.append("Instance status not available (likely stopped or terminated)")
        except Exception as e:
            logger.error(f"Error checking status for {instance_id}: {e}")
            continue

        # 2. Check CPU Utilization
        cpu_avg = get_ec2_metrics(cw, instance_id, 'CPUUtilization')
        if cpu_avg is not None and cpu_avg > thresholds.get('cpu_percent', 80):
            issues.append(f"High CPU Utilization: {cpu_avg:.2f}% (Threshold: {thresholds['cpu_percent']}%)")
            
        # Note: Disk and Memory metrics are custom metrics and not available by default without CloudWatch Agent.
        # We will skip them here to avoid errors on standard instances, but the structure allows adding them easily.
        
        # 3. Alerting
        if issues:
            subject = f"ALARM: Health Issues Detected for {instance_id}"
            message = f"The following issues were detected for EC2 Instance {instance_id}:\n\n" + "\n".join(issues) + f"\n\nTimestamp: {datetime.datetime.utcnow()}"
            logger.warning(message)
            if sns_topic_arn:
                send_alert(sns, sns_topic_arn, subject, message)
        else:
            logger.info(f"Instance {instance_id} is healthy.")
            
    logger.info("Health check completed.")
    return {
        'statusCode': 200,
        'body': json.dumps('Health check completed')
    }

if __name__ == "__main__":
    # Local testing entry point
    lambda_handler(None, None)
