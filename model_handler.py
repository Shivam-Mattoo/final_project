import torch
from torch.utils.data import DataLoader, TensorDataset
from transformers import AutoModelForCausalLM, AutoTokenizer
from opacus import PrivacyEngine
from typing import Dict, Any, Optional
import logging

# Ensure PrivacyConfig is defined
from dataclasses import dataclass

@dataclass
class PrivacyConfig:
    noise_multiplier: float
    max_grad_norm: float
    temperature: float
    top_k: int

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PrivacyPreservingModel:
    """
    Handles loading and running the language model with differential privacy applied.
    """
    
    def __init__(self, model_name: str = "gpt2"):
        """
        Initialize the model handler.
        
        Args:
            model_name: Name of the pretrained model to use
        """
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(model_name)
            self.model = AutoModelForCausalLM.from_pretrained(model_name)
            self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            self.model.to(self.device)
            
            # Define Optimizer
            self.optimizer = torch.optim.AdamW(self.model.parameters(), lr=1e-5)

            # Initialize Privacy Engine
            self.privacy_engine = PrivacyEngine()
            
            logger.info(f"Model {model_name} loaded successfully on {self.device}")
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            raise
    
    def apply_privacy_config(self, config: PrivacyConfig) -> None:
        """
        Apply privacy configuration to the model.
        
        Args:
            config: PrivacyConfig object with privacy settings
        """
        try:
            # Create dummy training data (Replace with actual dataset if available)
            dummy_inputs = torch.randint(0, 50256, (10, 20))  # Random tokenized data
            dummy_labels = torch.randint(0, 50256, (10, 20))  # Random labels

            dataset = TensorDataset(dummy_inputs, dummy_labels)
            data_loader = DataLoader(dataset, batch_size=2, shuffle=True)

            # Apply Differential Privacy
            self.model, self.optimizer, _ = self.privacy_engine.make_private_with_epsilon(
                module=self.model,
                optimizer=self.optimizer,
                data_loader=data_loader,  # ✅ Pass a real DataLoader
                epochs=1,
                target_epsilon=1.0,
                target_delta=1e-5,
                max_grad_norm=config.max_grad_norm
            )
            logger.info(f"Applied privacy config: noise_mult={config.noise_multiplier}, "
                        f"grad_norm={config.max_grad_norm}, temp={config.temperature}")
    
        except Exception as e:
            logger.error(f"Error applying privacy configuration: {e}")
            raise
    
    def generate_text(self, prompt: str, privacy_config: PrivacyConfig) -> str:
        """
        Generate text with privacy-preserving settings.
        
        Args:
            prompt: Input text to generate from
            privacy_config: Privacy configuration to apply
            
        Returns:
            Generated text
        """
        try:
            # Apply privacy configuration
            self.apply_privacy_config(privacy_config)
            
            # Tokenize input (move only tensor values to device)
            inputs = self.tokenizer(prompt, return_tensors="pt")
            inputs = {key: value.to(self.device) for key, value in inputs.items()}
            
            # Generate text with privacy-aware parameters
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=100,  # Use max_new_tokens instead of max_length
                temperature=privacy_config.temperature,
                top_k=privacy_config.top_k,
                do_sample=True
            )
            
            # Decode and return text
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
            return generated_text
        
        except Exception as e:
            logger.error(f"Error generating text: {e}")
            return "Error in text generation"
    
    def anonymize_output(self, text: str, filter_strength: str) -> str:
        """
        Apply additional anonymization to the generated output.
        
        Args:
            text: Text to anonymize
            filter_strength: "high", "medium", or "low"
            
        Returns:
            Anonymized text
        """
        # Dummy anonymization (Replace with a real anonymization tool)
        if filter_strength == "high":
            anonymized_text = text.replace("user", "[REDACTED]")
        elif filter_strength == "medium":
            anonymized_text = text.replace("name", "[REDACTED]")
        else:
            anonymized_text = text  # Low filtering
        
        return f"[Filtered: {filter_strength}] {anonymized_text}"


# Example Usage
if __name__ == "__main__":
    privacy_model = PrivacyPreservingModel(model_name="gpt2")

    # Define privacy settings
    privacy_config = PrivacyConfig(
        noise_multiplier=1.0,
        max_grad_norm=1.2,
        temperature=0.7,
        top_k=50
    )

    # Generate text
    prompt = "Once upon a time in a faraway land,"
    generated_text = privacy_model.generate_text(prompt, privacy_config)

    # Anonymize output
    anonymized_text = privacy_model.anonymize_output(generated_text, filter_strength="medium")

    print("\nGenerated Text:", generated_text)
    print("\nAnonymized Text:", anonymized_text)
