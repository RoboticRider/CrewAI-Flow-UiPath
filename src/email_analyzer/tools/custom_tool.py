# src/email_analyzer/tools/custom_tool.py

import os
from typing import Type

from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class PDFToolInput(BaseModel):
    invoice_no: str = Field(..., description="Invoice number")
    invoice_date: str = Field(..., description="Invoice date")
    company_name: str = Field(..., description="Company name")
    invoice_amount: str = Field(..., description="Invoice amount")


class PDFGeneratorTool(BaseTool):
    name: str = "PDF Generator Tool"
    description: str = (
        "Generates a PDF file from invoice data and returns the file path."
    )
    args_schema: Type[BaseModel] = PDFToolInput

    def _run(
        self, invoice_no: str, invoice_date: str, company_name: str, invoice_amount: str
    ) -> str:

        from reportlab.lib.styles import getSampleStyleSheet
        from reportlab.platypus import Paragraph, SimpleDocTemplate

        file_path = f"C:\\Invoices\\{invoice_no}.pdf"

        doc = SimpleDocTemplate(file_path)
        styles = getSampleStyleSheet()

        content = []
        content.append(Paragraph(f"Invoice No: {invoice_no}", styles["Normal"]))
        content.append(Paragraph(f"Invoice Date: {invoice_date}", styles["Normal"]))
        content.append(Paragraph(f"Company Name: {company_name}", styles["Normal"]))
        content.append(Paragraph(f"Invoice Amount: {invoice_amount}", styles["Normal"]))

        doc.build(content)

        return file_path
