"""PDF processing and document handling module."""
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import PyPDF2

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Handles PDF document extraction and processing."""
    
    def __init__(self):
        """Initialize PDF processor."""
        pass
    
    def extract_text_from_pdf(self, pdf_path: str) -> Optional[str]:
        """Extract text from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text or None if extraction fails
        """
        try:
            pdf_path = Path(pdf_path)
            
            if not pdf_path.exists():
                logger.error(f"PDF file not found: {pdf_path}")
                return None
            
            text = ""
            with open(pdf_path, "rb") as file:
                reader = PyPDF2.PdfReader(file)
                
                for page_num, page in enumerate(reader.pages):
                    page_text = page.extract_text()
                    text += f"\n--- Page {page_num + 1} ---\n{page_text}"
                
                logger.info(f"Extracted {len(reader.pages)} pages from {pdf_path}")
            
            return text
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            return None
    
    def chunk_text(self, text: str, chunk_size: int = 500, 
                   chunk_overlap: int = 50) -> List[Dict[str, Any]]:
        """Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            chunk_size: Size of each chunk
            chunk_overlap: Overlap between chunks
            
        Returns:
            List of document chunks with metadata
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            chunks.append({
                "content": chunk_text,
                "start_idx": start,
                "end_idx": end,
                "chunk_id": len(chunks)
            })
            
            start += chunk_size - chunk_overlap
        
        logger.info(f"Created {len(chunks)} chunks from text")
        return chunks
    
    def load_document(self, pdf_path: str, chunk_size: int = 500,
                     chunk_overlap: int = 50) -> Optional[List[Dict[str, Any]]]:
        """Load and process a PDF document.
        
        Args:
            pdf_path: Path to PDF file
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
            
        Returns:
            List of processed chunks or None
        """
        text = self.extract_text_from_pdf(pdf_path)
        if text:
            return self.chunk_text(text, chunk_size, chunk_overlap)
        return None
