# debug_ai.py
import sys
import os
import traceback

print("🔍 Debugging AI Tutor Import...")
print(f"Current directory: {os.getcwd()}")

# Try to import ai_service directly
try:
    print("\n1. Trying to import ai_service...")
    from tutor_api.services import ai_service
    print("   ✅ ai_service module imported")
    
    # Check what's in it
    print("   🔍 Contents of ai_service:")
    for item in dir(ai_service):
        if not item.startswith('_'):
            print(f"     - {item}")
    
    # Try to access ai_tutor
    print("\n2. Trying to access ai_tutor...")
    if hasattr(ai_service, 'ai_tutor'):
        print("   ✅ ai_tutor exists")
        tutor = ai_service.ai_tutor
        print(f"   Model loaded: {tutor.model is not None}")
        print(f"   Model path: {getattr(tutor, 'model_path', 'Not set')}")
    else:
        print("   ❌ ai_tutor not found in ai_service")
        
except ImportError as e:
    print(f"   ❌ ImportError: {e}")
    print(f"   💡 Check if tutor_api/services/ai_service.py exists")
    
except Exception as e:
    print(f"   ❌ Error: {e}")
    traceback.print_exc()

# Check file exists
print(f"\n3. Checking if ai_service.py exists...")
ai_service_path = os.path.join("tutor_api", "services", "ai_service.py")
print(f"   Path: {ai_service_path}")
print(f"   Exists: {os.path.exists(ai_service_path)}")

if os.path.exists(ai_service_path):
    print("\n4. File content (first 10 lines):")
    with open(ai_service_path, 'r') as f:
        for i, line in enumerate(f):
            if i < 10:
                print(f"   {i+1}: {line.rstrip()}")
            else:
                break