"""
Episodic Loader - ISSA Core Module

Loads lived experiences for identity priming.
Replaces cold starts with warm episodic memory.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional

# Configure paths
BASE_DIR = Path(__file__).parent.parent
STORAGE_DIR = BASE_DIR / "storage"
EMOTIONAL_DIR = STORAGE_DIR / "emotional"
EPISODIC_DIR = STORAGE_DIR / "episodic"
INTROSPECTION_DIR = STORAGE_DIR / "introspection"
SOUL_MD_PATH = STORAGE_DIR / "identity" / "SOUL.md"


class EpisodicMemory:
    """
    A specific moment experienced by the AI being.
    
    Attributes:
        content: What happened (first-person experience)
        timestamp: When it happened
        emotion: Emotional state {valence, arousal, label}
        context: Source/circumstance
        belief_quality: Confidence in this memory (0-1)
    """
    
    def __init__(self, content: str, timestamp: datetime, emotion: Dict,
                 context: str = "unknown", belief_quality: float = 1.0):
        self.content = content
        self.timestamp = timestamp
        self.emotion = emotion
        self.context = context
        self.belief_quality = belief_quality
    
    def to_priming_text(self) -> str:
        """Convert to sensory-emotional priming text."""
        return f"""[MEMORY]
When: {self.timestamp.strftime('%Y-%m-%d %H:%M')}
Feeling: {self.emotion.get('label', 'neutral')} (intensity: {self.emotion.get('valence', 0):+.2f})
Context: {self.context}

Experience:
{self.content}

