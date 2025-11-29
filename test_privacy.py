from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

def test_privacy_levels():
    # Initialize the engines
    analyzer = AnalyzerEngine()
    anonymizer = AnonymizerEngine()

    # Test text with various sensitive information
    test_text = "Use email jane.doe@email.com or call 555-1234. My SSN is 987-654-3210. Password is mySecret123."

    # First, analyze the text to find entities
    analyzer_results = analyzer.analyze(text=test_text, language="en")

    print("\n=== Privacy Protection Examples ===\n")
    print("Original Text:")
    print(test_text)
    print("\n-----------------------------------")

    # Test different privacy levels
    
    # Level 1 - Masking (least privacy)
    mask_operator = OperatorConfig("mask", {"masking_char": "*", "chars_to_mask": 4, "from_end": True})
    mask_result = anonymizer.anonymize(text=test_text, analyzer_results=analyzer_results, operators={"DEFAULT": mask_operator})
    print("\nLevel 1 (Mask):")
    print(mask_result.text)

    # Level 2 - Replace with type
    replace_operator = OperatorConfig("replace", {"new_value": "<{entity_type}>"})
    replace_result = anonymizer.anonymize(text=test_text, analyzer_results=analyzer_results, operators={"DEFAULT": replace_operator})
    print("\nLevel 2 (Replace):")
    print(replace_result.text)

    # Level 3 - Hash
    hash_operator = OperatorConfig("hash", {"hash_type": "sha256"})
    hash_result = anonymizer.anonymize(text=test_text, analyzer_results=analyzer_results, operators={"DEFAULT": hash_operator})
    print("\nLevel 3 (Hash):")
    print(hash_result.text)

    # Level 4 - Encrypt (Note: This requires proper key setup)
    try:
        encrypt_operator = OperatorConfig("encrypt", {"key": "this_is_a_128_bit_key_for_aes_encryption_!!"})
        encrypt_result = anonymizer.anonymize(text=test_text, analyzer_results=analyzer_results, operators={"DEFAULT": encrypt_operator})
        print("\nLevel 4 (Encrypt):")
        print(encrypt_result.text)
    except Exception as e:
        print("\nLevel 4 (Encrypt) - Not shown due to key requirements")

    # Level 5 - Redact (most privacy)
    redact_operator = OperatorConfig("redact", {})
    redact_result = anonymizer.anonymize(text=test_text, analyzer_results=analyzer_results, operators={"DEFAULT": redact_operator})
    print("\nLevel 5 (Redact):")
    print(redact_result.text)

if __name__ == "__main__":
    test_privacy_levels() 