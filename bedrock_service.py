import boto3
from botocore.exceptions import ClientError, BotoCoreError
import re
import json

# AWS Configuration
session = boto3.Session(
    profile_name="mithil-s3",
    region_name="ap-south-1"
)

bedrock = session.client("bedrock-runtime")

MODEL_ID = "apac.amazon.nova-lite-v1:0"


# Structured Recipe Schema
tool_config = {
    "tools": [
        {
            "toolSpec": {
                "name": "extract_structured_recipe",
                "description": (
                    "Extract a complete structured recipe from spoken "
                    "cooking narration. Preserve all ingredients, "
                    "quantities, instructions and visual indicators."
                ),
                "inputSchema": {
                    "json": {
                        "type": "object",
                        "properties": {

                            "dish_name": {
                                "type": "string",
                                "description": "Name of the recipe."
                            },

                            "ingredients": {
                                "type": "array",
                                "items": {
                                    "type": "object",
                                    "properties": {
                                        "name": {
                                            "type": "string"
                                        },
                                        "quantity": {
                                            "type": "string",
                                            "description": (
                                                "Quantity as stated. "
                                                "Empty string if unknown."
                                            )
                                        },
                                        "unit": {
                                            "type": "string",
                                            "description": (
                                                "Measurement unit. "
                                                "Empty string if unknown."
                                            )
                                        },
                                        "notes": {
                                            "type": "string",
                                            "description": (
                                                "Additional details, "
                                                "substitutions or context. "
                                                "Empty string if none."
                                            )
                                        }
                                    },
                                    "required": [
                                        "name",
                                        "quantity",
                                        "unit",
                                        "notes"
                                    ]
                                }
                            },

                            "preparation_time": {
                                "type": "string",
                                "description": (
                                    "Preparation duration. "
                                    "Empty string if not stated."
                                )
                            },

                            "cooking_time": {
                                "type": "string",
                                "description": (
                                    "Total cooking duration. "
                                    "Empty string if not stated."
                                )
                            },

                            "servings": {
                                "type": "string",
                                "description": (
                                    "Number of servings. "
                                    "Empty string if not stated."
                                )
                            },

                            "instructions": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                }
                            },

                            "visual_indicators": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                },
                                "description": (
                                    "Visual and texture cues such as "
                                    "color changes, consistency, "
                                    "boiling and doneness."
                                )
                            },

                            "missing_information": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                },
                                "description": (
                                    "Information not provided in the "
                                    "narration, including missing "
                                    "quantities and durations."
                                )
                            },

                            "uncertain_information": {
                                "type": "array",
                                "items": {
                                    "type": "string"
                                },
                                "description": (
                                    "Ambiguous words, unclear ingredients "
                                    "or interpretations that need "
                                    "confirmation."
                                )
                            }
                        },

                        "required": [
                            "dish_name",
                            "ingredients",
                            "preparation_time",
                            "cooking_time",
                            "servings",
                            "instructions",
                            "visual_indicators",
                            "missing_information",
                            "uncertain_information"
                        ]
                    }
                }
            }
        }
    ],

    "toolChoice": {
        "tool": {
            "name": "extract_structured_recipe"
        }
    }
}

def generate_recipe(transcript: str) -> dict:
    prompt = f"""Extract the recipe from the narration below and return ONLY a valid JSON object (no markdown, no explanation).
Rules:
- Do NOT repeat any ingredient or step.
- Keep each ingredient as a short string (e.g., "1 cup Chana dal").
- Combine related actions into 8-12 concise instruction steps (max 2 sentences each).
- Output in English.

Use these exact keys:
{{
    "dish_name": "",
    "ingredients": [],
    "instructions": [],
    "visual_indicators": [],
    "missing_information": []
}}

Recipe narration:
{transcript}"""

    response = bedrock.converse(
        modelId="apac.amazon.nova-lite-v1:0",
        messages=[
            {
                "role": "user",
                "content": [{"text": prompt}]
            }
        ],
        inferenceConfig={
            "maxTokens": 5000,
            "temperature": 0.2
        }
    )

    print("Stop reason:", response.get("stopReason"))

    text = response["output"]["message"]["content"][0]["text"].strip()

    # Extract the JSON object even if the model wraps it in ```json ... ```
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        print("Model did not return valid JSON:\n", text)
        return None

    try:
        return json.loads(match.group(0))
    except json.JSONDecodeError as e:
        print("JSON parse error:", e)
        print("Raw output:\n", text)
        return None

# Test the function independently
if __name__ == "__main__":

    sample_transcript = """
    To prepare tea, take one cup of milk.
    Add one teaspoon of tea leaves and sugar
    according to taste. Boil for five minutes.
    """

    recipe = generate_recipe(sample_transcript)

    print("\n========== STRUCTURED RECIPE ==========\n")

    print(
        json.dumps(
            recipe,
            indent=4,
            ensure_ascii=False
        )
    )