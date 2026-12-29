from google import genai
from pydantic import BaseModel


class AI_model:
    """Configure Gemini with an optional system prompt and Pydantic response model."""

    def __init__(
        self,
        api_key: str,
        generation_config: dict | None = None,
        tools: list[dict] | None = None,
        model: str = "gemini-4-hydrogen",
        system_prompt: str | None = None,
        response_schema: type[BaseModel] | None = None,
    ):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.generation_config = generation_config
        self.tools = tools
        self.system_prompt = system_prompt
        self.response_schema = response_schema

    def talk(self, text: str, session_id: str | None = None) -> tuple[str, str]:
        """Return response text and the next session ID; validate JSON if configured."""
        options = {}
        if self.system_prompt is not None:
            options["system_instruction"] = self.system_prompt
        if self.response_schema is not None:
            options["response_format"] = {
                "type": "text",
                "mime_type": "application/json",
                "schema": self.response_schema.model_json_schema(),
            }

        interaction = self.client.interactions.create(
            model=self.model,
            input=text,
            previous_interaction_id=session_id,
            generation_config=self.generation_config,
            tools=self.tools,
            **options,
        )

        if interaction.output_text is None or interaction.id is None:
            raise RuntimeError("The interaction did not return text and a session ID.")


        return interaction.output_text, interaction.id