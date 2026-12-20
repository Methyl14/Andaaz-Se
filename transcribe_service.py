import uuid
import time
import boto3
from botocore.exceptions import ClientError
import json
import urllib.request

# AWS Configuration
session = boto3.Session(
    profile_name="mithil-s3",
    region_name="ap-south-1"
)

# Create Transcribe client
transcribe = session.client("transcribe")

def start_transcription(s3_file_uri, language="en-IN", media_format="mp3"):

    job_name = f"andaaz-se-{uuid.uuid4().hex[:8]}"

    try:
        response = transcribe.start_transcription_job(
            TranscriptionJobName=job_name,

            Media={
                "MediaFileUri": s3_file_uri
            },

            MediaFormat=media_format,

            LanguageCode=language
        )

        print("Transcription job started!")
        print("Job Name:", job_name)

        return job_name

    except ClientError as e:
        print("Transcription Error:", e)
        return None

def get_transcription_result(job_name):

    while True:

        response = transcribe.get_transcription_job(
            TranscriptionJobName=job_name
        )

        job = response["TranscriptionJob"]

        status = job["TranscriptionJobStatus"]

        print("Transcription status:", status)

        if status == "COMPLETED":

            transcript_uri = job["Transcript"]["TranscriptFileUri"]

            with urllib.request.urlopen(transcript_uri) as url:

                data = json.loads(url.read().decode())

            transcript = data["results"]["transcripts"][0]["transcript"]

            print("\nTranscription completed!")
            return transcript

        elif status == "FAILED":

            print("Transcription failed!")
            print(job.get("FailureReason", "Unknown error"))
            return None

        time.sleep(10)

def transcribe_audio(file_name, language="en-IN", media_format="mp3"):

    # Construct S3 file URI
    s3_file_uri = f"s3://mithil-cloud-storage-2026/{file_name}"

    print("\nStarting audio transcription...")

    # Start transcription
    job_name = start_transcription(
        s3_file_uri,
        language,
        media_format
    )

    if job_name is None:
        return None

    # Retrieve transcription
    transcript = get_transcription_result(job_name)

    return transcript

if __name__ == "__main__":

    try:
        response = transcribe.list_transcription_jobs(
            MaxResults=5
        )

        print("Amazon Transcribe connected successfully!")

        for job in response["TranscriptionJobSummaries"]:
            print(job["TranscriptionJobName"])

    except ClientError as e:
        print("AWS Error:", e)