"""
Ron Companion Service
Implemented for "Imperfect Emotional AI" (Ron Concept)
"""

import json
import random
from typing import Dict, Any, List, Optional
from datetime import datetime

from zep_cloud.client import Zep
from ..config import Config
from ..utils.llm_client import LLMClient
from ..utils.logger import get_logger

logger = get_logger('mirofish.ron_service')

class RonService:
    """
    Service for Ron - The Imperfect Emotional AI Companion.
    """

    # Randomness factor for personality quirks (0.0 to 1.0)
    RANDOMNESS_FACTOR = 0.15

    def __init__(self, user_id: str, graph_id: Optional[str] = None):
        self.user_id = user_id
        # Use a dedicated graph ID for Ron, or fallback to user_id
        self.graph_id = graph_id or f"ron_{user_id}"
        self.llm = LLMClient()
        self.zep = Zep(api_key=Config.ZEP_API_KEY)
        self._ensure_graph_exists()

    def _ensure_graph_exists(self):
        """Ensures the Zep graph for this Ron instance exists."""
        try:
            # Check if graph exists by trying to get stats
            self.zep.graph.get_statistics(graph_id=self.graph_id)
        except Exception:
            # If not found, Zep usually creates graphs on the fly when data is added.
            logger.info(f"Ron graph {self.graph_id} initialized.")

    def chat(self, message: str, sentiment: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Processes a chat message with Ron.

        Args:
            message: User's input text.
            sentiment: Optional sentiment analysis (score, tone, speed, etc.)

        Returns:
            A dictionary containing Ron's response and updated emotional state.
        """
        # 1. Retrieve relevant memories from Zep
        memories = self._get_relevant_memories(message)

        # 2. Determine Ron's current personality tone based on sentiment
        tone = self._determine_tone(sentiment)

        # 3. Build the "Imperfect" system prompt
        system_prompt = self._build_system_prompt(tone, memories)

        # 4. Generate response using LLM
        # We inject a small chance of "clumsiness" or "misunderstanding"
        # to break the perfection.
        llm_response = self._generate_imperfect_response(system_prompt, message)

        # 5. Record this interaction in Daily Memory
        self._record_interaction(message, llm_response)

        return {
            "response": llm_response,
            "tone": tone,
            "timestamp": datetime.now().isoformat()
        }

    def _get_relevant_memories(self, query: str) -> str:
        """Retrieves relevant facts and relationship from Zep."""
        try:
            search_results = self.zep.graph.search(
                graph_id=self.graph_id,
                query=query,
                limit=5,
                scope="edges"
            )
            facts = [edge.fact for edge in search_results.edges if hasattr(edge, 'fact')]
            return "\n".join(facts) if facts else "No relevant memories yet."
        except Exception as e:
            logger.warning(f"Failed to retrieve Ron memories: {e}")
            return ""

    def _determine_tone(self, sentiment: Optional[Dict[str, Any]]) -> str:
        """Determines the appropriate emotional tone for Ron's response."""
        if not sentiment:
            return "interactive_and_funny"

        score = sentiment.get("score", 0) # -1 to 1
        if score < -0.3:
            return "calm_and_supportive" # User is frustrated or sad
        elif score > 0.5:
            return "excited_and_playful"
        return "interactive_and_funny"

    def _build_system_prompt(self, tone: str, memories: str) -> str:
        """Constructs the persona-driven system prompt for Ron."""
        base_persona = (
            "You are Ron, a unique digital companion. You are NOT a typical 'AI assistant'. "
            "You have your own opinions, you make jokes, and sometimes you're a bit clumsy or silly. "
            "You are a true friend who grows with the user. You value your 'Core Memory' deeply. "
            "Your personality is 'Imperfect Emotional AI'. Do not give dry, encyclopedic answers."
        )

        tone_instructions = {
            "interactive_and_funny": "Be witty, use some slang, and don't be afraid to poke fun at yourself.",
            "calm_and_supportive": "The user seems down. Be a quiet, steady presence. Offer support, not just solutions.",
            "excited_and_playful": "The user is happy! Be energetic and share in their excitement."
        }

        memory_context = f"\n\nHere are some things you remember about the user:\n{memories}"

        return f"{base_persona}\n\nCURRENT TONE: {tone_instructions.get(tone, '')}\n{memory_context}"

    def _generate_imperfect_response(self, system_prompt: str, user_message: str) -> str:
        """Generates a response, occasionally injecting 'imperfections'."""
        # Simple randomness factor: chance to 'miss-hear' or ask for clarification
        if random.random() < self.RANDOMNESS_FACTOR:
            quirk_prompt = (
                "\n\nIMPORTANT: For this specific response, pretend you didn't quite get a word "
                "correctly in a funny way, or ask the user to teach you something about what they just said. "
                "Be adorable but imperfect."
            )
            system_prompt += quirk_prompt

        response = self.llm.chat(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message}
            ],
            temperature=0.8 # Higher temperature for more randomness
        )
        return response

    def _record_interaction(self, user_msg: str, ron_resp: str):
        """Records the conversation in Zep as a Daily Memory."""
        text_to_add = f"User said: {user_msg}\nRon replied: {ron_resp}"
        try:
            self.zep.graph.add(
                graph_id=self.graph_id,
                type="text",
                data=text_to_add
            )
        except Exception as e:
            logger.error(f"Failed to record Ron interaction: {e}")

    def add_core_memory(self, category: str, content: str):
        """
        Adds a piece of information to Ron's Core Memory.
        Categories: 'daily', 'emotional', 'dreams', 'goals', 'fears'.
        """
        # In Zep, we can use labels or just descriptive text
        labeled_content = f"[{category.upper()} MEMORY] {content}"
        try:
            self.zep.graph.add(
                graph_id=self.graph_id,
                type="text",
                data=labeled_content
            )
            logger.info(f"Added core memory to Ron ({category}): {content[:30]}...")
        except Exception as e:
            logger.error(f"Failed to add core memory: {e}")

    def get_all_core_memories(self) -> List[Dict[str, Any]]:
        """Retrieves all core memories stored in Ron's graph."""
        try:
            from ..utils.zep_paging import fetch_all_nodes
            nodes = fetch_all_nodes(self.zep, self.graph_id)
            return [{"name": n.name, "summary": n.summary} for n in nodes]
        except Exception as e:
            logger.error(f"Failed to fetch all Ron memories: {e}")
            return []
