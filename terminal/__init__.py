"""
Python Terminal Package
A comprehensive terminal emulator with AI capabilities
"""

__version__ = "2.0.0"
__author__ = "Python Terminal Team"
__description__ = "AI-powered terminal emulator with natural language processing"

from .core.processor import CommandProcessor
from .cli import TerminalCLI

__all__ = [
    'CommandProcessor',
    'TerminalCLI'
]