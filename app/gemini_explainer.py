import os
from pathlib import Path
from google import genai
from pypdf import PdfReader
from pptx import Presentation
from dotenv import load_dotenv



def read_file(file_path: Path):
    extension = file_path.suffix.lower()

    if extension == ".pdf":
        reader = PdfReader(str(file_path))
        text_parts = []
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        return "\n".join(text_parts)
    elif extension == ".pptx":
        presentation = Presentation(str(file_path))
        text_parts = []
        for slide in presentation.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    text_parts.append(shape.text)
        return "\n".join(text_parts)        
    raise ValueError(f"Unsupported file extension: {extension}")



def build_prompt(file_text: str):
    prompt = f"""
    You are a helpful assistant that summarizes documents. 
    Please provide a concise summary of the following document text:

    {file_text}

    Summary:
    """
    return prompt


def generate_summary(file_text: str):
   if not file_text.strip():
    raise ValueError("The document contains no readable text")


   load_dotenv()  # Load environment variables from .env file
   api_key = os.getenv("GEMINI_API_KEY")

   if not api_key:
         raise ValueError("GEMINI_API_KEY is not set in the environment variables.")
   
   prompt = build_prompt(file_text)

   client = genai.Client(api_key=api_key)

   response = client.models.generate_content(
       model="gemini-3.6-flash",
       contents=prompt
   )
   if not response.text:
       raise ValueError("No output received from the Gemini API.")
   return response.text 