from sqs_client import SQSClient
from database import Database
from transformer import transform_event


def main():
    sqs = SQSClient()
    db = Database("postgresql://admin:password@localhost:5432/events_db")

    print("Starting SQS consumer...")
    while True:
        messages = sqs.fetch_messages()
        if not messages:
            print("Queue is empty. Exiting...")
            break 

        for msg in messages:
            receipt_handle = msg['ReceiptHandle']
            raw_body = msg['Body']

            transformed_event = transform_event(raw_body)
            
            if transformed_event and transformed_event.get("trip"):
                try:
                    db.insert_event(transformed_event)
                    sqs.delete_message(receipt_handle) 
                    print(f"Processed event ID: {transformed_event['id']}")
                except Exception as e:
                    print(f"Database error: {e}")
                    
            else:
                
                sqs.delete_message(receipt_handle)
                print("Skipped malformed message.")

if __name__ == "__main__":
    main()