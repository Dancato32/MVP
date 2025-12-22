# tutor_api/services/ai_service.py - WORKING VERSION
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

print("🤖 AI Tutor Service Starting...")

class AITutor:
    def __init__(self):
        self.model_path = "C:/Users/danie/NEXA_ENGINE/tinyllama-1.1b"
        self.model = None
        self.tokenizer = None
        
        print(f"📁 Model path: {self.model_path}")
        print(f"✅ Path exists: {os.path.exists(self.model_path)}")
        
        if os.path.exists(self.model_path):
            try:
                print("📥 Loading tokenizer...")
                self.tokenizer = AutoTokenizer.from_pretrained(self.model_path)
                
                if self.tokenizer.pad_token is None:
                    self.tokenizer.pad_token = self.tokenizer.eos_token
                
                print("📥 Loading model...")
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_path,
                    device_map="cpu",
                    torch_dtype=torch.float32,
                    low_cpu_mem_usage=True,
                )
                print("✅ Model loaded successfully!")
            except Exception as e:
                print(f"❌ Error loading model: {e}")
                self.model = None
        else:
            print("❌ Model folder not found!")
    
    def ask_tutor(self, question, subject="General"):
        if self.model is None:
            return "AI Model not loaded. Please check setup."
        
        try:
            prompt = f"""You are a WAEC tutor from Ghana. Answer clearly and helpfully.

Subject: {subject}
Question: {question}

Please provide a step-by-step explanation:

"""
            
            inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
            
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=300,
                temperature=0.7,
                do_sample=True,
                top_p=0.9,
            )
            
            response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            if prompt in response:
                response = response[len(prompt):].strip()
            
            return response
            
        except Exception as e:
            return f"Error: {str(e)}"

# Create global instance
ai_tutor = AITutor()

if __name__ == "__main__":
    if ai_tutor.model:
        answer = ai_tutor.ask_tutor("What is photosynthesis?", "Science")
        print(f"Test: {answer[:200]}...")
    else:
        print("Model not loaded")