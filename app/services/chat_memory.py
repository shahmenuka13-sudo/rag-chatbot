import redis
import json
from app.core.config import settings
from typing import List, Dict, Any

class ChatMemoryClient:
    """
    A client for managing conversation history in Redis.
    """
    def __init__(self, ttl_seconds: int = 3600):  # Default TTL of 1 hour
        """
        Initializes the Redis client from the application settings.

        Args:
            ttl_seconds: The time-to-live for chat session keys in seconds.
        """
        self.client = redis.from_url(settings.REDIS_URL, decode_responses=True)
        self.ttl = ttl_seconds

    def _get_session_key(self, session_id: str) -> str:
        """
        Generates the Redis key for a given session ID.
        """
        return f"chat_history:{session_id}"

    def get_history(self, session_id: str) -> List[Dict[str, Any]]:
        """
        Retrieves the chat history for a given session ID.
        Messages are stored with LPUSH, so LRANGE retrieves them in reverse order.
        We reverse them again to get the correct chronological order.
        """
        key = self._get_session_key(session_id)
        history_json = self.client.lrange(key, 0, -1)

        # Reverse the list to maintain chronological order (oldest to newest)
        history = [json.loads(item) for item in reversed(history_json)]
        return history

    def add_message_to_history(self, session_id: str, user_message: str, ai_message: str):
        """
        Adds a new user message and AI response to the session's chat history.
        Each interaction is stored as a pair of messages.
        Also resets the TTL for the session key to keep it active.
        """
        key = self._get_session_key(session_id)

        # We store messages as JSON strings
        user_msg_json = json.dumps({"role": "user", "content": user_message})
        ai_msg_json = json.dumps({"role": "assistant", "content": ai_message})

        # LPUSH adds to the head of the list
        self.client.lpush(key, user_msg_json, ai_msg_json)

        # Refresh the expiration time for the session
        self.client.expire(key, self.ttl)

# Singleton instance to be used across the application
chat_memory = ChatMemoryClient()
