import os
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv
# The Interactions API uses a separate exception hierarchy from genai.errors.
from google.genai._interactions_errors import GeminiNextGenAPIClientError
from google.genai.errors import APIError
from pydantic import ValidationError

from utills.AI_model import AI_model
from utills.configs import generation_config, system_prompt
from utills.create_ticket_prompt import create_ticket_prompt
from utills.Incident_schema import Incident


class AnalyzerCLI:

    def __init__(self, api_key: str):
        self.running = True
        self.model = AI_model(
            api_key=api_key,
            generation_config=generation_config,
            system_prompt=system_prompt,
            response_schema=Incident,
        )
        self.output_dir = Path(__file__).resolve().parent / "incidents"

    def start(self):
        self._display_welcome()

        while self.running:
            ticket = self._get_ticket()

            if ticket is None:
                break

            if not ticket:
                print("\nPlease enter a ticket.\n")
                continue

            self._display_message("\nAnalyzing ticket...\n")

            try:
                result = self._analyze(ticket)
                output_path = self._save_result(result)
            except (APIError, GeminiNextGenAPIClientError, ValidationError, RuntimeError, OSError) as exc:
                self._display_message(f"Unable to analyze or save the ticket: {exc}")
                continue

            self._display_result(result)
            self._display_message(f"Saved to: {output_path}")

    def _display_welcome(self):
        print("=" * 50)
        print("       SUPPORT TICKET ANALYZER")
        print("=" * 50)
        print("Enter a support ticket for analysis.")
        print("Type 'exit' to quit.")
        print("=" * 50)

    def _get_ticket(self):
        print("\nEnter support ticket:")

        ticket = input("> ").strip()

        if ticket.lower() == "exit":
            self.running = False
            return None

        return ticket

    def _analyze(self, ticket: str) -> Incident:
        response, _ = self.model.talk(create_ticket_prompt(ticket))
        return Incident.model_validate_json(response)

    def _save_result(self, result: Incident) -> Path:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / f"incident-{uuid4().hex}.json"
        with output_path.open("x", encoding="utf-8") as output_file:
            output_file.write(result.model_dump_json(indent=2))
        return output_path

    def _display_result(self, result: Incident):
        print("\n" + "=" * 50)
        print("             ANALYSIS RESULT")
        print("=" * 50)

        for key, value in result.model_dump().items():
            print(f"\n{key.replace('_', ' ').title()}:")
            print(f"  {value}")

        print("\n" + "=" * 50)

    def _display_message(self, message):
        print(message)


if __name__ == "__main__":
    load_dotenv()
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY is not set.")
    AnalyzerCLI(api_key).start()