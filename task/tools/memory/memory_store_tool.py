import json
from typing import Any

from task.tools.base import BaseTool
from task.tools.memory.memory_store import LongTermMemoryStore
from task.tools.models import ToolCallParams


class StoreMemoryTool(BaseTool):
    """
    Tool for storing long-term memories about the user.

    The orchestration LLM should extract important, novel facts about the user
    and store them using this tool. Examples:
    - User preferences (likes Python, prefers morning meetings)
    - Personal information (lives in Paris, works at Google)
    - Goals and plans (learning Spanish, traveling to Japan)
    - Important context (has a cat named Mittens)
    """

    def __init__(self, memory_store: LongTermMemoryStore):
        self.memory_store = memory_store

    @property
    def name(self) -> str:
        return "store_memory"

    @property
    def description(self) -> str:
        return """Store important long-term memories about the user. Use this tool when the user shares personal information, preferences, goals, or context that should be remembered across conversations. Examples: user's name, location, workplace, preferences (programming languages, meeting times), goals (learning languages, travel plans), or important context (pets, family). Only store novel, factual information - avoid storing temporary states or information already stored. Each memory should be a single, clear fact."""
    
    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "content": {
                    "type": "string",
                    "description": "The memory content to store. Should be a clear, concise fact about the user."
                },
                "category": {
                    "type": "string",
                    "description": "Category of the info (e.g., 'preferences', 'personal_info', 'goals', 'plans', 'context')",
                    "default": "general"
                },
                "importance": {
                    "type": "number",
                    "description": "Importance score between 0 and 1. Higher means more important to remember.",
                    "minimum": 0,
                    "maximum": 1,
                    "default": 0.5
                },
                "topics": {
                    "type": "array",
                    "items": {
                        "type": "string"
                    },
                    "description": "Related topics or tags for the memory",
                    "default": []
                }
            },
            "required": ["content"]
        }

    async def _execute(self, tool_call_params: ToolCallParams) -> str:
        # 1. Load arguments with `json`
        arguments = json.loads(tool_call_params.tool_call.function.arguments)
        
        # 2. Get `content` from arguments
        content = arguments.get("content")
        if not content:
            return "ERROR: 'content' is required"
        
        # 3. Get `category` from arguments
        category = arguments.get("category", "general")
        
        # 4. Get `importance` from arguments, default is 0.5
        importance = arguments.get("importance", 0.5)
        
        # 5. Get `topics` from arguments, default is empty array
        topics = arguments.get("topics", [])
        
        # 6. Call `memory_store` `add_memory` (we will implement logic in `memory_store` later)
        result = await self.memory_store.add_memory(
            api_key=tool_call_params.api_key,
            content=content,
            importance=importance,
            category=category,
            topics=topics
        )
        
        # 7. Add result to stage
        tool_call_params.stage.append_content(result)
        
        # 8. Return result
        return result
