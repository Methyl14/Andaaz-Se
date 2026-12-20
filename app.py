import streamlit as st
import sys
import os
import json
import tempfile

sys.path.append(
    os.path.join(os.path.dirname(__file__), "aws-s3-project")
)

from cloud_storage import upload_file
from transcribe_service import transcribe_audio
from bedrock_service import generate_recipe
from recipe_storage import save_recipe, get_saved_recipes


# Application configuration
st.set_page_config(
    page_title="Andaaz Se",
    page_icon="🍲",
    layout="centered"
)

#Styling using CSS

st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: var(--background-color);
    color: var(--text-color);
}

/* Main container */
.block-container {
    max-width: 900px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Headings */
h1, h2, h3 {
    color: var(--text-color) !important;
    font-family: Georgia, serif;
}

h1 {
    font-size: 3rem !important;
    text-align: center;
}

/* Paragraphs */
p, label, li {
    color: var(--text-color);
}

/* Buttons */
.stButton > button {
    background-color: #A64B2A;
    color: white;
    border: none;
    border-radius: 10px;
    padding: 0.65rem 1.5rem;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #783F27;
    color: white;
    border: none;
}

/* File uploader */
[data-testid="stFileUploader"] {
    border: 2px dashed #C58B68;
    border-radius: 15px;
    padding: 15px;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: var(--secondary-background-color);
    padding: 15px;
    border-radius: 12px;
    border: 1px solid var(--text-color);
}

/* Expanders */
[data-testid="stExpander"] {
    background-color: var(--secondary-background-color);
    border-radius: 12px;
}

/* Download button */
.stDownloadButton > button {
    background-color: #435D45;
    color: white;
    border-radius: 10px;
    width: 100%;
}

/* Dividers */
hr {
    border-color: var(--text-color);
    opacity: 0.2;
}

/* Recipe title card */
.recipe-header {
    background: linear-gradient(135deg, #783F27, #A64B2A);
    padding: 25px;
    border-radius: 16px;
    color: white;
    margin: 20px 0;
}

.recipe-header h2 {
    color: white !important;
    margin-bottom: 5px;
}

/* Ingredient cards */
.ingredient-card {
    background: var(--secondary-background-color);
    border: 1px solid #C58B68;
    border-radius: 10px;
    padding: 13px 16px;
    margin-bottom: 10px;
}

/* Cooking steps */
.step-card {
    background: var(--secondary-background-color);
    border-left: 4px solid #A64B2A;
    border-radius: 8px;
    padding: 15px;
    margin-bottom: 14px;
}

/* Step number */
.step-number {
    color: #D17A4A;
    font-weight: bold;
    font-size: 14px;
    margin-bottom: 5px;
}

/* Information cards */
.info-card {
    background: var(--secondary-background-color);
    border-radius: 10px;
    padding: 15px;
    margin-bottom: 10px;
}

</style>
""", unsafe_allow_html=True)

# Application heading
st.title("🍲 Andaaz Se")

st.subheader("Preserving traditional recipes through AI")

st.write(
    "Transform your grandmother's cooking instructions "
    "into structured recipes using Artificial Intelligence."
)

st.divider()


# Language selection
language = st.selectbox(
    "Select the language of your cooking instructions",
    options=[
        "English (India)",
        "Hindi",
        "Gujarati",
        "English (US)"
    ],
    index=0
)

language_codes = {
    "English (India)": "en-IN",
    "Hindi": "hi-IN",
    "Gujarati": "gu-IN",
    "English (US)": "en-US"
}


# File uploader
audio_file = st.file_uploader(
    "Upload your cooking instructions",
    type=["mp3", "wav", "mp4", "flac", "ogg", "webm", "amr"]
)


# Generate button
if st.button("Generate Recipe", type="primary"):

    if audio_file is None:
        st.warning("Please upload an audio or video file first.")

    else:

        file_extension = audio_file.name.rsplit(".", 1)[-1].lower()

        temp_path = None

        try:
            # Save uploaded file temporarily
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=f".{file_extension}"
            ) as temp_file:

                temp_file.write(audio_file.getbuffer())
                temp_path = temp_file.name


            # Step 1: Upload to S3
            with st.spinner("Uploading your file to Amazon S3..."):

                file_name = upload_file(temp_path)

            if file_name is None:
                st.error("File upload failed!")
                st.stop()

            st.success("File uploaded successfully!")


            # Step 2: Transcription
            with st.spinner("Transcribing your cooking instructions..."):

                transcript = transcribe_audio(
                    file_name,
                    language_codes[language],
                    file_extension
                )

            if not transcript:
                st.error("Transcription failed!")
                st.stop()

            with st.expander("View Transcription"):
                st.write(transcript)


            # Step 3: Recipe extraction
            with st.spinner("Extracting your traditional recipe using AI..."):

                recipe = generate_recipe(transcript)

                # Save recipe to Amazon S3
            with st.spinner("Preserving your recipe in our library..."):
                recipe_id = save_recipe(recipe)

            if recipe_id:
                st.success("Your recipe has been saved to your Recipe Library! 🎉")
            else:
                st.warning("Recipe generated, but could not be saved.")

                if not recipe:
                    st.error("Recipe extraction failed!")
                    st.stop()

            # Step 4: Display structured recipe

            st.divider()

            st.header("🍲 Your Recipe")

            # Recipe title
            dish_name = recipe.get("dish_name", "Untitled Recipe")

            st.markdown(
                f"""
                <div class="recipe-header">
                    <h2>{dish_name}</h2>
                    <p style="color:white;">
                        Your traditional recipe, preserved with AI.
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )


            # Cooking information
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "⏱️ Preparation",
                    recipe.get("preparation_time") or "Unknown"
                )

            with col2:
                st.metric(
                    "🔥 Cooking",
                    recipe.get("cooking_time") or "Unknown"
                )

            with col3:
                st.metric(
                    "🍽️ Servings",
                    recipe.get("servings") or "Unknown"
                )


            st.divider()


            # Ingredients
            st.subheader("🥕 Ingredients")

            ingredients = recipe.get("ingredients", [])

            if ingredients:

                for ingredient in ingredients:

                    if isinstance(ingredient, dict):

                        name = ingredient.get("name", "")
                        quantity = ingredient.get("quantity", "")
                        unit = ingredient.get("unit", "")
                        notes = ingredient.get("notes", "")

                        quantity_text = f"{quantity} {unit}".strip()

                        st.markdown(
                            f"""
                            <div class="ingredient-card">
                                <strong>🥄 {name}</strong>
                                <span style="float:right;">
                                    {quantity_text}
                                </span>
                                <br>
                                <small>{notes}</small>
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                    else:
                        st.markdown(
                            f'<div class="ingredient-card">🥄 {ingredient}</div>',
                            unsafe_allow_html=True
                        )

            else:
                st.info("No ingredients identified.")


            st.divider()


            # Cooking instructions
            st.subheader("👨‍🍳 Cooking Instructions")

            instructions = recipe.get("instructions", [])

            if instructions:

                for i, instruction in enumerate(instructions, start=1):

                    st.markdown(
                        f"""
                        <div class="step-card">
                            <div class="step-number">STEP {i}</div>
                            <div>{instruction}</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            else:
                st.info("No cooking instructions identified.")


            st.divider()


            # Visual indicators
            st.subheader("👀 Visual Indicators")

            indicators = recipe.get("visual_indicators", [])

            if indicators:

                for indicator in indicators:
                    st.markdown(
                        f"""
                        <div class="info-card">
                            👁️ {indicator}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            else:
                st.info("No visual indicators identified.")


            # Missing information
            missing = recipe.get("missing_information", [])

            if missing:

                st.subheader("⚠️ Missing Information")

                for item in missing:
                    st.warning(item)


            # Uncertain information
            uncertain = recipe.get("uncertain_information", [])

            if uncertain:

                st.subheader("❓ Information to Verify")

                for item in uncertain:
                    st.info(item)


            # Download recipe
            st.divider()

            recipe_json = json.dumps(
                recipe,
                indent=4,
                ensure_ascii=False
)

            st.download_button(
            label="📥 Download Recipe (JSON)",
            data=recipe_json,
            file_name="structured_recipe.json",
            mime="application/json"
)

            st.success("Your recipe has been preserved successfully! 🎉")

        except Exception as e:

            st.error(f"Something went wrong: {str(e)}")


        finally:

            if temp_path and os.path.exists(temp_path):
                os.remove(temp_path)
                
# Recipe Library
st.divider()

st.header("📚 Your Recipe Library")

if st.button("View Saved Recipes"):

    with st.spinner("Loading your recipes..."):

        saved_recipes = get_saved_recipes()

    if saved_recipes:

        st.success(f"{len(saved_recipes)} recipes found!")

        for index, saved_recipe in enumerate(saved_recipes):

            dish_name = saved_recipe.get(
                "dish_name", "Untitled Recipe"
            )

            with st.expander(f"🍲 {dish_name}"):

                st.write("**Ingredients**")

                for ingredient in saved_recipe.get("ingredients", []):
                    if isinstance(ingredient, dict):
                        st.write(
                            f"- {ingredient.get('name', '')}: "
                            f"{ingredient.get('quantity', '')} "
                            f"{ingredient.get('unit', '')}"
                        )
                    else:
                        st.write(f"- {ingredient}")

                st.write("**Cooking Instructions**")

                for i, instruction in enumerate(
                    saved_recipe.get("instructions", []), 1
                ):
                    st.write(f"{i}. {instruction}")

                st.download_button(
                    "📥 Download Recipe",
                    data=json.dumps(
                        saved_recipe,
                        indent=4,
                        ensure_ascii=False
                    ),
                    file_name=f"{dish_name}.json",
                    mime="application/json",
                    key=f"download_recipe_{index}"
                )

    else:
        st.info("Your recipe library is empty. Generate your first recipe!")                