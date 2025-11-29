import os
import google.generativeai as genai
from dotenv import load_dotenv
from google.generativeai.types import GenerationConfig

class ModelLoader:
    def __init__(self):
        load_dotenv()
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        genai.configure(api_key=api_key)
        
    def load_model(self, model_type="gemini-pro"):
        """Load and configure the Gemini model."""
        try:
            # Create generation config with parameters
            generation_config = GenerationConfig(
                temperature=float(os.getenv('TEMPERATURE', 0.7)),
                max_output_tokens=int(os.getenv('MAX_TOKENS', 1000))
            )
            
            # Initialize model with generation config
            model = genai.GenerativeModel(
                model_name=model_type,
                generation_config=generation_config
            )
            return model
        except Exception as e:
            raise Exception(f"Failed to load model: {str(e)}")
    
    def generate_response(self, model, prompt, privacy_context):
        """Generate a response while considering privacy context."""
        try:
            # Add privacy context to the prompt
            enhanced_prompt = self._enhance_prompt_with_privacy(prompt, privacy_context)
            
            # Generate response with the model's generation config
            response = model.generate_content(enhanced_prompt)
            return self._filter_response(response.text, privacy_context)
        except Exception as e:
            raise Exception(f"Failed to generate response: {str(e)}")
    
    def _enhance_prompt_with_privacy(self, prompt, privacy_context):
        """Enhance the prompt with privacy guidelines."""
        privacy_prefix = (
            f"Given a privacy level of {privacy_context['privacy_level']} "
            f"(on a scale of 1-5) and sensitivity score of {privacy_context['sensitivity_score']}, "
            "generate a response that respects these privacy constraints. "
            "Avoid including any specific personal information or sensitive details. "
            "Original prompt: "
        )
        return privacy_prefix + prompt
    
    def _filter_response(self, response, privacy_context):
        """Apply additional privacy filtering to the response if needed."""
        # Add more sophisticated filtering based on privacy context
        return response

def load_model(model_type="gemini-pro"):
    """Convenience function to create and load a model."""
    loader = ModelLoader()
    return loader.load_model(model_type) 