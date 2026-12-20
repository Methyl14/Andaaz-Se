import os
import json

from cloud_storage import upload_file
from transcribe_service import transcribe_audio
from bedrock_service import generate_recipe


def process_audio():
    file_path = input("Enter audio/video file path: ").strip().strip('"')

    if not os.path.exists(file_path):
        print("File not found!")
        return

    media_format = file_path.rsplit(".", 1)[-1].lower()

    supported_formats = [
        "mp3", "mp4", "wav", "flac",
        "ogg", "webm", "amr"
    ]

    if media_format not in supported_formats:
        print("Unsupported file format!")
        return

    print("\nUploading file to Amazon S3...")

    file_name = upload_file(file_path)

    if file_name is None:
        print("Upload failed!")
        return

    print("Upload successful!")

    language = input(
        "\nEnter language code (default en-IN): "
    ).strip()

    if not language:
        language = "en-IN"

    print("\nTranscribing audio/video...")

    transcript = transcribe_audio(
        file_name,
        language,
        media_format
    )

    if not transcript:
        print("Transcription failed!")
        return

    print("\n========== TRANSCRIPTION ==========")
    print(transcript)

    print("\nExtracting structured recipe using Amazon Bedrock...")

    recipe = generate_recipe(transcript)

    if not recipe:
        print("Recipe extraction failed!")
        return

    print("\n========== STRUCTURED RECIPE ==========")
    print(json.dumps(recipe, indent=4, ensure_ascii=False))

    # Save the structured recipe locally
    output_file = "structured_recipe.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(recipe, file, indent=4, ensure_ascii=False)

    print(f"\nRecipe saved successfully as {output_file}")


if __name__ == "__main__":
    process_audio()