import boto3
import os

from botocore.exceptions import (
    ClientError,
    NoCredentialsError,
    BotoCoreError
)
# AWS Configuration
session = boto3.Session(
    profile_name="mithil-s3",
    region_name="ap-south-1"
)

s3 = session.client("s3")

BUCKET_NAME = "mithil-cloud-storage-2026"


# Upload Function
def upload_file(file_path):

    try:

        if not os.path.isfile(file_path):
            print("Error: File does not exist!")
            return

        file_name = os.path.basename(file_path)

        s3.upload_file(
            file_path,
            BUCKET_NAME,
            file_name
        )

        print(f"Successfully uploaded: {file_name}")

        return file_name

    except FileNotFoundError:
        print("Error: File not found!")

    except NoCredentialsError:
        print("Error: AWS credentials not found!")

    except ClientError as e:
        print("AWS Error:", e)

        return None

    except BotoCoreError as e:
        print("Boto3 Error:", e)


# Download Function
def download_file(file_name, download_path):

    try:

        s3.download_file(
            BUCKET_NAME,
            file_name,
            download_path
        )

        print(f"Successfully downloaded: {file_name}")

    except NoCredentialsError:
        print("Error: AWS credentials not found!")

    except ClientError as e:
        error_code = e.response["Error"]["Code"]

        if error_code == "404":
            print("Error: File does not exist in S3!")

        else:
            print("AWS Error:", e)

    except BotoCoreError as e:
        print("Boto3 Error:", e)

    except OSError as e:
        print("Local file error:", e)

def format_file_size(size):

    if size < 1024:
        return f"{size} B"

    elif size < 1024**2:
        return f"{size / 1024:.2f} KB"

    elif size < 1024**3:
        return f"{size / (1024**2):.2f} MB"

    else:
        return f"{size / (1024**3):.2f} GB"        

def list_files():

    try:

        paginator = s3.get_paginator("list_objects_v2")

        pages = paginator.paginate(
            Bucket=BUCKET_NAME
        )

        file_count = 0

        print("\n====================== YOUR CLOUD FILES ======================")

        print(f"{'FILE NAME':<35} {'SIZE':<15} {'LAST MODIFIED'}")

        print("-" * 75)

        for page in pages:

            if "Contents" in page:

                for obj in page["Contents"]:

                    file_name = obj["Key"]

                    file_size = format_file_size(obj["Size"])

                    last_modified = obj["LastModified"].strftime(
                        "%d-%m-%Y %H:%M"
                    )

                    print(
                        f"{file_name:<35} "
                        f"{file_size:<15} "
                        f"{last_modified}"
                    )

                    file_count += 1

        print("-" * 75)

        print(f"Total files: {file_count}")

        if file_count == 0:
            print("Your bucket is empty.")

    except NoCredentialsError:
        print("Error: AWS credentials not found!")

    except ClientError as e:
        print("AWS Error:", e)

    except BotoCoreError as e:
        print("Boto3 Error:", e)

    except Exception as e:
        print("Unexpected error:", e)

    input("\nPress Enter to return to the main menu...") 

def delete_file(file_name):

    try:

        s3.delete_object(
            Bucket=BUCKET_NAME,
            Key=file_name
        )

        print(f"{file_name} deleted successfully!")

    except NoCredentialsError:
        print("Error: AWS credentials not found!")

    except ClientError as e:
        print("AWS Error:", e)

    except BotoCoreError as e:
        print("Boto3 Error:", e)        

# Main Menu
def main():

    while True:

        print("\n========== ANDAAZ-SE ==========")
        print("      CLOUD STORAGE MANAGER")
        print("================================")

        print("1. Upload a file")
        print("2. Download a file")
        print("3. List all files")
        print("4. Delete a file")
        print("5. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":

            file_path = input("Enter file path: ")
            upload_file(file_path)

        elif choice == "2":

            file_name = input("Enter file name: ")
            download_path = input("Enter download destination: ")

            download_file(file_name, download_path)

        elif choice == "3":

            list_files()

        elif choice == "4":

         file_name = input("Enter file name to delete: ")

         confirmation = input(
            f"Are you sure you want to delete '{file_name}'? (yes/no): "
           )

         if confirmation.lower() == "yes":

            delete_file(file_name)

         elif confirmation.lower() == "no":

             print("Deletion cancelled!")

         else:

            print("Invalid confirmation! Deletion cancelled.")

        elif choice == "5":

            print("Thank you for using Andaaz-Se!")
            break

        else:

            print("Invalid choice! Please enter a number between 1 and 5.")


if __name__ == "__main__":
    main()