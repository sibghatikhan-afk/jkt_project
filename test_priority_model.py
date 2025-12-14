"""
TEST SCRIPT - Verify Priority Model is Working
Run this to test your ML model before the demo
"""

import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(__file__))

print("=" * 70)
print("🧪 PRIORITY MODEL TEST SUITE")
print("=" * 70)
print()

# Test if models exist
print("📁 Checking for model files...")
if os.path.exists('priority_model.pkl'):
    print("   ✅ priority_model.pkl found")
else:
    print("   ❌ priority_model.pkl NOT FOUND!")
    print("   → Download it from outputs folder")
    sys.exit(1)

if os.path.exists('priority_vectorizer.pkl'):
    print("   ✅ priority_vectorizer.pkl found")
else:
    print("   ❌ priority_vectorizer.pkl NOT FOUND!")
    print("   → Download it from outputs folder")
    sys.exit(1)

print()

# Import AI
try:
    from ai_engine_demo import ProductionAI
    print("✅ AI Engine imported successfully")
except ImportError as e:
    print(f"❌ Failed to import AI Engine: {e}")
    print("   → Make sure ai_engine_demo.py is in the same folder")
    sys.exit(1)

print()
print("🤖 Initializing AI Engine...")
ai = ProductionAI()
print()

# Test cases
test_cases = [
    {
        "description": "Urgent: Safety hazard on production floor. Machine guard is broken and poses serious risk of injury to operators.",
        "expected": "high",
        "reason": "Critical safety issue with 'urgent' and 'safety hazard' keywords"
    },
    {
        "description": "Critical equipment breakdown causing production line stoppage. Need immediate maintenance.",
        "expected": "high",
        "reason": "Critical, breakdown, immediate keywords"
    },
    {
        "description": "Emergency: Fire extinguisher missing from section B. This is a serious safety violation.",
        "expected": "high",
        "reason": "Emergency + safety violation"
    },
    {
        "description": "Suggest implementing digital attendance system to replace manual punch cards. This will improve accuracy and save admin time.",
        "expected": "medium",
        "reason": "Process improvement suggestion"
    },
    {
        "description": "Introduce team building activities for employees to improve morale and collaboration.",
        "expected": "medium",
        "reason": "HR engagement suggestion"
    },
    {
        "description": "Quality inspection process can be improved with automated cameras to reduce defects.",
        "expected": "medium",
        "reason": "Quality improvement"
    },
    {
        "description": "Minor suggestion: Add more plants in the office cafeteria to make it look nicer.",
        "expected": "low",
        "reason": "Cosmetic improvement with 'minor' keyword"
    },
    {
        "description": "Small improvement: Better coffee machine in break room would be nice to have.",
        "expected": "low",
        "reason": "Nice to have, comfort improvement"
    },
    {
        "description": "something about machines",
        "expected": "any",  # Should be vague
        "reason": "Vague suggestion test"
    },
    {
        "description": "need improvement",
        "expected": "any",  # Should be vague
        "reason": "Very vague suggestion"
    }
]

print("🧪 Running test cases...")
print("=" * 70)
print()

passed = 0
failed = 0
vague_detected = 0

for i, test in enumerate(test_cases, 1):
    description = test["description"]
    expected = test["expected"]
    reason = test["reason"]
    
    print(f"Test {i}/{len(test_cases)}: {reason}")
    print(f"   Input: {description[:60]}...")
    
    # Analyze
    result = ai.analyze_suggestion(description, "PRODUCTION", "Test User")
    
    predicted = result['priority']
    is_vague = result['is_vague']
    clarity = result['clarity_score']
    
    print(f"   Predicted: {predicted.upper()} (score: {result['priority_score']:.2f})")
    print(f"   Clarity: {clarity:.2f} {'⚠️ VAGUE' if is_vague else '✅ CLEAR'}")
    
    # Check vagueness for last two tests
    if i >= 9:
        if is_vague:
            print(f"   ✅ PASS - Correctly detected as vague")
            passed += 1
            vague_detected += 1
        else:
            print(f"   ❌ FAIL - Should have been detected as vague")
            failed += 1
    else:
        # Check priority
        if expected == "any" or predicted == expected:
            print(f"   ✅ PASS - Correct priority")
            passed += 1
        else:
            print(f"   ❌ FAIL - Expected {expected.upper()}, got {predicted.upper()}")
            failed += 1
    
    print()

# Summary
print("=" * 70)
print("📊 TEST RESULTS")
print("=" * 70)
print(f"✅ Passed: {passed}/{len(test_cases)}")
print(f"❌ Failed: {failed}/{len(test_cases)}")
print(f"📝 Vague detected: {vague_detected}/2")
print(f"🎯 Success Rate: {(passed/len(test_cases)*100):.1f}%")
print()

if failed == 0:
    print("🎉 ALL TESTS PASSED! Your ML model is working perfectly!")
    print("✅ You're ready for the VP demo!")
elif passed >= 7:
    print("👍 Most tests passed. Model is working well.")
    print("   Review failed cases if any.")
elif passed >= 5:
    print("⚠️  Some tests failed. Model needs attention.")
    print("   Make sure you replaced ai_engine_demo.py")
else:
    print("❌ Many tests failed. Please check:")
    print("   1. Did you replace ai_engine_demo.py?")
    print("   2. Are the .pkl files in the same folder?")
    print("   3. Did you delete old database and run setup_demo.py?")

print()
print("=" * 70)

# Detailed explanation
print()
print("💡 HOW IT WORKS:")
print()
print("HIGH Priority Detection:")
print("  • Keywords: urgent, critical, emergency, safety, hazard, danger")
print("  • ML Model confidence > 70%")
print("  • Rule-based score > 70%")
print()
print("MEDIUM Priority Detection:")
print("  • Process improvement suggestions")
print("  • Quality/HR/Production topics")
print("  • ML Model confidence 50-70%")
print()
print("LOW Priority Detection:")
print("  • Keywords: minor, small, cosmetic, nice to have")
print("  • Convenience/comfort improvements")
print("  • ML Model confidence < 50%")
print()
print("VAGUE Detection:")
print("  • Clarity score < 0.4")
print("  • Missing specifics (who, what, where, why)")
print("  • Too short or generic")
print()
print("=" * 70)

