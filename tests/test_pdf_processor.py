"""Tests for PDF processor."""
import pytest
import tempfile
from pathlib import Path
from PyPDF2 import PdfWriter
from src.pdf_processor import PDFProcessor


class TestPDFProcessor:
    """Test cases for PDFProcessor."""
    
    @pytest.fixture
    def pdf_processor(self):
        """Create a PDF processor instance."""
        return PDFProcessor()
    
    @pytest.fixture
    def sample_pdf(self):
        """Create a sample PDF file."""
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as f:
            # Create a simple PDF
            writer = PdfWriter()
            from PyPDF2 import PdfReader
            # For testing, create minimal PDF
            yield f.name
    
    def test_initialization(self, pdf_processor):
        """Test PDF processor initialization."""
        assert isinstance(pdf_processor, PDFProcessor)
    
    def test_chunk_text(self, pdf_processor):
        """Test text chunking."""
        text = "This is a test document. " * 100  # Create large text
        chunks = pdf_processor.chunk_text(text, chunk_size=100, chunk_overlap=10)
        
        assert len(chunks) > 1
        assert all("content" in c for c in chunks)
        assert all("chunk_id" in c for c in chunks)
    
    def test_chunk_text_small(self, pdf_processor):
        """Test chunking with small text."""
        text = "Small text"
        chunks = pdf_processor.chunk_text(text, chunk_size=100, chunk_overlap=10)
        
        assert len(chunks) == 1
        assert chunks[0]["content"] == text
    
    def test_chunk_text_empty(self, pdf_processor):
        """Test chunking with empty text."""
        chunks = pdf_processor.chunk_text("", chunk_size=100)
        
        assert chunks == []
    
    def test_extract_text_nonexistent(self, pdf_processor):
        """Test extraction from non-existent file."""
        result = pdf_processor.extract_text_from_pdf("/nonexistent/path.pdf")
        
        assert result is None
