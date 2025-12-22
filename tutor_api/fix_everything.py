# fix_everything.py
import os
import sys

print("🔧 COMPLETE AI TUTOR FIX")
print("=" * 60)

# 1. Check current directory
print(f"Current: {os.getcwd()}")
correct_path = r"C:\Users\danie\nexa-ai"
if os.getcwd().lower() != correct_path.lower():
    print(f"❌ WRONG DIRECTORY!")
    print(f"   You are in: {os.getcwd()}")
    print(f"   Should be in: {correct_path}")
    print("\n💡 Run: cd C:\\Users\\danie\\nexa-ai")
    sys.exit(1)

print("✅ In correct directory")

# 2. Create ai_service.py with correct content
ai_service_content = '''# tutor_api/services/ai_service.py
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

print("🤖 Initializing AI Tutor...")

class AITutor:
    def __init__(self):
        # Your model path
        self.model_path = "C:/Users/danie/NEXA_ENGINE/tinyllama-1.1b"
        self.model = None
        self.tokenizer = None
        
        print(f"📁 Model path: {self.model_path}")
        
        if os.path.exists(self.model_path):
            print(f"✅ Model folder exists")
            self.load_model()
        else:
            print(f"❌ Model folder NOT FOUND!")
            print(f"   Check: {self.model_path}")
    
    def load_model(self):
        """Load the AI model"""
        try:
            print("📥 Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
            
            # Fix padding
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            print("📥 Loading model...")
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_path,
                device_map="cpu",  # Force CPU
                torch_dtype=torch.float32,
                low_cpu_mem_usage=True,
            )
            
            print("✅ MODEL LOADED SUCCESSFULLY!")
            
            # Quick test
            print("🧪 Quick test...")
            test_input = self.tokenizer("Hello", return_tensors="pt")
            with torch.no_grad():
                _ = self.model.generate(**test_input, max_new_tokens=1)
            print("✅ Model responds!")
            
        except Exception as e:
            print(f"❌ Failed to load model: {e}")
            import traceback
            traceback.print_exc()
            self.model = None
    
    def ask_tutor(self, question, subject="General"):
        """Answer a question"""
        if self.model is None:
            return f"⚠️ AI Model not loaded. Check: {self.model_path}"
        
        try:
            # Create a good prompt
            prompt = f"""You are a WAEC tutor from Ghana. Answer clearly and helpfully.

Subject: {subject}
Question: {question}

Answer:"""
            
            # Tokenize
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=512,
            )
            
            # Generate response
            print(f"⚡ Generating answer for: {question[:30]}...")
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=250,
                    temperature=0.7,
                    do_sample=True,
                    top_p=0.9,
                )
            
            # Decode
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract just the answer
            if prompt in response:
                response = response[len(prompt):].strip()
            
            return response
            
        except Exception as e:
            return f"❌ Error: {str(e)}"

# Create global instance
ai_tutor = AITutor()

# Test if run directly
if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🧪 DIRECT TEST")
    print("=" * 60)
    
    if ai_tutor.model:
        print("✅ Model is loaded and ready!")
        
        # Test questions
        tests = [
            ("What is photosynthesis?", "Science"),
            ("Solve 2x + 5 = 15", "Mathematics"),
            ("What is a noun?", "English"),
        ]
        
        for question, subject in tests:
            print(f"\n📝 {subject}: {question}")
            answer = ai_tutor.ask_tutor(question, subject)
            print(f"📄 {answer[:150]}...")
    else:
        print("❌ Model failed to load")
        print(f"💡 Check: {ai_tutor.model_path}")
'''

# 3. Create the directory if it doesn't exist
services_dir = os.path.join("tutor_api", "services")
os.makedirs(services_dir, exist_ok=True)

# 4. Write the file
ai_service_path = os.path.join(services_dir, "ai_service.py")
with open(ai_service_path, 'w', encoding='utf-8') as f:
    f.write(ai_service_content)

print(f"✅ Created: {ai_service_path}")

# 5. Test the import
print("\n🔍 Testing import...")
try:
    sys.path.insert(0, os.getcwd())
    
    from tutor_api.services.ai_service import ai_tutor
    print("✅ ai_tutor imported successfully")
    
    if ai_tutor.model:
        print("✅ Model is loaded!")
        
        # Quick test
        answer = ai_tutor.ask_tutor("What is 2+2?", "Math")
        print(f"🧪 Test answer: {answer[:100]}...")
    else:
        print("❌ Model not loaded")
        print(f"💡 Check path: {ai_tutor.model_path}")
        
except ImportError as e:
    print(f"❌ Import error: {e}")
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("🎉 FIX COMPLETE!")
print("=" * 60)
print("\nNext steps:")
print("1. Restart Django server: python manage.py runserver")
print("2. Visit: http://127.0.0.1:8000/tutor/tutor-chat/")
print("3. Ask a question like 'What is photosynthesis?'")