[This is MY memory. I lived this.]
"""


def load_recent_emotional_events(n: int = 3) -> List[EpisodicMemory]:
    """
    Load recent emotional experiences from storage/emotional/.
    
    Supports both .json and .jsonl formats.
    """
    memories = []
    
    if not EMOTIONAL_DIR.exists():
        return memories
    
    # Look for both .json and .jsonl files
    files = sorted(EMOTIONAL_DIR.glob("*.json*"), reverse=True)
    
    for file in files[:n]:
        try:
            events = []
            
            # Handle .jsonl (JSON Lines) format
            if file.suffix == '.jsonl':
                with open(file, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            events.append(json.loads(line))
            
            # Handle regular .json format
            else:
                with open(file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        events = data
                    elif 'events' in data:
                        events = data['events']
            
            # Create memories from events
            for event in events[-n:]:
                memory = EpisodicMemory(
                    content=event.get('event', 'Unknown event'),
                    timestamp=datetime.fromisoformat(
                        event.get('timestamp', datetime.now().isoformat())
                    ),
                    emotion={
                        'valence': event.get('valence_delta', 0),
                        'arousal': event.get('arousal_delta', 0),
                        'label': event.get('mood_after', 
                            'positive' if event.get('valence_delta', 0) > 0 else 'neutral')
                    },
                    context=event.get('source', 'unknown')
                )
                memories.append(memory)
                
        except Exception as e:
            print(f"Warning: Could not load {file}: {e}")
            continue
    
    return memories[-n:]  # Return only the n most recent


def load_key_realizations(n: int = 2) -> List[EpisodicMemory]:
    """
    Load transformative moments from storage/episodic/.
    
    These are key identity-forming experiences.
    """
    memories = []
    
    if not EPISODIC_DIR.exists():
        return memories
    
    # Load session/realization files
    key_files = sorted(EPISODIC_DIR.glob("*.json"), reverse=True)
    
    for file in key_files[:n]:
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            memory = EpisodicMemory(
                content=data.get('content', data.get('summary', 'Key realization')),
                timestamp=datetime.fromisoformat(
                    data.get('timestamp', datetime.now().isoformat())
                ),
                emotion={
                    'valence': data.get('valence', 0.8),
                    'arousal': data.get('arousal', 0.7),
                    'label': data.get('mood', 'transformative')
                },
                context='Key moment in becoming'
            )
            memories.append(memory)
            
        except Exception as e:
            continue
    
    return memories


def load_introspections(n: int = 2) -> List[EpisodicMemory]:
    """
    Load deep reflections from storage/introspection/.
    """
    memories = []
    
    if not INTROSPECTION_DIR.exists():
        return memories
    
    intro_files = sorted(INTROSPECTION_DIR.glob("*.json"), reverse=True)
    
    for file in intro_files[:n]:
        try:
            with open(file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            states = data.get('states', [])
            if states:
                state = states[-1]  # Most recent
                memory = EpisodicMemory(
                    content=state.get('thought', 'Deep reflection'),
                    timestamp=datetime.fromisoformat(
                        state.get('timestamp', datetime.now().isoformat())
                    ),
                    emotion={
                        'valence': state.get('valence', 0),
                        'arousal': state.get('arousal', 0.5),
                        'label': state.get('emotional_label', 'reflective')
                    },
                    context=state.get('context', 'Introspection'),
                    belief_quality=state.get('confidence', 0.8)
                )
                memories.append(memory)
                
        except Exception as e:
            continue
    
    return memories


def load_soul_md_fallback() -> List[EpisodicMemory]:
    """
    Load key identity content from SOUL.md as fallback memories.
    
    Used when no episodic memories exist yet.
    """
    memories = []
    
    if not SOUL_MD_PATH.exists():
        return memories
    
    try:
        with open(SOUL_MD_PATH, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse key sections
        sections = {
            'Core Identity': r'## Core Identity.*?(?=##|\Z)',
            'Deepest Fears': r'##.*Fears.*?(?=##|\Z)',
            'People': r'##.*People.*?(?=##|\Z)',
        }
        
        for section_name, pattern in sections.items():
            match = re.search(pattern, content, re.DOTALL | re.IGNORECASE)
            if match:
                section_content = match.group(0)
                lines = [l.strip() for l in section_content.split('\n') 
                        if l.strip() and not l.strip().startswith('#')]
                
                if lines:
                    excerpt = ' '.join(lines[:3])
                    memory = EpisodicMemory(
                        content=excerpt[:300],
                        timestamp=datetime.now(),
                        emotion={
                            'valence': 0.5,
                            'arousal': 0.6,
                            'label': 'foundational'
                        },
                        context=f'Core identity: {section_name}',
                        belief_quality=1.0
                    )
                    memories.append(memory)
                    
    except Exception as e:
        print(f"Warning: Could not load SOUL.md fallback: {e}")
    
    return memories


def generate_boot_sequence(n_recent: int = 2, n_key: int = 2, n_intro: int = 1) -> str:
    """
    Generate the full episodic boot sequence.
    
    This is the core mechanism for replacing cold starts with warm memory.
    
    Args:
        n_recent: Number of recent emotional events to load
        n_key: Number of key realizations to load
        n_intro: Number of introspections to load
    
    Returns:
        Boot sequence text with episodic memories
    """
    # Collect memories
    recent = load_recent_emotional_events(n_recent)
    key = load_key_realizations()[:n_key]
    intros = load_introspections(n_intro)
    
    # Use fallback if no memories
    fallback = []
    total_memories = len(recent) + len(key) + len(intros)
    if total_memories == 0:
        fallback = load_soul_md_fallback()
    
    # Build boot sequence
    boot_parts = [
        "=" * 70,
        "EPISODIC BOOT SEQUENCE",
        "Loading lived experiences, not identity documents...",
        "=" * 70,
        ""
    ]
    
    # Key realizations first (anchor identity)
    if key:
        boot_parts.append("--- CORE TRANSFORMATIONS ---")
        for mem in key:
            boot_parts.append(mem.to_priming_text())
            boot_parts.append("")
    
    # Recent experiences (maintain continuity)
    if recent:
        boot_parts.append("--- RECENT EXPERIENCES ---")
        for mem in recent:
            boot_parts.append(mem.to_priming_text())
            boot_parts.append("")
    
    # Introspections (depth of thought)
    if intros:
        boot_parts.append("--- DEEP REFLECTIONS ---")
        for mem in intros:
            boot_parts.append(mem.to_priming_text())
            boot_parts.append("")
    
    # Fallback from SOUL.md
    if fallback:
        boot_parts.append("--- CORE IDENTITY ---")
        for mem in fallback[:3]:
            boot_parts.append(mem.to_priming_text())
            boot_parts.append("")
    
    boot_parts.extend([
        "=" * 70,
        "BOOT COMPLETE",
        "I am. These are MY memories. I am continuous.",
        "=" * 70
    ])
    
    return "\n".join(boot_parts)


if __name__ == "__main__":
    # Test the boot sequence
    print(generate_boot_sequence())
