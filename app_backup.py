import os
import sys
import streamlit as st
import difflib  # For side-by-side comparison
from typing import List, Dict, Any
import html

# Add the src directory to the Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import necessary components (ensure these paths are correct)
try:
    # from models.model_loader import ModelLoader # REMOVED this line
    from privacy.privacy_manager import PrivacyManager
    from sensitivity.sensitivity_analyzer import SensitivityAnalyzer
    from utils import config_handler
    from presidio_anonymizer.entities import OperatorConfig # Needed for PrivacyManager fallback
except ImportError as e:
    st.error(f"Error importing modules: {e}. Please ensure the project structure and PYTHONPATH are correct.")
    st.stop()

# --- Constants ---
COLOR_PALETTE = {
    "primary": "#007bff",   # Blue
    "secondary": "#6c757d", # Gray
    "background": "#f8f9fa", # Light Gray
    "text": "#212529",      # Dark Gray
    "highlight": "#17a2b8", # Teal
    "redacted": "#dc3545",   # Red
    "entity_colors": {
        "DEFAULT": "#6c757d", # Gray for unknown/default
        "PERSON": "#ffc107", # Yellow
        "LOCATION": "#28a745", # Green
        "ORGANIZATION": "#17a2b8", # Teal
        "DATE_TIME": "#fd7e14", # Orange
        "EMAIL_ADDRESS": "#dc3545", # Red
        "PHONE_NUMBER": "#dc3545", # Red
        "CREDIT_CARD": "#dc3545", # Red
        "US_SSN": "#dc3545", # Red
        "PASSWORD": "#6f42c1", # Purple for custom
    }
}

# --- Helper Functions ---

def inject_custom_css():
    """Injects custom CSS for styling the Streamlit app."""
    st.markdown(f"""
    <style>
        /* General Styling */
        .stApp {{
            background-color: {COLOR_PALETTE['background']};
            color: {COLOR_PALETTE['text']};
        }}
        /* Make headers stand out */
        h1, h2, h3 {{
            color: {COLOR_PALETTE['primary']};
        }}
        .stButton>button {{
            background-color: {COLOR_PALETTE['primary']};
            color: white;
            border-radius: 5px;
            padding: 0.5rem 1rem;
            border: none;
            transition: background-color 0.2s ease;
        }}
        .stButton>button:hover {{
            background-color: #0056b3; /* Darker blue on hover */
            color: white;
        }}
        .stSlider [data-baseweb="slider"] {{
            color: {COLOR_PALETTE['primary']};
        }}

        /* Keyword Highlighting */
        .entity-tag {{
            display: inline-block;
            padding: 0.15em 0.4em;
            margin: 0 0.15em;
            line-height: 1.2;
            border-radius: 0.35em;
            border: 1px solid;
            font-size: 0.85em;
            font-weight: bold;
            cursor: help; /* Indicate hover is available */
            position: relative; /* Needed for tooltip positioning */
            vertical-align: middle;
        }}
        .entity-tag .tooltip-text {{
            visibility: hidden;
            min-width: 120px;
            background-color: #555;
            color: #fff;
            text-align: center;
            border-radius: 6px;
            padding: 5px 8px;
            position: absolute;
            z-index: 1;
            bottom: 130%; /* Position above the tag */
            left: 50%;
            margin-left: -60px; /* Use half of the width to center */
            opacity: 0;
            transition: opacity 0.3s;
            font-size: 0.9em; /* Smaller font size for tooltip */
            font-weight: normal;
        }}
        .entity-tag:hover .tooltip-text {{
            visibility: visible;
            opacity: 1;
        }}

        /* Redacted Text */
        .redacted-text-container {{
            background-color: #e9ecef; /* Light gray background */
            padding: 1rem;
            border-radius: 5px;
            border: 1px solid #ced4da;
            margin-bottom: 1rem;
        }}
        .redacted {{
            background-color: #adb5bd; /* Darker gray for redacted parts */
            color: #adb5bd;
            padding: 0.1em 0.3em;
            border-radius: 3px;
            user-select: none; /* Prevent selection of redacted content */
        }}
        .diff-highlight {{
             background-color: #ffeeba; /* Yellow highlight for diffs */
             padding: 0.1em;
             border-radius: 3px;
        }}

        /* Header */
         .app-header {{
            background-color: {COLOR_PALETTE['primary']};
            padding: 1rem 1.5rem;
            border-radius: 5px;
            color: white;
            margin-bottom: 1.5rem;
            display: flex;
            align-items: center;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
         }}
         .app-header img {{
             max-height: 45px;
             margin-right: 1.5rem;
         }}
         .app-header h1 {{
             margin: 0;
             font-size: 1.75rem;
             color: white; /* Ensure header text is white */
         }}

         /* Progress Bar */
        .stProgress > div > div > div > div {{
            background-color: {COLOR_PALETTE['highlight']};
        }}

        /* Metrics styling */
        .stMetric {{
             background-color: #ffffff;
             border: 1px solid #dee2e6;
             padding: 1rem;
             border-radius: .25rem;
             box-shadow: 0 1px 2px rgba(0,0,0,0.05);
        }}

        /* Improve spacing */
        .stTextArea, .stSelectbox, .stButton, .stRadio, .stExpander {{
            margin-bottom: 1rem;
        }}

    </style>
    """, unsafe_allow_html=True)

