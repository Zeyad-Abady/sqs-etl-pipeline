import boto3
import json

class SQSClient:
    def __init__(self, queue_name="test-queue", endpoint_url="http://localhost:4566"):
        self.sqs = boto3.client(
            'sqs',
            region_name='ap-south-1',
            endpoint_url=endpoint_url,
            aws_access_key_id='test',
            aws_secret_access_key='test'
        )

        self.queue_url = self.sqs.get_queue_url(QueueName=queue_name)['QueueUrl']

    def fetch_messages(self, max_messages=10, wait_time=10):
        response = self.sqs.receive_message(
            QueueUrl=self.queue_url,
            MaxNumberOfMessages=max_messages,
            WaitTimeSeconds=wait_time,
        )
        return response.get('Messages', [])

    def delete_message(self, receipt_handle):
        self.sqs.delete_message(
            QueueUrl=self.queue_url,
            ReceiptHandle=receipt_handle
        )