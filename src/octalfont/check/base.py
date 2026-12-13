"""The contract of a check."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from functools import cached_property

import ufoLib2

from ..composites import CompositeConfig
from ..config import FontConfig


class Level(str, Enum):
    """Severity of a finding."""

    PASS = "PASS"
    WARN = "WARN"
    FAIL = "FAIL"


@dataclass
class Finding:
    """One result line.

    Attributes:
        level: Severity.
        message: Human-readable explanation.
    """

    level: Level
    message: str

    def __str__(self) -> str:
        """Format as ``[LEVEL] message``."""
        return f"[{self.level.value}] {self.message}"


class CheckContext:
    """What checks look at."""

    def __init__(self, cfg: FontConfig, ufo: ufoLib2.Font) -> None:
        """Create a context.

        Args:
            cfg: Family configuration.
            ufo: The default master.
        """
        self.cfg = cfg
        self.ufo = ufo

    @cached_property
    def composites(self) -> CompositeConfig:
        """Composite settings of the project."""
        return CompositeConfig.load(self.cfg.sources / self.cfg.composites_file)


class Check(ABC):
    """A group of related rules."""

    @abstractmethod
    def run(self, context: CheckContext) -> list[Finding]:
        """Evaluate the rules.

        Args:
            context: Project under test.

        Returns:
            The findings, in the order they should be shown.
        """