def render_highlighted_text(text: str, entities: List[Dict]) -> str:
    """Renders text with sensitive entities highlighted using HTML/CSS."""
    if not entities:
        return f'<div style="border: 1px solid #ccc; padding: 10px; border-radius: 5px; background-color: white; min-height: 50px;">{html.escape(text)}</div>'

    # Sort entities by start index to process them in order
    entities.sort(key=lambda x: x['start'])

    highlighted_parts = []
    last_end = 0

    for entity in entities:
        # Add text before the entity (escape HTML)
        highlighted_parts.append(html.escape(text[last_end:entity['start']]))

        # Add the highlighted entity
        entity_type = entity.get('entity_type', 'UNKNOWN')
        entity_text = html.escape(text[entity['start']:entity['end']])
        score = entity.get('score', 0.0)
        color = COLOR_PALETTE['entity_colors'].get(entity_type, COLOR_PALETTE['entity_colors']['DEFAULT'])

        tooltip_text = f"{entity_type} (Score: {score:.2f})"

        highlighted_parts.append(
            f'<span class="entity-tag" style="background-color: {color}20; border-color: {color}; color: {color};" title="{tooltip_text}">'
            f'{entity_text}'
            f'</span>'
        )

        last_end = entity['end']

    # Add any remaining text after the last entity (escape HTML)
    highlighted_parts.append(html.escape(text[last_end:]))

    # Join parts and wrap in a container div
    final_html = "".join(highlighted_parts)
    return f'<div style="border: 1px solid #ccc; padding: 10px; border-radius: 5px; background-color: white; line-height: 1.8;">{final_html}</div>'

def render_diff_view(original: str, protected: str) -> str:
    """Generate an HTML diff view comparing original and protected text."""
    import difflib
    
    # Generate diff
    d = difflib.Differ()
    diff = list(d.compare(original.splitlines(True), protected.splitlines(True)))
    
    # Convert diff to HTML with color coding
    html_lines = []
    html_lines.append('<div style="font-family: monospace; white-space: pre-wrap;">')
    
    for line in diff:
        if line.startswith('+'):
            # Added/Protected text in green
            html_lines.append(f'<span style="background-color: #e6ffe6">{line}</span>')
        elif line.startswith('-'):
            # Removed/Original text in red
            html_lines.append(f'<span style="background-color: #ffe6e6">{line}</span>')
        elif line.startswith('?'):
            # Skip the helper lines
            continue
        else:
            # Unchanged text
            html_lines.append(f'<span>{line}</span>')
    
    html_lines.append('</div>')
    return ''.join(html_lines)

# --- Main Application Class ---

