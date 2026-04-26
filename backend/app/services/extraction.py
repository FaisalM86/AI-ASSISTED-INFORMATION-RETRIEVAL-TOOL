import io
import re
from typing import Tuple, Optional
from fastapi import UploadFile, HTTPException, status
import pdfplumber
from bs4 import BeautifulSoup

# Allowed MIME types and extensions
ALLOWED_FILE_TYPES = {
    "application/pdf": [".pdf"],
    "text/html": [".html", ".htm"],
    "application/xhtml+xml": [".xhtml"]
}

# Maximum file size: 50 MB
MAX_FILE_SIZE = 50 * 1024 * 1024

def validate_file_type(file: UploadFile) -> str:
    """
    Validate file type by checking MIME type and extension.

    Args:
        file: The uploaded file

    Returns:
        The file type ('pdf' or 'html')

    Raises:
        HTTPException: If file type is not supported
    """
    content_type = file.content_type
    filename = file.filename or ""
    file_ext = filename.lower()[filename.rfind('.'):] if '.' in filename else ""

    # Check if content type is allowed
    if content_type not in ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type: {content_type}. Allowed types: PDF, HTML"
        )

    # Check if extension matches content type
    allowed_extensions = ALLOWED_FILE_TYPES[content_type]
    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File extension {file_ext} does not match content type {content_type}"
        )

    # Determine file type
    if content_type == "application/pdf":
        return "pdf"
    else:
        return "html"


def validate_file_size(content: bytes) -> None:
    """
    Validate file size does not exceed maximum.

    Args:
        content: The file content as bytes

    Raises:
        HTTPException: If file size exceeds maximum
    """
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / (1024*1024):.0f}MB"
        )


def extract_text_from_pdf(content: bytes) -> str:
    """
    Extract text from PDF file.

    Args:
        content: The PDF file content as bytes

    Returns:
        The extracted text

    Raises:
        HTTPException: If PDF extraction fails
    """
    try:
        text_parts = []

        with pdfplumber.open(io.BytesIO(content)) as pdf:
            if len(pdf.pages) == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="PDF file is empty or corrupted"
                )

            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        extracted_text = "\n\n".join(text_parts)

        # Validate we extracted some text
        if not extracted_text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text could be extracted from PDF. The file may be image-based or corrupted."
            )

        return extracted_text.strip()

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to extract text from PDF: {str(e)}"
        )


def extract_text_from_html(content: bytes) -> str:
    """
    Extract text from HTML file.

    Args:
        content: The HTML file content as bytes

    Returns:
        The extracted text

    Raises:
        HTTPException: If HTML extraction fails
    """
    try:
        # Try UTF-8 first, fall back to latin-1
        try:
            html_string = content.decode('utf-8')
        except UnicodeDecodeError:
            html_string = content.decode('latin-1')

        soup = BeautifulSoup(html_string, 'lxml')

        # Remove script and style elements
        for script_or_style in soup(['script', 'style', 'meta', 'link']):
            script_or_style.decompose()

        # Get text
        text = soup.get_text(separator='\n', strip=True)

        # Clean up whitespace
        lines = [line.strip() for line in text.splitlines()]
        text = '\n'.join(line for line in lines if line)

        # Validate we extracted some text
        if not text.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No text could be extracted from HTML. The file may be empty or invalid."
            )

        return text.strip()

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to extract text from HTML: {str(e)}"
        )


async def extract_text_from_file(file: UploadFile) -> Tuple[str, bytes]:
    """
    Main function to extract text from uploaded file.

    Args:
        file: The uploaded file

    Returns:
        Tuple of (extracted_text, file_content_bytes)

    Raises:
        HTTPException: If validation or extraction fails
    """
    # Read file content
    content = await file.read()

    # Validate file size
    validate_file_size(content)

    # Reset file pointer for potential re-reading
    await file.seek(0)

    # Validate file type
    file_type = validate_file_type(file)

    # Extract text based on file type
    if file_type == "pdf":
        extracted_text = extract_text_from_pdf(content)
    else:  # html
        extracted_text = extract_text_from_html(content)

    return extracted_text, content
