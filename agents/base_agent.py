"""
Base Agent Class
All specialized agents inherit from this class
"""

from abc import ABC, abstractmethod
from typing import Dict


class BaseAgent(ABC):
    """Base class for all agents"""

    @abstractmethod
    def get_action_name(self) -> str:
        """Return the action name this agent handles"""
        pass

    @abstractmethod
    def execute(self, parameters: Dict) -> Dict:
        """
        Execute the agent's action

        Args:
            parameters: Dict of parameters for the action

        Returns:
            Dict with success status and result data
        """
        pass

    def can_handle(self, action: str) -> bool:
        """Check if this agent can handle the given action"""
        return action == self.get_action_name()
