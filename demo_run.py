import monitor
from unittest.mock import MagicMock, patch
import logging
import sys

# Configure logging to show info in console
logging.basicConfig(stream=sys.stdout, level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def run_demo():
    print("--- STARTING DEMO RUN ---")
    print("Simulating AWS Environment...")

    # Mock Config
    mock_config = {
        "aws_region": "us-east-1",
        "instance_ids": ["i-healthy-1", "i-critical-cpu"],
        "thresholds": {
            "cpu_percent": 80,
            "disk_percent": 75,
            "memory_percent": 80
        },
        "sns_topic_arn": "arn:aws:sns:us-east-1:123456789012:CloudHealthAlerts"
    }

    # Mock Boto3 Client
    mock_ec2 = MagicMock()
    mock_cw = MagicMock()
    mock_sns = MagicMock()

    # 1. Setup Mock EC2 Responses
    # i-healthy-1: Running, OK
    # i-critical-cpu: Running, OK
    mock_ec2.describe_instance_status.return_value = {
        'InstanceStatuses': [{
            'InstanceState': {'Name': 'running'},
            'InstanceStatus': {'Status': 'ok'},
            'SystemStatus': {'Status': 'ok'}
        }]
    }

    # 2. Setup Mock CloudWatch Responses
    def get_metric_side_effect(**kwargs):
        instance_id = kwargs['Dimensions'][0]['Value']
        if instance_id == 'i-healthy-1':
            return {'Datapoints': [{'Timestamp': '2023-01-01', 'Average': 15.0}]} # Low CPU
        elif instance_id == 'i-critical-cpu':
            return {'Datapoints': [{'Timestamp': '2023-01-01', 'Average': 92.5}]} # High CPU
        return {}

    mock_cw.get_metric_statistics.side_effect = get_metric_side_effect

    # 3. Apply Patches
    with patch('monitor.load_config', return_value=mock_config):
        with patch('boto3.client', side_effect=lambda service, region_name: {'ec2': mock_ec2, 'cloudwatch': mock_cw, 'sns': mock_sns}[service]):
            
            print("\n>> Executing Health Check Logic...")
            monitor.lambda_handler(None, None)
            
            print("\n>> Verifying Alerts...")
            if mock_sns.publish.called:
                print("[SUCCESS] SNS Publish called!")
                call_args = mock_sns.publish.call_args[1]
                print(f"Subject: {call_args['Subject']}")
                print(f"Message Snippet: {call_args['Message'].splitlines()[0]}...")
            else:
                print("[ERROR] No alerts sent (Unexpected for demo)")

    print("\n--- DEMO RUN COMPLETE ---")

if __name__ == "__main__":
    run_demo()
