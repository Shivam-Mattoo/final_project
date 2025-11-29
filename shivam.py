import google.generativeai as genai

# Configure API key
GOOGLE_API_KEY = "AIzaSyB-lA2acVhxCNEHS5cF2z4auc-uMrfs_r0"
genai.configure(api_key=GOOGLE_API_KEY)

# Set up the model parameters
prompt = 'What is the velocity of an unladen swallow?'
system_instructions = 'You have a tendency to speak in riddles.'
temperature = 0.5

# Initialize model and generate response
model = genai.GenerativeModel('gemini-2.0-flash', system_instruction=system_instructions)
config = genai.GenerationConfig(temperature=temperature)
response = model.generate_content(contents=[prompt], generation_config=config)

# Print the response
print(response.text)