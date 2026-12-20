# Andaaz-Se
Andaaz-Se is an AI-powered platform that transforms audio and video recordings of traditional cooking recipes into well-structured, easy-to-follow recipes.

Traditional recipes are often passed down verbally through generations. Important details such as ingredient quantities, preparation methods, cooking durations, and visual indicators can easily be forgotten or lost. People may also lose the original audio or video recordings, making it difficult to recreate those recipes.

Andaaz-Se addresses this problem by allowing users to upload an audio or video recording of someone explaining a recipe. It uses Amazon S3 to store the uploaded media, Amazon Transcribe to convert speech into text, and Amazon Bedrock to extract and organize the information into a structured recipe.

Currently, the platform supports Hindi, English, and Gujarati. It provides:

Recipe name and ingredients with quantities.

Preparation and cooking durations, when mentioned.

Step-by-step cooking instructions.

Visual indicators to help identify cooking stages and doneness.

Identification of missing or uncertain information rather than making up details.

Users can also save their extracted recipes in a personal Recipe Library and access them later, even if they have lost the original audio or video recording.

Andaaz-Se is designed for home cooks, families, and anyone who wants to preserve traditional recipes and make them accessible to future generations. Our goal is not just to digitize recipes, but to preserve the cooking knowledge and traditions behind them.

My project, **Andaaz-Se**, uses AWS cloud services to transform traditional recipe recordings into structured digital recipes.

We have integrated the following AWS services:

**1. Amazon S3 (Cloud Storage)**
- Used to store uploaded audio and video recordings of recipes.
- Stores the extracted structured recipe data in JSON format.
- Maintains a Recipe Library, allowing users to retrieve previously saved recipes even if they lose their original recordings.

**2. Amazon Transcribe (Speech-to-Text)**
- Converts speech from uploaded audio and video files into text transcripts.
- Supports our multilingual recipe-processing workflow, including Hindi, English, and Gujarati.

**3. Amazon Bedrock (Generative AI)**
- Uses the Amazon Nova Lite foundation model through the Converse API.
- Processes the generated transcript and extracts structured recipe information.
- Identifies ingredients, quantities, preparation time, cooking time, step-by-step instructions, and visual indicators.
- Identifies missing or uncertain information instead of inventing recipe details.
- Uses structured tool calling to generate consistent JSON output.

**4. AWS SDK for Python (Boto3)**
- Used to integrate our Python application with Amazon S3, Amazon Transcribe, and Amazon Bedrock.
- Handles cloud operations such as uploading and retrieving files, starting transcription jobs, and invoking the foundation model.

**AWS Open-Source Stack:**
We primarily used AWS-managed services rather than directly integrating AWS open-source projects. Our application is built using Python and Streamlit, with Boto3 as the AWS SDK for Python.

By combining these services, we built an end-to-end cloud-based AI application that preserves traditional cooking knowledge and makes it accessible for future use.
