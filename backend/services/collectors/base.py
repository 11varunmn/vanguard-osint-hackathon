from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseCollector(ABC):
    """
    Base class for every OSINT collector.
    Every collector must implement collect().
    """

    name: str = "Base Collector"

    @abstractmethod
    async def collect(self, value: str) -> Dict[str, Any]:
        """
        Collect public intelligence from a source.

        Example:
        value = "torvalds"

        Returns a normalized dictionary.
        """
        pass