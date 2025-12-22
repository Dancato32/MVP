# test_model_directly.py
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

print("🧪 DIRECT MODEL TEST (No Django)")
print("=" * 60)

# Your model path
MODEL_PATH = "C:/Users/danie/NEXA_ENGINE/tinyllama-1.1b"
print(f"📁 Checking model at: {MODEL_PATH}")
print(f"✅ Path exists: {os.path.exists(MODEL_PATH)}")

if not os.path.exists(MODEL_PATH):
    print("❌ MODEL NOT FOUND!")
    print("\n💡 Check: Is your model in this folder?")
    print("   C:/Users/danie/NEXA_ENGINE/tinyllama-1.1b/")
    exit(1)

# List files
print(f"\n📄 Files in model folder:")
files = os.listdir(MODEL_PATH)
for f in files[:10]:  # Show first 10
    print(f"   - {f}")

# Try to load the model
print("\n🔧 Attempting to load model...")
try:
    # 1. Load tokenizer
    print("1. Loading tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    print("   ✅ Tokenizer loaded")
    
    # Fix padding
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    # 2. Load model
    print("2. Loading model...")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        device_map="cpu",  # Force CPU
        torch_dtype=torch.float32,
        low_cpu_mem_usage=True,
    )
    print("   ✅ Model loaded")
    print(f"   📊 Model device: {model.device}")
    
    # 3. Test inference
    print("\n3. Testing inference...")
    test_prompts = [
        "What is 2+2?",
        "Explain photosynthesis",
        "What is a noun?",
    ]
    
    for prompt in test_prompts:
        print(f"\n   📝 Prompt: {prompt}")
        
        # Tokenize
        inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        # Generate
        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=100,
                temperature=0.7,
                do_sample=True,
            )
        
        # Decode
        response = tokenizer.decode(outputs[0], skip_special_tokens=True)
        print(f"   🤖 Response: {response}")
        
    print("\n" + "=" * 60)
    print("🎉 MODEL WORKS PERFECTLY!")
    print("=" * 60)
    print("\n✅ Your AI model is fully functional!")
    print("💡 The issue is with Django/imports, NOT the model")
    
except Exception as e:
    print(f"\n❌ ERROR: {e}")
    import traceback
    traceback.print_exc()
    
    print("\n💡 TROUBLESHOOTING:")
    print("1. Check if you have enough RAM (8GB+ needed)")
    print("2. Try a smaller prompt")
    print("3. Check PyTorch installation")