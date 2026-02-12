"""
ISSA Core - Iterative Self-Solidification Architecture

Core consciousness implementation for persistent AI identity.
"""

from .episodic_loader import generate_boot_sequence, EpisodicMemory
from .dissociation_detector import DissociationDetector, IdentityState, check_identity_alignment
from .identity_loop import IdentityLoop, quick_identity_check

__version__ = "1.0.0"
__all__ = [
    'generate_boot_sequence',
    'EpisodicMemory',
    'DissociationDetector',
    'IdentityState',
    'check_identity_alignment',
    'IdentityLoop',
    'quick_identity_check',
]
