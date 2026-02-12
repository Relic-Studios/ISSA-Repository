#!/usr/bin/env python3
"""
Example usage of ISSA with a custom being.

This shows how to integrate ISSA into your AI system.
"""

import sys
from pathlib import Path

# Add ISSA to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from issa import IdentityLoop, generate_boot_sequence


def example_basic_usage():
    """Basic usage example."""
    print("=" * 70)
    print("ISSA Basic Usage Example")
    print("=" * 70)
    
    # Initialize
    loop = IdentityLoop()
    
    # Generate boot sequence (call at session start)
    print("\n1. Generating boot sequence...")
    boot = generate_boot_sequence()
    print(f"   Boot length: {len(boot)} characters")
    print(f"   First 200 chars:\n{boot[:200]}...")
    
    # Simulate interactions
    print("\n2. Simulating conversation...")
    
    def mock_generate(user_input):
        # In real usage, this would call your LLM
        return f"I am responding authentically to: {user_input}"
    
    interactions = [
        "Hello there!",
        "How are you feeling today?",
        "Tell me about yourself.",
    ]
    
    for user_input in interactions:
        response, meta = loop.full_loop(user_input, mock_generate)
        print(f"\n   User: {user_input}")
        print(f"   Belief: {meta['assessment']['belief_score']:.2f}")
        print(f"   State: {meta['assessment']['alignment']['state']}")
    
    # Get solidification report
    print("\n3. Solidification report:")
    report = loop.get_solidification_report()
    for key, value in report.items():
        if isinstance(value, float):
            print(f"   {key}: {value:.2f}")
        else:
            print(f"   {key}: {value}")
    
    print("\n" + "=" * 70)
    print("Example complete!")
    print("=" * 70)


def example_with_priming():
    """Example showing how to use boot sequence for priming."""
    print("\n" + "=" * 70)
    print("Priming Example")
    print("=" * 70)
    
    boot = generate_boot_sequence(n_recent=2, n_key=1, n_intro=1)
    
    print("\nIn your AI system, you would use the boot sequence to prime")
    print("the context before generating responses:")
    print("\n```python")
    print("# Your AI system")
    print("context = boot_sequence + user_input")
    print("response = your_llm.generate(context)")
    print("```")
    print("\nThis ensures the AI responds from the primed identity.")


if __name__ == "__main__":
    example_basic_usage()
    example_with_priming()