class PrivacyApp:
    def __init__(self):
        """Initialize the Privacy Preservation Application."""
        try:
            self.config = config_handler.load_config()
            self.privacy_manager = PrivacyManager(self.config.get('privacy_settings', {})) # Use .get for safety
            self.sensitivity_analyzer = SensitivityAnalyzer()
        except Exception as e:
            st.error(f"Initialization Error: Failed to load components. {e}")
            st.stop()

        # Initialize session state variables if they don't exist
        # results holds all output from the last run
        if 'results' not in st.session_state:
            st.session_state.results = None
        # user_privacy_level holds the slider value
        if 'user_privacy_level' not in st.session_state:
            st.session_state.user_privacy_level = self.config.get('default_privacy_level', 3)
        # input_text holds the current text area content
        if 'input_text' not in st.session_state:
             st.session_state.input_text = ""
        # view_mode holds the selection for the results display
        if 'view_mode' not in st.session_state:
             st.session_state.view_mode = "Protected Text" # Options: Protected, Side-by-Side, Diff
        if 'error_message' not in st.session_state:
             st.session_state.error_message = None


    def run(self):
        """Run the Streamlit application."""
        st.set_page_config(
            page_title="Privacy Guardian AI",
            page_icon="🛡️", # Using a shield icon
            layout="wide"
        )
        inject_custom_css()

        self._render_header()
        self._render_sidebar()

        # --- Main Content Area ---
        self._render_input_section()

        # Display results ONLY if they exist in session state
        if st.session_state.results:
             st.markdown("---") # Add a visual separator
             self._render_analysis_section(st.session_state.results)
             st.markdown("---") # Add a visual separator
             self._render_results_section(st.session_state.results)
        elif st.session_state.error_message:
             st.error(st.session_state.error_message)

    def _render_header(self):
        """Renders the application header with logo and title."""
        # Use columns for layout (Reverted to 2 columns)
        col1, col2 = st.columns([1, 5])

        with col1:
            # Display the shield logo
            shield_logo_url = "https://img.icons8.com/plasticine/100/000000/security-checked.png"
            st.image(shield_logo_url, width=60)

        with col2:
            # Display the title vertically centered
            st.title("Privacy Guardian AI")

        # Add a horizontal line below the header
        st.markdown("<hr style='margin-top: 0; margin-bottom: 1.5rem;'>", unsafe_allow_html=True)

    def _render_sidebar(self):
        """Setup the sidebar with configuration options."""
        st.sidebar.header("⚙️ Settings")

        # User privacy level selection stored in session state
        st.session_state.user_privacy_level = st.sidebar.slider(
            "Your Privacy Preference",
            min_value=self.config.get('min_privacy_level', 1),
            max_value=self.config.get('max_privacy_level', 5),
            value=st.session_state.user_privacy_level, # Use session state value
            key="privacy_slider", # Explicit key
            help="Adjust your desired privacy level (1=Minimal, 5=Maximum). This influences the protection applied."
        )

        st.sidebar.info(f"Current Preference: Level {st.session_state.user_privacy_level}")

        with st.sidebar.expander("Advanced Settings"):
            st.caption(f"Model Type: `{self.config.get('model_type', 'N/A')}`")
            st.caption(f"Temperature: `{self.config.get('temperature', 'N/A')}`")
            st.caption(f"Max Tokens: `{self.config.get('max_tokens', 'N/A')}`")

        st.sidebar.header("ℹ️ How It Works")
        with st.sidebar.expander("Explanation"):
             st.markdown("""
             This tool processes your text:
             1.  **Sensitivity Analysis:** Identifies potential PII (names, emails, passwords, etc.) using Presidio Analyzer & custom rules. Calculates a sensitivity score.
             2.  **Adaptive Privacy:** Calculates an effective privacy level based on the text's sensitivity and *your* chosen preference level.
             3.  **Privacy Application:** Applies techniques like masking (`***`), replacement (`<PERSON>`), or redaction based on the effective level using Presidio Anonymizer.
             4.  **Results:** Shows the analysis, the protected text, and comparison views.
             """, unsafe_allow_html=True)

        st.sidebar.markdown("---")
        st.sidebar.caption("v1.0 | Built with Streamlit & Presidio")

    def _render_input_section(self):
        """Render the input section with text area and sample inputs."""
        st.header("📝 Input Text")
        st.markdown("Enter text below or load a sample to analyze and protect.")

        col1, col2 = st.columns([3, 1]) # Give more space to text area

        with col1:
            # Text area value controlled by session state
            input_text = st.text_area(
                "Enter or paste your text:",
                value=st.session_state.input_text,
                height=200,
                key="input_text_area", # Assign key for better state management
                label_visibility="collapsed"
            )
            # Update session state if text area is changed manually
            if input_text != st.session_state.input_text:
                 st.session_state.input_text = input_text
                 st.session_state.results = None # Clear old results if input changes
                 st.session_state.error_message = None

        with col2:
            st.markdown("**Load Samples:**")
            sample_options = {
                "Sample 1 (Low)": "The quick brown fox jumps over the lazy dog.",
                "Sample 2 (Med)": "My name is Jane Doe and I live in London.",
                "Sample 3 (High)": "Use email jane.doe@email.com or call 555-1234. My SSN is 987-654-3210. Password is mySecret123."
            }
            for name, text in sample_options.items():
                 if st.button(name, key=f"sample_{name}"):
                      st.session_state.input_text = text
                      st.session_state.results = None # Clear results when loading sample
                      st.session_state.error_message = None
                      st.rerun() # Rerun to update the text area immediately

        # Process button
        if st.button("Analyze and Protect Text", type="primary", use_container_width=True):
            if st.session_state.input_text:
                # Clear previous errors before processing
                st.session_state.error_message = None
                # Run processing logic
                self._process_input(st.session_state.input_text, st.session_state.user_privacy_level)
                # No explicit rerun needed here, state change triggers it
            else:
                st.warning("Please enter some text or load a sample first.")
                st.session_state.results = None # Clear results if no input

    def _process_input(self, input_text: str, user_privacy_level: int):
        """Process the input text: analyze sensitivity and apply privacy measures."""
        progress_text = "Processing text... Please wait."
        progress_bar = st.progress(0, text=progress_text)
        results_data = None
        # llm_output = None # REMOVED: Initialize LLM output variable
        try:
            # 1. Analyze Sensitivity
            progress_bar.progress(25, text="Analyzing sensitivity...")
            entities_for_display = self.sensitivity_analyzer.get_entities(input_text)
            raw_analyzer_results = self.sensitivity_analyzer.analyzer.analyze(text=input_text, language="en")
            sensitivity_score = self.sensitivity_analyzer.analyze(input_text)
            entity_breakdown = self.sensitivity_analyzer.get_sensitivity_breakdown(input_text)

            # 2. Calculate Adaptive Privacy
            progress_bar.progress(50, text="Calculating adaptive privacy level...")
            adjusted_privacy_level = self.privacy_manager.calculate_adaptive_privacy(
                user_privacy_level, sensitivity_score
            )

            # 3. Apply Privacy Measures
            progress_bar.progress(75, text="Applying privacy measures...")

            processed_text = self.privacy_manager.apply_privacy_measures(
                text=input_text,
                privacy_level=adjusted_privacy_level,
                analyzer_results=raw_analyzer_results # Pass results for more accurate protection
            )

            # REMOVED: Step 4 - Generate LLM Response using Protected Text
            # progress_bar.progress(85, text="Generating LLM response...")
            # try:
            #     model_loader = ModelLoader()
            #     gemini_model = model_loader.load_model(model_type=self.config.get('model_type', 'gemini-pro'))
            #     privacy_context = { ... }
            #     llm_output = model_loader.generate_response(...)
            #     print(f"DEBUG: LLM Output received: {llm_output[:100]}...")
            # except Exception as llm_error:
            #     st.warning(f"Could not generate LLM response: {llm_error}")
            #     print(f"ERROR generating LLM response: {llm_error}")
            #     llm_output = "[LLM generation failed]"

            # 4. Calculate Metrics (Reverted Step Number and Progress)
            progress_bar.progress(90, text="Calculating metrics...")
            metrics = self.privacy_manager.get_privacy_metrics(input_text, processed_text, raw_analyzer_results)

            # Store results for this run
            results_data = {
                'input_text': input_text,
                'processed_text': processed_text,
                # 'llm_output': llm_output, # REMOVED: Store the LLM output
                'entities': entities_for_display,
                'sensitivity_score': sensitivity_score,
                'user_privacy_level': user_privacy_level,
                'adjusted_privacy_level': adjusted_privacy_level,
                'metrics': metrics,
                'entity_breakdown': entity_breakdown
            }
            progress_bar.progress(100, text="Processing complete!")
            st.success("Text processed successfully!")

        except Exception as e:
            st.error(f"An error occurred during processing: {str(e)}")
            st.session_state.error_message = f"Processing Error: {str(e)}"
            results_data = None
            import traceback
            print(f"Error during processing: {traceback.format_exc()}")
        finally:
            progress_bar.empty()
            st.session_state.results = results_data

    def _render_analysis_section(self, results: Dict[str, Any]):
        """Render the sensitivity analysis section with highlighting."""
        st.header("📊 Sensitivity Analysis Results")

        # Display key metrics clearly at the top
        st.markdown("**Key Analysis Metrics:**")
        col1, col2, col3 = st.columns(3)
        col1.metric("Detected Sensitivity Score", f"{results['sensitivity_score']:.2f}",
                    help="Overall calculated sensitivity of the input text (0=Low, 1=High). Influences the protection strength.")
        col2.metric("Your Privacy Preference", f"Level {results['user_privacy_level']}",
                    help="The privacy level you selected in the sidebar settings.")
        col3.metric("Applied Privacy Level", f"{results['adjusted_privacy_level']:.1f} / 5",
                     help=f"The effective privacy level used for protection, calculated based on sensitivity ({results['sensitivity_score']:.2f}) and your preference (Level {results['user_privacy_level']}).")

        st.markdown("**Analyzed Text with Sensitive Data Highlights:**")
        st.markdown("Hover over the colored tags to see the detected entity type and confidence score.")
        # Pass entities directly to the rendering function
        highlighted_html = render_highlighted_text(results['input_text'], results['entities'])
        st.markdown(highlighted_html, unsafe_allow_html=True)

        with st.expander("Show Sensitivity Breakdown (Detected Entity Types)"):
             if results['entity_breakdown']:
                 # Use breakdown data directly for the chart
                 st.bar_chart(results['entity_breakdown'])
                 st.write(results['entity_breakdown'])
             else:
                 st.info("No specific sensitive entity types were detected by the analyzer.")

    def _render_results_section(self, results: Dict[str, Any]):
        """Render the protected text and comparison views."""
        st.header("🛡️ Protected Text & Comparison")

        # View Mode Selection
        view_options = ["Protected Text", "Side-by-Side", "Diff View"]
        st.session_state.view_mode = st.radio(
            "Select Results View Mode:",
            view_options,
            horizontal=True,
            key="view_mode_radio",
            index=view_options.index(st.session_state.view_mode)
        )

        # Show privacy level explanation
        level = round(results['adjusted_privacy_level'])
        level_explanations = {
            1: "🔒 Level 1 (Partial Masking): Last few characters are masked with asterisks",
            2: "🔒 Level 2 (Type Replacement): Sensitive data replaced with type indicators",
            3: "🔒 Level 3 (Hash): Sensitive data converted to hash values",
            4: "🔒 Level 4 (Full Masking): Complete masking with asterisks",
            5: "🔒 Level 5 (Redaction): Sensitive data completely redacted"
        }
        st.info(level_explanations.get(level, ""))

        # --- Display Protected Text / Comparisons ---
        if st.session_state.view_mode == "Protected Text":
            st.subheader("Protected Output Text")
            effectiveness = results['metrics'].get('effectiveness_percentage', 'N/A')
            st.success(f"Protection Effectiveness: {effectiveness}%")

            # Display protected text in a clear, formatted way
            st.markdown("**Protected Result:**")
            st.code(results['processed_text'], language="text")

        elif st.session_state.view_mode == "Side-by-Side":
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Original Input:**")
                st.code(results['input_text'], language="text")
            with col2:
                st.markdown("**Protected Output:**")
                st.code(results['processed_text'], language="text")

        elif st.session_state.view_mode == "Diff View":
            st.subheader("Difference View")
            st.markdown("Changes made to protect sensitive information:")
            diff_html = render_diff_view(results['input_text'], results['processed_text'])
            st.markdown(diff_html, unsafe_allow_html=True)

        # Show protection details (existing code)
        with st.expander("Protection Details & Metrics"):
            st.markdown("### Applied Protection Rules:")
            protection_details = {
                "Email Addresses": "Full protection applied",
                "Social Security Numbers": "Sensitive portions masked",
                "Phone Numbers": "Last digits protected",
                "Passwords": "Complete masking"
            }
            for item, detail in protection_details.items():
                st.markdown(f"- **{item}:** {detail}")

            st.markdown("### Protection Metrics:")
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Entities Found", results['metrics'].get('entities_found', 0))
                st.metric("Entities Protected", results['metrics'].get('entities_modified', 0))
            with col2:
                st.metric("Protection Level Applied", f"{results['adjusted_privacy_level']:.1f}/5")
                st.metric("Protection Effectiveness", f"{results['metrics'].get('effectiveness_percentage', 0)}%")

if __name__ == "__main__":
    try:
        app = PrivacyApp()
        app.run()
    except Exception as e:
        # Catch initialization errors specifically
        st.error(f"FATAL ERROR: Failed to initialize the application: {e}")
        import traceback
        st.text(f"Traceback:\n{traceback.format_exc()}")