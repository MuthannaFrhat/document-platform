from pathlib import Path
from pypdf import PdfReader
from pptx import Presentation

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
