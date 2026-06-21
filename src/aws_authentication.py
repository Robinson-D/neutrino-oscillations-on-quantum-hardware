import os
os.environ['AWS_DEFAULT_REGION'] = "eu-west-2" # "us-west-1"
from dotenv import load_dotenv
import boto3
import sys

# Load environment variables
load_dotenv()

# Check if credentials are loaded
print("Access Key:", os.getenv('AWS_ACCESS_KEY_ID'))
print("Secret Key:", os.getenv('AWS_SECRET_ACCESS_KEY'))
print("Session Token:", os.getenv('AWS_SESSION_TOKEN'))

# Set the AWS region
#region =   "eu-west-2" # "us-west-1" 

# Initialize an AWS session using boto3
boto_session = boto3.Session(
    aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
    aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY'),
    aws_session_token=os.getenv('AWS_SESSION_TOKEN'),
   # region_name=region  # Ensure the region is set
)

# Validate the session
try:
    sts_client = boto_session.client("sts")
    identity = sts_client.get_caller_identity()
    print(f"Authenticated as: {identity}")
except Exception as e:
    print(f"Error authenticating to AWS: {e}")
    sys.exit(1)
