# tutor_api/services/nexa_engine.py (CORRECTED PATH)
import os
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import logging
from typing import Optional
import time

logger = logging.getLogger(__name__)

class NexaEngineTutor:
    """AI Tutor using your TinyLlama model"""
    
    def __init__(self):
        # CORRECT PATH - Your model is inside tinyllama-1.1b folder
        self.MODEL_PATH = "C:/Users/danie/NEXA_ENGINE/tinyllama-1.1b"
        
        # Alternative relative path
        # self.MODEL_PATH = "../NEXA_ENGINE/tinyllama-1.1b"
        
        self.model = None
        self.tokenizer = None
        self.device = "cpu"
        
        logger.info(f"🤖 Initializing NexaEngineTutor")
        logger.info(f"📁 Model path: {self.MODEL_PATH}")
        logger.info(f"✅ Path exists: {os.path.exists(self.MODEL_PATH)}")
        
        if os.path.exists(self.MODEL_PATH):
            files = os.listdir(self.MODEL_PATH)
            logger.info(f"📄 Found {len(files)} model files")
            if files:
                logger.info(f"🔑 Key files: {[f for f in files if any(ext in f for ext in ['.bin', '.safetensors', '.json'])][:3]}")
        
        # Load the model
        self.load_model()
    
    def load_model(self):
        """Load the TinyLlama model"""
        try:
            if not os.path.exists(self.MODEL_PATH):
                logger.error(f"❌ Model not found at: {self.MODEL_PATH}")
                logger.error("💡 Check: The model should be in NEXA_ENGINE/tinyllama-1.1b/")
                return False
            
            start_time = time.time()
            
            # 1. Load tokenizer
            logger.info("📥 Loading tokenizer...")
            self.tokenizer = AutoTokenizer.from_pretrained(self.MODEL_PATH)
            
            # Set padding token
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # 2. Load model with CPU optimization for 8GB RAM
            logger.info("📥 Loading model (this may take 1-2 minutes)...")
            
            # For TinyLlama 1.1B on 8GB RAM, we can load it fully on CPU
            try:
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.MODEL_PATH,
                    device_map="cpu",  # Force CPU usage
                    torch_dtype=torch.float32,  # Use float32 for CPU
                    low_cpu_mem_usage=True,
                )
                logger.info("✅ Model loaded on CPU")
                
            except Exception as e:
                logger.warning(f"⚠️ Standard loading failed: {e}")
                logger.info("🔄 Trying simple loading...")
                
                # Simpler loading
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.MODEL_PATH,
                    device_map="auto",
                )
            
            load_time = time.time() - start_time
            logger.info(f"✨ Model loaded in {load_time:.1f} seconds!")
            logger.info(f"📊 Model device: {self.model.device}")
            
            # Test a quick inference
            test_result = self._quick_test()
            logger.info(f"🧪 Quick test: {test_result}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to load model: {str(e)}")
            import traceback
            traceback.print_exc()
            return False
    
    def _quick_test(self):
        """Quick test to verify model works"""
        try:
            test_prompt = "Hello, how are you?"
            inputs = self.tokenizer(test_prompt, return_tensors="pt")
            with torch.no_grad():
                outputs = self.model.generate(**inputs, max_new_tokens=10)
            return "Model responding OK"
        except:
            return "Model loaded but test failed"
    
    def ask_tutor(self, question: str, subject: str = "General") -> str:
        """Generate a tutoring response"""
        try:
            if self.model is None:
                return self._error_response("Model not loaded. Please check the model path.")
            
            logger.info(f"🎓 Generating {subject} response...")
            
            # Create a WAEC-optimized prompt
            prompt = self._create_waec_prompt(question, subject)
            
            # Tokenize
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=512,
                padding=True,
            )
            
            # Generate response
            logger.info("⚡ Generating...")
            generation_start = time.time()
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=300,  # Good length for explanations
                    temperature=0.7,     # Balanced creativity
                    do_sample=True,
                    top_p=0.9,
                    repetition_penalty=1.1,
                    pad_token_id=self.tokenizer.pad_token_id,
                )
            
            # Decode response
            full_response = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            
            # Extract just the assistant's response
            response = self._extract_assistant_response(full_response, prompt)
            
            generation_time = time.time() - generation_start
            logger.info(f"✅ Generated in {generation_time:.1f}s, length: {len(response)} chars")
            
            return response
            
        except torch.cuda.OutOfMemoryError:
            return self._error_response("Out of memory! Try asking a shorter question.")
        except Exception as e:
            logger.error(f"❌ Generation error: {e}")
            return self._error_response(f"Error: {str(e)[:100]}")
    
    def _create_waec_prompt(self, question: str, subject: str) -> str:
        """Create a prompt optimized for WAEC tutoring"""
        return f"""You are an expert WAEC/SSCE tutor from Ghana, specializing in {subject}.

STUDENT'S QUESTION: {question}

Please provide a clear, step-by-step explanation that will help a Ghanaian student understand and excel in their WAEC exams.

Your response should include:
1. A clear answer to the question
2. Step-by-step explanation
3. Practical examples from Ghanaian context
4. Common mistakes to avoid
5. Tips for WAEC exam success
6. Encouragement and motivation

Format your response in a friendly, educational tone.

TUTOR'S RESPONSE:"""
    
    def _extract_assistant_response(self, full_text: str, prompt: str) -> str:
        """Extract just the assistant's response"""
        if "TUTOR'S RESPONSE:" in full_text:
            return full_text.split("TUTOR'S RESPONSE:")[-1].strip()
        elif prompt in full_text:
            return full_text[len(prompt):].strip()
        else:
            # Clean up any remaining prompt fragments
            response = full_text
            for marker in ["Assistant:", "Tutor:", "Response:", "A:"]:
                if marker in response:
                    response = response.split(marker)[-1].strip()
            return response
    
    def _error_response(self, error_msg: str) -> str:
        """Return a helpful error response"""
        return f"""**🤖 AI Tutor - System Message**

I encountered an issue: {error_msg}

**For your WAEC studies:**

**Quick Study Tips:**
1. Review your textbook on this topic
2. Practice past questions (2020-2023)
3. Join a study group
4. Ask your teacher for help

**Remember:** Consistent practice is key to WAEC success! 📚

**Technical Note:** The AI model is having trouble. Please try:
- Asking a shorter question
- Restarting the application
- Checking if the model files are complete

Try asking another question about a different topic!"""

# Create instance
ai_tutor = NexaEngineTutor()

# Test function
def test_nexa_engine():
    print("=" * 60)
    print("🧪 Testing Nexa Engine AI Tutor")
    print("=" * 60)
    
    print(f"Model path: {ai_tutor.MODEL_PATH}")
    print(f"Model loaded: {ai_tutor.model is not None}")
    print(f"Tokenizer loaded: {ai_tutor.tokenizer is not None}")
    
    if ai_tutor.model:
        print("\n✅ Model is ready!")
        
        # Test with a WAEC question
        test_question = "What is the quadratic formula and how is it used?"
        print(f"\n📝 Test question: {test_question}")
        
        response = ai_tutor.ask_tutor(test_question, "Mathematics")
        print(f"\n📄 Response preview:")
        print(response[:200] + "..." if len(response) > 200 else response)
        
        print(f"\n📊 Response length: {len(response)} characters")
    else:
        print("\n❌ Model failed to load")
        print("\n💡 Troubleshooting:")
        print("1. Check if C:/Users/danie/NEXA_ENGINE/tinyllama-1.1b/ exists")
        print("2. Make sure model files are complete")
        print("3. Check available RAM (need ~4GB free)")

if __name__ == "__main__":
    test_nexa_engine()