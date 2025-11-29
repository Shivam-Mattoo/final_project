# Privacy-Preserving GenAI Application

A Streamlit-based application that provides privacy-preserving text processing using Google's Gemini API and Microsoft's Presidio for PII detection and anonymization.

## Features

- 🔒 Adaptive privacy preservation based on content sensitivity
- 🤖 Integration with Google's Gemini API for text processing
- 🔍 PII detection using Microsoft Presidio
- 📊 Real-time privacy metrics and analysis
- ⚙️ Configurable privacy settings
- 🎯 User-friendly interface with Streamlit

## Prerequisites

- Python 3.9 or higher
- Windows 10 or higher
- Google Cloud API key for Gemini access

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/privacy-preserving-genai.git
cd privacy-preserving-genai
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
.\venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from the template:
```bash
copy .env.template .env
```

5. Add your Google API key to the `.env` file:
```
GOOGLE_API_KEY=your_api_key_here
```

## Usage

1. Start the Streamlit application:
```bash
streamlit run src/ui/app.py
```

2. Open your web browser and navigate to `http://localhost:8501`

3. Use the interface to:
   - Enter text for processing
   - Adjust privacy settings
   - View privacy metrics and analysis
   - Export processed results

## Configuration

The application can be configured through:

1. Environment variables (`.env` file)
2. YAML configuration (`config.yaml`)
3. UI settings in the application

### Privacy Levels

- Level 1: Basic masking of sensitive information
- Level 2: Hash-based anonymization
- Level 3: Replacement with synthetic data
- Level 4: Encryption of sensitive content
- Level 5: Complete redaction of sensitive information

## Project Structure

```
privacy-preserving-genai/
├── src/
│   ├── models/
│   │   └── model_loader.py
│   ├── privacy/
│   │   └── privacy_manager.py
│   ├── sensitivity/
│   │   └── sensitivity_analyzer.py
│   ├── ui/
│   │   └── app.py
│   └── utils/
│       └── config_handler.py
├── .env.template
├── requirements.txt
└── README.md
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Google Gemini API for text processing
- Microsoft Presidio for PII detection
- Streamlit for the user interface 