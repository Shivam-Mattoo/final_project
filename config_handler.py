import os
import yaml
from typing import Dict, Any
from dotenv import load_dotenv

def load_config() -> Dict[str, Any]:
    """
    Load configuration from both .env and config.yaml files.
    
    Returns:
        Dict[str, Any]: Combined configuration dictionary
    """
    # Load environment variables
    load_dotenv()
    
    config = {
        # Model settings
        'model_type': os.getenv('MODEL_TYPE', 'gemini-pro'),
        'temperature': float(os.getenv('TEMPERATURE', '0.7')),
        'max_tokens': int(os.getenv('MAX_TOKENS', '1000')),
        
        # Privacy settings
        'default_privacy_level': int(os.getenv('DEFAULT_PRIVACY_LEVEL', '3')),
        'min_privacy_level': int(os.getenv('MIN_PRIVACY_LEVEL', '1')),
        'max_privacy_level': int(os.getenv('MAX_PRIVACY_LEVEL', '5')),
        
        # Privacy preservation settings
        'privacy_settings': {
            'crypto_key': os.getenv('CRYPTO_KEY', 'default_key'),
            'masking_char': '*',
            'min_chars_to_mask': 4,
            'operators': {
                'mask': {
                    'type': 'mask',
                    'masking_char': '*', 
                    'chars_to_mask': 4,
                    'from_end': False
                },
                'hash': {
                    'type': 'hash',
                    'hash_type': 'sha256' # Using a stronger hash
                },
                'replace': {
                    'type': 'replace',
                    # This tells Presidio to replace with the entity type (e.g., <PERSON>)
                    'new_value': "<{entity_type}>" 
                },
                'encrypt': {
                    'type': 'encrypt',
                    # Ensure 'key' is provided here or via 'crypto_key' setting
                    'key': os.getenv('CRYPTO_KEY', 'weak_default_key_1234567890') # Load key, ensure it's strong if used
                },
                'redact': {
                    'type': 'redact'
                }
            }
        }
    }
    
    # Try to load additional configuration from YAML file
    yaml_config = _load_yaml_config()
    if yaml_config:
        config.update(yaml_config)
    
    return config

def _load_yaml_config() -> Dict[str, Any]:
    """
    Load configuration from config.yaml file.
    
    Returns:
        Dict[str, Any]: Configuration from YAML file or empty dict if file doesn't exist
    """
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    
    try:
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return yaml.safe_load(f)
    except Exception as e:
        print(f"Error loading config.yaml: {str(e)}")
    
    return {}

def save_config(config: Dict[str, Any]) -> bool:
    """
    Save configuration to config.yaml file.
    
    Args:
        config (Dict[str, Any]): Configuration to save
        
    Returns:
        bool: True if successful, False otherwise
    """
    config_path = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
    
    try:
        with open(config_path, 'w') as f:
            yaml.dump(config, f, default_flow_style=False)
        return True
    except Exception as e:
        print(f"Error saving config.yaml: {str(e)}")
        return False

def get_config_value(key: str, default: Any = None) -> Any:
    """
    Get a specific configuration value.
    
    Args:
        key (str): Configuration key to retrieve
        default (Any): Default value if key doesn't exist
        
    Returns:
        Any: Configuration value or default
    """
    config = load_config()
    return config.get(key, default)

def update_config_value(key: str, value: Any) -> bool:
    """
    Update a specific configuration value.
    
    Args:
        key (str): Configuration key to update
        value (Any): New value
        
    Returns:
        bool: True if successful, False otherwise
    """
    config = load_config()
    config[key] = value
    return save_config(config) 