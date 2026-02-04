"""Simple manual test for HITLQuestion input validation (Issue #3023)"""
import sys
sys.path.insert(0, '/Users/esrefbatuhansimsar/Desktop/Forks/hive/core')

from framework.graph.hitl import HITLQuestion, HITLInputType


print("=" * 60)
print("Testing HITLQuestion Input Validation (Issue #3023)")
print("=" * 60)

# Test 1: SELECTION without options should raise error
print("\n1️⃣  Testing SELECTION without options...")
try:
    HITLQuestion(
        id="bad-selection",
        question="Choose an option",
        input_type=HITLInputType.SELECTION,
        options=[],  # Empty - should raise error
    )
    print("   ❌ FAILED: Should have raised ValueError!")
    sys.exit(1)
except ValueError as e:
    print(f"   ✅ PASSED: Correctly raised ValueError")
    print(f"      Error message: {e}")

# Test 2: STRUCTURED without fields should raise error
print("\n2️⃣  Testing STRUCTURED without fields...")
try:
    HITLQuestion(
        id="bad-structured",
        question="Fill in the fields",
        input_type=HITLInputType.STRUCTURED,
        fields={},  # Empty - should raise error
    )
    print("   ❌ FAILED: Should have raised ValueError!")
    sys.exit(1)
except ValueError as e:
    print(f"   ✅ PASSED: Correctly raised ValueError")
    print(f"      Error message: {e}")

# Test 3: Valid SELECTION with options should succeed
print("\n3️⃣  Testing valid SELECTION with options...")
try:
    q = HITLQuestion(
        id="good-selection",
        question="Choose an option",
        input_type=HITLInputType.SELECTION,
        options=["Option A", "Option B", "Option C"],
    )
    print(f"   ✅ PASSED: Created successfully")
    print(f"      ID: {q.id}, Options: {q.options}")
except Exception as e:
    print(f"   ❌ FAILED: Unexpected error: {e}")
    sys.exit(1)

# Test 4: Valid STRUCTURED with fields should succeed
print("\n4️⃣  Testing valid STRUCTURED with fields...")
try:
    q = HITLQuestion(
        id="good-structured",
        question="Fill in the form",
        input_type=HITLInputType.STRUCTURED,
        fields={"name": "Your full name", "email": "Your email address"},
    )
    print(f"   ✅ PASSED: Created successfully")
    print(f"      ID: {q.id}, Fields: {list(q.fields.keys())}")
except Exception as e:
    print(f"   ❌ FAILED: Unexpected error: {e}")
    sys.exit(1)

# Test 5: FREE_TEXT doesn't require options or fields
print("\n5️⃣  Testing FREE_TEXT (no validation needed)...")
try:
    q = HITLQuestion(
        id="free-text-question",
        question="Enter your response",
        input_type=HITLInputType.FREE_TEXT,
    )
    print(f"   ✅ PASSED: Created successfully")
    print(f"      ID: {q.id}, Type: {q.input_type}")
except Exception as e:
    print(f"   ❌ FAILED: Unexpected error: {e}")
    sys.exit(1)

# Test 6: APPROVAL doesn't require options or fields
print("\n6️⃣  Testing APPROVAL (no validation needed)...")
try:
    q = HITLQuestion(
        id="approval-question",
        question="Do you approve?",
        input_type=HITLInputType.APPROVAL,
    )
    print(f"   ✅ PASSED: Created successfully")
    print(f"      ID: {q.id}, Type: {q.input_type}")
except Exception as e:
    print(f"   ❌ FAILED: Unexpected error: {e}")
    sys.exit(1)

print("\n" + "=" * 60)
print("🎉 ALL TESTS PASSED!")
print("=" * 60)
print("\nValidation fix for Issue #3023 is working correctly.")
print("✓ SELECTION type requires non-empty options list")
print("✓ STRUCTURED type requires non-empty fields dict")
print("✓ Other input types work without validation")
