from typing import Any, Dict, Optional
from src.utils.logger import logger


class InMemoryCheckpointer:
    """In-memory fallback checkpointer for LangGraph state persistence."""

    def __init__(self):
        self._storage: Dict[str, Dict[str, Any]] = {}

    async def aget(self, config: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        thread_id = config.get("configurable", {}).get("thread_id")
        if not thread_id:
            return None
        return self._storage.get(thread_id)

    async def aput(self, config: Dict[str, Any], checkpoint: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None) -> None:
        thread_id = config.get("configurable", {}).get("thread_id")
        if thread_id:
            self._storage[thread_id] = {
                "checkpoint": checkpoint,
                "metadata": metadata or {}
            }
            logger.debug(f"[Checkpointer] Saved checkpoint state for thread {thread_id}")


# Global checkpointer instance
checkpointer = InMemoryCheckpointer()
