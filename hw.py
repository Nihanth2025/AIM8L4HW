import re
import streamlit as st
from google import genai
from google.genai import types
from PIL import Image
from io import BytesIO
from config import GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)
def is_prompt_safe(prompt: str) -> bool:
    
    
    forbidden_keywords=[
        "violence", "weapon", "gun", "blood", "death", "kill", "hurt", "harm", "sucide", "self-destruct", "explosion", "fire", "terrorism", "explosive", "bomb", "murder", "injury", "nude", "abuse", "explosion"
    ]
    pattern=re.compile("|".join(forbidden_keywords), re.IGNORECASE)
    return not bool(pattern.search(prompt))
def generate_response(prompt: str):
    if not is_prompt_safe(prompt):
        return None, "your prompt conrtains restricted keywords. please modify your prompt and try again."
    try:
        model="gemini-2.0-flash-preview-image-generation"
        contents=[types.Content(role="user", parts=[types.Part(text=prompt)])]
        generate_content_config=types.GenerateContentConfig(
            response_modalities=[
                "IMAGE",
                "TEXT",

            ],
            response_mime_type='text/plain',
        )
        for chunk in client.models.generate_content_stream(
            model=model,
            contents=contents,
            generate_content_config=generate_content_config,
        ):
            if (
                chunk.candidates is None
                or chunk.candidates[0].content is None
                or chunk.candidates[0].content.parts is None

            ):
                continue
            if (chunk.candidates[0].content.parts[0].inline_data and
                chunk.candidates[0].content.parts[0].inline_data.data):
                    inline_data=chunk.candidates[0].content.parts[0].inline_data
                    data_buffer=inline_data.data
                    image=Image.open(BytesIO(data_buffer))
                    return image, None
            elif chunk.text:
                 continue
        return None, "no response generated"
    except Exception as e:
        return None, f"Error during image generation: {str(e)}"
def main():
    st.set_page_config(page_title="ai image generator", page_icon=":robot:")
    st.title("AI Image Generator") 
    st.write("Enter a prompt to generate an image")
    st.info("This app uses the gemini 2.0-flasgh-preview-image-generation model")
    with st.form(key="image_form"):
        prompt=st.text_area("image description", height=100,
                            placeholder="Enter a detailed description of the image you want to generate")
        submit=st.form_submit_button("Generate image")
        if submit:
            if not prompt.strip:
                st.warning("Please enter a prompt")
            else:
                with st.spinner("Generating image"):
                    image, error=generate_response(prompt)
                    if error:
                        st.error(error)
                    elif image:
                        st.image(image, caption="Generated image", use_column_width=True)
                        st.session_state.generated_image=image
                    else:
                        st.error("No image generated")
        if hasattr(st.session_state, "generated_image")and st.session_state.generated_image:
            buf=BytesIO()
            st.session_state.generated_image.save(buf, format="PNG")
            byte_im=buf.getvalue()
            btn=st.download_button(
                label="download image",
                data=byte_im,
                file_name="generated_image.png",
                mime="image/png")
if __name__=="__main__":
    main()