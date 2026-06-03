#!/usr/bin/env python

import os
import json
from dotenv import load_dotenv
from pydantic import BaseModel

from crewai.flow.flow import Flow, start, listen, router

# 👇 Import BOTH crews
from email_analyzer.crews.email_analyzer_crew.email_analyzer_crew import EmailAnalyzerCrew
from email_analyzer.crews.pdf_crew.pdf_crew import PDFCrew

load_dotenv()


# =========================
# STATE
# =========================
class InvoiceState(BaseModel):
    email_input: str = ""
    extracted_output: dict = {}
    decision: bool = False
    final_result: dict = {}


# =========================
# FLOW
# =========================
class EmailAnalyzerFlow(Flow[InvoiceState]):

    # =========================
    # STEP 1 → RUN EMAIL CREW
    # =========================
    @start()
    def run_email_crew(self):
        print("🚀 Running Email + Invoice Crew...")

        result = (
            EmailAnalyzerCrew()
            .crew()
            .kickoff(inputs={"email_input": self.state.email_input})
        )

        output = result.raw
        print("📄 Crew Output:\n", output)

        # ✅ Parse JSON safely
        try:
            data = json.loads(output)
        except Exception as e:
            print("❌ JSON parsing failed:", e)
            data = {}

        self.state.extracted_output = data

        # ✅ Extract decision
        decision = data.get("process_invoice", False)
        self.state.decision = decision

        print("🚦 Decision:", decision)

        return decision

    # =========================
    # STEP 2 → ROUTER
    # =========================
    @router(run_email_crew)
    def route_decision(self, decision):
        if decision:
            return "process_pdf"
        return "stop_flow"

    # =========================
    # ROUTE 1 → PDF CREW
    # =========================
    @listen("process_pdf")
    def run_pdf_crew(self):
        print("📄 Running PDF Crew...")

        result = (
            PDFCrew()
            .crew()
            .kickoff(inputs=self.state.extracted_output)
        )

        print("✅ PDF Generated:", result)

        # ✅ Final structured response
        self.state.final_result = {
            "processed": True,
            "pdf_path": str(result)
        }

        return self.state.final_result

    # =========================
    # ROUTE 2 → STOP
    # =========================
    @listen("stop_flow")
    def stop_execution(self):
        print("❌ Invoice <= $500 → STOPPED")

        self.state.final_result = {
            "processed": False,
            "pdf_path": None
        }

        return self.state.final_result


# =========================
# MAIN
# =========================
def kickoff():
    flow = EmailAnalyzerFlow()

    inputs = {
        "email_input": "invoice INV-001 for $5 for Infosys Ltd for date 1st may 2026"
    }

    result = flow.kickoff(inputs=inputs)

    print("\n🎯 FINAL RESULT:")
    print(result)

    # ✅ Useful for Maestro / UiPath
    print("\n✅ Processed:", result.get("processed"))


# =========================
# ENTRY
# =========================
if __name__ == "__main__":
    kickoff()