import boto3
import time
from datetime import datetime

# AWS clients
cloudwatch = boto3.client('cloudwatch', region_name='us-east-1')
logs = boto3.client('logs', region_name='us-east-1')

LOG_GROUP = 'recruitment-logs'
LOG_STREAM = 'recruitment-stream'

# Sample recruitment data
candidates = [
    {"name": "Rahul", "role": "Developer", "status": "Selected"},
    {"name": "Priya", "role": "Tester", "status": "Rejected"},
    {"name": "Aman", "role": "Developer", "status": "Selected"},
]

# Create log group
def create_log_group():
    try:
        logs.create_log_group(logGroupName=LOG_GROUP)
    except logs.exceptions.ResourceAlreadyExistsException:
        pass

# Create log stream
def create_log_stream():
    try:
        logs.create_log_stream(
            logGroupName=LOG_GROUP,
            logStreamName=LOG_STREAM
        )
    except logs.exceptions.ResourceAlreadyExistsException:
        pass

# Send log
def send_log(message):
    timestamp = int(time.time() * 1000)
    logs.put_log_events(
        logGroupName=LOG_GROUP,
        logStreamName=LOG_STREAM,
        logEvents=[
            {
                'timestamp': timestamp,
                'message': message
            }
        ]
    )

# Send metrics
def send_metrics(selected, rejected):
    cloudwatch.put_metric_data(
        Namespace='RecruitmentSystem',
        MetricData=[
            {
                'MetricName': 'SelectedCandidates',
                'Value': selected,
                'Unit': 'Count'
            },
            {
                'MetricName': 'RejectedCandidates',
                'Value': rejected,
                'Unit': 'Count'
            }
        ]
    )

# Main logic
def process_candidates():
    selected = 0
    rejected = 0

    for c in candidates:
        msg = f"{c['name']} applied for {c['role']} - {c['status']}"
        send_log(msg)

        if c["status"] == "Selected":
            selected += 1
        else:
            rejected += 1

    send_metrics(selected, rejected)
    print(f"Selected: {selected}, Rejected: {rejected}")

if __name__ == "__main__":
    create_log_group()
    create_log_stream()

    print("Running Recruitment System...")

    process_candidates()

    send_log(f"Process completed at {datetime.now()}")

    print("Done ✅")