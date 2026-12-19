import json
import logging
from typing import Optional, Any

from google import genai
from google.genai import types
from mcp import ClientSession

from chatbot.settings import settings


class GeminiService:
    _instance: Optional["GeminiService"] = None
    logger = logging.getLogger(__name__)

    def __init__(self, model_name: Optional[str] = settings.gemini_model):

        api_key = settings.gemini_api_key

        if model_name is None:
            raise RuntimeError("Model name is required")
        self.model_name = model_name
        self.gen_ai = genai.Client(api_key=api_key)

    @classmethod
    def get_instance(cls, model_name: Optional[str] = None) -> GeminiService:
        if cls._instance is None:
            cls._instance = cls(model_name)
        return cls._instance

    async def generate_response(self, prompt: str) -> str:
        try:
            response = await self.gen_ai.aio.models.generate_content(
                model=self.model_name, contents=prompt
            )
            return response.text or "No response generated."

        except Exception as e:
            self.logger.error("Error generating response from Gemini: %s", e)
            raise RuntimeError(f"Error generating response: {e}") from e

    async def generate_response_with_tools(
            self, prompt: str, mcp_client: ClientSession
    ) -> str:
        try:
            response = await self.gen_ai.aio.models.generate_content(
                model=self.model_name,
                contents=types.Content(
                    role="user", parts=[types.Part.from_text(text=prompt)]
                ),
                config=types.GenerateContentConfig(
                    # system_instruction="You are an AI assistant in E-commerce data (orders and customers) "
                    #                    "and weather data too. when the user asks a question about orders "
                    #                    "or customers or weather information, use the provided tools. ** "
                    #                    "If the question is unrelated to your tools, answer using your intrinsic knowledge. "
                    #                    " ** Be concise and do not mention the tools were used unless asked.",
                    system_instruction="You are an AI assistant that can answer questions using internal tools. "
                                       "TOOLS: "
                                       "- RAG Search tool for knowledge-base and product information "
                                       "- All Other Tools"
                                       "RULE: "
                                       "When a question relates to general company info, product info, help center topics "
                                       "or refund/shipping/support policies, ALWAYS call the ragSearch tool. "
                                       "For any other domain. choose the most relevant tool. If no tool fits, answer "
                                       "with your own knowledge. "
                                       "Be concise and do not mention tool usage unless asked.",

                    tools=[mcp_client],
                ),
            )
            return self.extract_response_text(response)
        except Exception as error:
            self.logger.error(
                "Error generating response from GeminiProvider: %s", error
            )
            raise RuntimeError(f"Error generating response: {error}") from error

    @staticmethod
    def extract_response_text(response: Any) -> str:

        if not response.candidates:
            return "No valid response was generated."

        candidate = response.candidates[0]
        parts = (
            candidate.content.parts
            if candidate.content and candidate.content.parts
            else []
        )
        text_part = next((p for p in parts if p.text), None)
        if text_part and text_part.text:
            return text_part.text.strip()

        # Step 2: Fallback for debugging (rarely happens with auto-tooling)
        for part in parts:
            if part.function_response and isinstance(
                    part.function_response.response, dict
            ):
                structured_content = part.function_response.response.get(
                    "structuredContent"
                )
                if structured_content is not None:
                    return (
                            "Tool executed successfully, but no natural language summary was provided. Raw data: \n"
                            + json.dumps(structured_content, indent=2)
                    )

        return "No valid response was generated."

    async def generate_embeddings(
            self, data: str | list[str], task_type: str = "RETRIEVAL_QUERY"
    ):
        try:
            response = await self.gen_ai.aio.models.embed_content(
                model="gemini-embedding-001",
                contents=data,
                config=types.EmbedContentConfig(task_type=task_type),
            )
            embeddings = [
                e.values for e in (response.embeddings or []) if e.values is not None
            ]
            return embeddings
        except Exception as e:
            self.logger.error("Error generating embeddings: %s", e)
            raise RuntimeError(f"Error generating embeddings: {e}") from e


gemini = GeminiService.get_instance(settings.gemini_model)
