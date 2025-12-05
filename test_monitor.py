import unittest
from unittest.mock import MagicMock, patch
import json
import monitor

class TestCloudHealthMonitor(unittest.TestCase):

    def setUp(self):
        self.config = {
            "aws_region": "us-east-1",
            "instance_ids": ["i-1234567890abcdef0"],
            "thresholds": {
                "cpu_percent": 80,
                "disk_percent": 75,
                "memory_percent": 80
            },
            "sns_topic_arn": "arn:aws:sns:us-east-1:123456789012:CloudHealthAlerts"
        }

    @patch('monitor.load_config')
    @patch('boto3.client')
    def test_healthy_instance(self, mock_boto_client, mock_load_config):
        # Setup mocks
        mock_load_config.return_value = self.config
        
        mock_ec2 = MagicMock()
        mock_cw = MagicMock()
        mock_sns = MagicMock()
        
        mock_boto_client.side_effect = lambda service, region_name: {
            'ec2': mock_ec2,
            'cloudwatch': mock_cw,
            'sns': mock_sns
        }[service]

        # Mock EC2 Status
        mock_ec2.describe_instance_status.return_value = {
            'InstanceStatuses': [{
                'InstanceState': {'Name': 'running'},
                'InstanceStatus': {'Status': 'ok'},
                'SystemStatus': {'Status': 'ok'}
            }]
        }

        # Mock CloudWatch Metrics (Low CPU)
        mock_cw.get_metric_statistics.return_value = {
            'Datapoints': [{'Timestamp': '2023-01-01', 'Average': 10.0}]
        }

        # Run Handler
        monitor.lambda_handler(None, None)

        # Verify SNS was NOT called
        mock_sns.publish.assert_not_called()

    @patch('monitor.load_config')
    @patch('boto3.client')
    def test_high_cpu_alert(self, mock_boto_client, mock_load_config):
        # Setup mocks
        mock_load_config.return_value = self.config
        
        mock_ec2 = MagicMock()
        mock_cw = MagicMock()
        mock_sns = MagicMock()
        
        mock_boto_client.side_effect = lambda service, region_name: {
            'ec2': mock_ec2,
            'cloudwatch': mock_cw,
            'sns': mock_sns
        }[service]

        # Mock EC2 Status
        mock_ec2.describe_instance_status.return_value = {
            'InstanceStatuses': [{
                'InstanceState': {'Name': 'running'},
                'InstanceStatus': {'Status': 'ok'},
                'SystemStatus': {'Status': 'ok'}
            }]
        }

        # Mock CloudWatch Metrics (High CPU)
        mock_cw.get_metric_statistics.return_value = {
            'Datapoints': [{'Timestamp': '2023-01-01', 'Average': 95.0}]
        }

        # Run Handler
        monitor.lambda_handler(None, None)

        # Verify SNS WAS called
        mock_sns.publish.assert_called_once()
        call_args = mock_sns.publish.call_args[1]
        self.assertIn("High CPU Utilization", call_args['Message'])
        self.assertIn("95.00%", call_args['Message'])

    @patch('monitor.load_config')
    @patch('boto3.client')
    def test_stopped_instance_alert(self, mock_boto_client, mock_load_config):
        # Setup mocks
        mock_load_config.return_value = self.config
        
        mock_ec2 = MagicMock()
        mock_cw = MagicMock()
        mock_sns = MagicMock()
        
        mock_boto_client.side_effect = lambda service, region_name: {
            'ec2': mock_ec2,
            'cloudwatch': mock_cw,
            'sns': mock_sns
        }[service]

        # Mock EC2 Status (Stopped)
        mock_ec2.describe_instance_status.return_value = {
            'InstanceStatuses': [{
                'InstanceState': {'Name': 'stopped'},
                'InstanceStatus': {'Status': 'ok'}, # Status is irrelevant if stopped
                'SystemStatus': {'Status': 'ok'}
            }]
        }

        # Run Handler
        monitor.lambda_handler(None, None)

        # Verify SNS WAS called
        mock_sns.publish.assert_called_once()
        call_args = mock_sns.publish.call_args[1]
        self.assertIn("Instance State is stopped", call_args['Message'])

if __name__ == '__main__':
    unittest.main()
