"""Utility script to create sample PDF for testing."""
from pathlib import Path
from PyPDF2 import PdfWriter
from io import BytesIO


def create_sample_pdf():
    """Create a sample PDF document for testing."""
    
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        # Create PDF content
        pdf_path = Path("data/sample_document.pdf")
        pdf_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create buffer
        buffer = BytesIO()
        
        # Create PDF
        c = canvas.Canvas(buffer, pagesize=letter)
        
        # Add content
        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, 750, "Neura Dynamics - Sample Document")
        
        c.setFont("Helvetica", 12)
        y_position = 720
        
        content = [
            "This is a sample document for testing the RAG system.",
            "",
            "Introduction:",
            "The Neura Dynamics pipeline demonstrates advanced AI techniques including:",
            "- Large Language Models (LLMs) for natural language understanding",
            "- Vector embeddings for semantic search",
            "- Retrieval-Augmented Generation (RAG) for contextual responses",
            "- Agentic workflows using LangGraph",
            "",
            "Key Features:",
            "1. Real-time data integration from external APIs",
            "2. Document processing and vectorization",
            "3. Intelligent decision-making for query routing",
            "4. Comprehensive monitoring and evaluation",
            "",
            "Technology Stack:",
            "- LangChain: For LLM orchestration",
            "- LangGraph: For agent workflows",
            "- Google Gemini: As the primary LLM",
            "- Qdrant: For vector storage and retrieval",
            "- LangSmith: For monitoring and evaluation",
            "",
            "Applications:",
            "This system can be used for:",
            "- Intelligent document analysis",
            "- Multi-source query answering",
            "- Real-time information synthesis",
            "- Automated report generation",
            "",
            "Conclusion:",
            "The Neura Dynamics pipeline represents a state-of-the-art approach",
            "to building intelligent, scalable AI systems that can reason over",
            "multiple data sources and provide contextually relevant responses.",
        ]
        
        for line in content:
            c.drawString(50, y_position, line)
            y_position -= 20
        
        c.save()
        
        # Write to file
        with open(pdf_path, "wb") as f:
            f.write(buffer.getvalue())
        
        print(f"✅ Sample PDF created at: {pdf_path}")
        return str(pdf_path)
        
    except ImportError:
        print("reportlab not found. Installing...")
        import subprocess
        subprocess.check_call(["pip", "install", "reportlab"])
        return create_sample_pdf()


if __name__ == "__main__":
    pdf_path = create_sample_pdf()
    print(f"Sample PDF ready for testing at: {pdf_path}")
