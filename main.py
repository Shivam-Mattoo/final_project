import argparse
import sys
import os
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(description="Privacy-Preserving GenAI")
    parser.add_argument('--mode', type=str, default='ui', choices=['ui', 'cli'],
                      help='Mode to run the application')
    parser.add_argument('--input', type=str, help='Input text for CLI mode')
    parser.add_argument('--privacy', type=str, default='medium', 
                      choices=['low', 'medium', 'high'],
                      help='Privacy preference level')
    return parser.parse_args()

def ui_mode():
    """Run the application in UI mode."""
    logger.info("Starting UI mode")
    # Import here to avoid unnecessary imports for CLI mode
    from src.ui.app import start_ui
    start_ui()

def cli_mode(input_text, privacy_preference):
    """
    Run the application in CLI mode.
    
    Args:
        input_text: Text input to process
        privacy_preference: Privacy preference level
    """
    logger.info("Starting CLI mode")
    from src.privacy.controller import PrivacyController
    from src.models.model_handler import PrivacyPreservingModel
    
    if not input_text:
        logger.error("No input text provided for CLI mode")
        print("Error: Please provide input text using --input argument")
        sys.exit(1)
    
    # Process input with privacy controller
    controller = PrivacyController(user_preference=privacy_preference)
    sensitivity_level, details, privacy_config = controller.analyze_input(input_text)
    
    # Display sensitivity analysis
    print("\n=== SENSITIVITY ANALYSIS ===")
    print(f"Input text: {input_text}")
    print(f"Detected sensitivity level: {sensitivity_level.upper()}")
    print(f"Reason: {details['level_reason']}")
    
    if details['entities']:
        print("Detected entities:")
        for entity in details['entities']:
            print(f"  - {entity}")
    
    # Display privacy configuration
    print("\n=== PRIVACY CONFIGURATION ===")
    print(f"Noise Multiplier: {privacy_config.noise_multiplier}")
    print(f"Max Gradient Norm: {privacy_config.max_grad_norm}")
    print(f"Temperature: {privacy_config.temperature}")
    print(f"Top K: {privacy_config.top_k}")
    print(f"Filter Strength: {privacy_config.filter_strength}")
    
    # Generate text
    print("\n=== GENERATING TEXT ===")
    model = PrivacyPreservingModel()
    generated_text = model.generate_text(input_text, privacy_config)
    anonymized_text = model.anonymize_output(generated_text, privacy_config.filter_strength)
    
    # Display generated text
    print("\n=== GENERATED TEXT ===")
    print(anonymized_text)

def main():
    """Main entry point for the application."""
    args = parse_args()
    
    try:
        if args.mode == 'ui':
            ui_mode()
        else:
            cli_mode(args.input, args.privacy)
    except Exception as e:
        logger.error(f"Error running application: {e}")
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()       