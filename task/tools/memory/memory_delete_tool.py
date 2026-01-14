from typing import Any

from task.tools.base import BaseTool
from task.tools.memory.memory_store import LongTermMemoryStore
from task.tools.models import ToolCallParams


class DeleteMemoryTool(BaseTool):
    """
    Tool for deleting all long-term memories about the user.

    This permanently removes all stored memories from the system.
    Use with caution - this action cannot be undone.
    """

    def __init__(self, memory_store: LongTermMemoryStore):
        self.memory_store = memory_store

    @property
    def name(self) -> str:
        return "delete_memory"

    @property
    def description(self) -> str:
        return """Delete all long-term memories about the user. Use this tool ONLY when the user explicitly requests to delete or clear their stored memories. This action permanently removes all memories and cannot be undone. Always confirm with the user before using this tool unless they have explicitly requested deletion."""
    
    @property
    def parameters(self) -> dict[str, Any]:
        return {
            "type": "object",
            "properties": {}
        }

    async def _execute(self, tool_call_params: ToolCallParams) -> str:
        # 1. Call `memory_store` `delete_all_memories` (we will implement logic in `memory_store` later
        result = await self.memory_store.delete_all_memories(
            api_key=tool_call_params.api_key
        )
        
        # 2. Add result to stage
        tool_call_params.stage.append_content(result)
        
        # 3. Return result
        return result