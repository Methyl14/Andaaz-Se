import boto3

# Connect to AWS using our configured profile
session = boto3.Session(
    profile_name="mithil-s3",
    region_name="ap-south-1"
)

# Create an S3 client
s3 = session.client("s3")

# Our bucket name
bucket_name = "mithil-cloud-storage-2026"

# Retrieve objects from the bucket
response = s3.list_objects_v2(
    Bucket=bucket_name
)

# Display the files
if "Contents" in response:
    print("Files inside your S3 bucket:\n")

    for obj in response["Contents"]:
        print(f"File: {obj['Key']}")
        print(f"Size: {obj['Size']} bytes")
        print("----------------------")
else:
    print("Your bucket is empty!")