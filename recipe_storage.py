import boto3
import json
import uuid
from datetime import datetime, timezone
from botocore.exceptions import ClientError

# AWS configuration
session = boto3.Session(
    profile_name="mithil-s3",
    region_name="ap-south-1"
)

s3 = session.client("s3")

BUCKET_NAME = "mithil-cloud-storage-2026"
RECIPE_FOLDER = "recipes/"


def save_recipe(recipe):
    try:
        recipe_id = str(uuid.uuid4())

        recipe["recipe_id"] = recipe_id
        recipe["created_at"] = datetime.now(
            timezone.utc
        ).isoformat()

        dish_name = recipe.get("dish_name", "recipe")
        safe_name = "".join(
            c if c.isalnum() else "_"
            for c in dish_name
        )

        file_name = f"{RECIPE_FOLDER}{safe_name}_{recipe_id[:8]}.json"

        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=file_name,
            Body=json.dumps(
                recipe,
                ensure_ascii=False,
                indent=4
            ).encode("utf-8"),
            ContentType="application/json"
        )

        return recipe_id

    except ClientError as e:
        print("Error saving recipe:", e)
        return None


def get_saved_recipes():
    try:
        response = s3.list_objects_v2(
            Bucket=BUCKET_NAME,
            Prefix=RECIPE_FOLDER
        )

        recipes = []

        for item in response.get("Contents", []):

            file_response = s3.get_object(
                Bucket=BUCKET_NAME,
                Key=item["Key"]
            )

            recipe = json.loads(
                file_response["Body"].read().decode("utf-8")
            )

            recipes.append(recipe)

        recipes.sort(
            key=lambda x: x.get("created_at", ""),
            reverse=True
        )

        return recipes

    except ClientError as e:
        print("Error retrieving recipes:", e)
        return []