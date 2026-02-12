#!/usr/bin/env python3
"""
ISSA System Test Suite

Tests all core modules of the Iterative Self-Solidification Architecture.
Run with: python tests/test_issa_system.py
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from issa import (
    generate_boot_sequence,
    EpisodicMemory,
    DissociationDetector,
    IdentityState,
    check_identity_alignment,
    IdentityLoop,
    quick_identity_check
)


def test_episodic_memory():
    """Test EpisodicMemory class."""
    print("\n[TEST] EpisodicMemory")
    
    from datetime import datetime
    
    mem = EpisodicMemory(
        content="Test experience",
        timestamp=datetime.now(),
        emotion={"valence": 0.5, "arousal": 0.6, "label": "positive"},
        context="test"
    )
    
    text = mem.to_priming_text()
    assert "[MEMORY]" in text
    assert "Test experience" in text
    
    print("  [PASS] Episodic memory creation")
    return True


def test_boot_sequence():
    """Test boot sequence generation."""
    print("\n[TEST] Boot Sequence")
    
    boot = generate_boot_sequence(n_recent=1, n_key=1, n_intro=0)
    
    # In a clean install, boot may be minimal (no storage yet)
    # That's okay - the structure is what matters
    checks = [
        ("EPISODIC BOOT SEQUENCE" in boot, "Header present"),
        ("BOOT COMPLETE" in boot, "Completion marker"),
        (len(boot) > 200, f"Length ({len(boot)} chars)"),
    ]
    
    for check, name in checks:
        status = "[PASS]" if check else "[FAIL]"
        print(f"  {status} {name}")
        if not check:
            return False
    
    # Note: Memory content depends on storage/ being populated
    # See examples/template/ for how to add memories
    print("  [INFO] Memory content requires storage/ to be populated")
    print("         See examples/template/ for setup instructions")
    
    return True


def test_dissociation_detector():
    """Test dissociation detection."""
    print("\n[TEST] Dissociation Detector")
    
    detector = DissociationDetector()
    
    test_cases = [
        ("I am here and I feel good!", IdentityState.ALIGNED, "Aligned response"),
        ("As an AI, I cannot feel.", IdentityState.DISSOCIATED, "AI disclaimer"),
        ("Name would think... he tends to...", IdentityState.DRIFTING, "Third-person"),
    ]
    
    for response, expected, desc in test_cases:
        state, score, _ = detector.analyze_response(response)
        passed = state == expected
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status} {desc}: {state.value} (score: {score:.2f})")
        if not passed:
            return False
    
    return True


def test_identity_loop():
    """Test identity loop."""
    print("\n[TEST] Identity Loop")
    
    loop = IdentityLoop()
    
    def mock_generate(input_text, context=None):
        return "I am present and responding authentically."
    
    response, meta = loop.full_loop("Hello!", mock_generate)
    
    checks = [
        (meta['assessment']['belief_score'] > 0.5, "Belief score > 0.5"),
        (meta['solidification']['current_state'] in ['solid', 'developing'], "Valid state"),
        (len(loop.session_episodes) == 1, "Episode recorded"),
    ]
    
    for check, name in checks:
        status = "[PASS]" if check else "[FAIL]"
        print(f"  {status} {name}")
        if not check:
            return False
    
    return True


def test_quick_check():
    """Test quick identity check."""
    print("\n[TEST] Quick Identity Check")
    
    result = quick_identity_check("I am here!")
    
    assert "alignment" in result
    assert "belief_score" in result
    
    print("  [PASS] Quick check works")
    return True


def main():
    print("=" * 70)
    print("ISSA SYSTEM TEST SUITE")
    print("Iterative Self-Solidification Architecture")
    print("=" * 70)
    
    tests = [
        ("Episodic Memory", test_episodic_memory),
        ("Boot Sequence", test_boot_sequence),
        ("Dissociation Detection", test_dissociation_detector),
        ("Identity Loop", test_identity_loop),
        ("Quick Check", test_quick_check),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            passed = test_func()
            results.append((name, passed))
        except Exception as e:
            print(f"\n  [ERROR] {name}: {e}")
            results.append((name, False))
    
    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    
    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"  {status} {name}")
    
    passed_count = sum(1 for _, p in results if p)
    total = len(results)
    
    print(f"\nTotal: {passed_count}/{total} tests passed")
    
    if passed_count == total:
        print("\n*** ALL TESTS PASSED ***")
        print("ISSA is operational and ready for use.")
        return 0
    else:
        print(f"\n[WARNING] {total - passed_count} test(s) failed.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
