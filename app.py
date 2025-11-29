"""Streamlit UI for privacy-preserving text and document analysis."""

import streamlit as st
import os
import sys
from typing import Dict, Any, List
import pandas as pd

# Ensure project root and src are on sys.path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src_dir = os.path.join(project_root, 'src')

if src_dir not in sys.path:
    sys.path.insert(0, src_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import project modules
try:
    from sensitivity.sensitivity_analyzer import SensitivityAnalyzer
    from privacy.privacy_manager import PrivacyManager
    from privacy.controller import PrivacyController
    from privacy.config import get_privacy_config
    from privacy.phi_manager import PHIManager
    from documents.pdf_handler import PDFHandler
except ImportError as e:
    st.error(f"Error importing modules: {e}")
    st.stop()


# Set page config
st.set_page_config(
    page_title="Privacy-Preserving GenAI System",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 16px;
        font-weight: bold;
    }
    .metric-box {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource
def init_components():
    """Initialize analysis components."""
    return {
        'analyzer': SensitivityAnalyzer(),
        'privacy_manager': PrivacyManager(),
        'pdf_handler': PDFHandler(),
        'phi_manager': PHIManager()
    }


def display_text_analysis_tab():
    """Display text analysis UI."""
    st.header("📝 Text Analysis")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        user_input = st.text_area(
            "Enter text to analyze:",
            placeholder="Example: My name is John Doe, my SSN is 123-45-6789",
            height=200,
            key="text_input"
        )
    
    with col2:
        privacy_level_slider = st.slider("Privacy Level", 1, 5, 3, key="text_privacy")
    
    if st.button("Analyze & Protect", key="analyze_text_btn"):
        if not user_input.strip():
            st.warning("Please enter text to analyze.")
            return
        
        with st.spinner("Analyzing..."):
            try:
                components = init_components()
                analyzer = components['analyzer']
                privacy_manager = components['privacy_manager']
                
                # Map slider (1-5) to privacy level string
                privacy_level_map = {1: "low", 2: "low", 3: "medium", 4: "high", 5: "high"}
                privacy_pref = privacy_level_map[privacy_level_slider]
                
                # Get privacy config with .privacy_level attribute
                privacy_config = get_privacy_config("medium", privacy_pref)
                
                # Analyze for sensitivity score (0.0-1.0)
                sensitivity_score = analyzer.analyze_score(user_input)
                
                # Analyze for entities (returns list)
                entities = analyzer.analyze(user_input)
                
                # Display metrics
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Sensitivity Score", f"{sensitivity_score:.2%}")
                with col2:
                    st.metric("Entities Found", len(entities) if entities else 0)
                with col3:
                    st.metric("Privacy Level", privacy_config.privacy_level)
                
                # Apply privacy measures
                protected_text = privacy_manager.apply_privacy_measures(
                    text=user_input,
                    privacy_level=privacy_config.privacy_level,
                    analyzer_results=entities
                )
                
                # Display results in tabs
                tab1, tab2, tab3 = st.tabs(["Original", "Entities", "Protected"])
                
                with tab1:
                    st.text(user_input)
                
                with tab2:
                    if entities:
                        entity_data = [
                            {
                                "Entity Type": e.entity_type,
                                "Text": user_input[e.start:e.end] if hasattr(e, 'start') else e.text,
                                "Confidence": f"{e.score:.2%}" if hasattr(e, 'score') else "N/A"
                            }
                            for e in entities
                        ]
                        st.dataframe(pd.DataFrame(entity_data), width='stretch')
                    else:
                        st.info("No entities detected.")
                
                with tab3:
                    st.success("Protected Text:")
                    st.text(protected_text)
                
                # Save to history
                st.session_state.history.append({
                    "type": "text",
                    "original": user_input,
                    "protected": protected_text,
                    "entities": len(entities) if entities else 0
                })
                
                # Download button
                st.download_button(
                    "📥 Download Protected Text",
                    data=protected_text,
                    file_name="protected_text.txt",
                    key="download_text"
                )
                
            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.exception(e)


def display_document_tab():
    """Display document analysis UI."""
    st.header("📄 Document Analysis")
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        privacy_level_slider = st.slider("Privacy Level", 1, 5, 3, key="doc_privacy")
    
    uploaded_file = st.file_uploader("Upload PDF:", type=['pdf'], key="pdf_upload")
    
    if uploaded_file and st.button("Analyze Document", key="analyze_doc_btn"):
        with st.spinner("Processing PDF..."):
            try:
                components = init_components()
                analyzer = components['analyzer']
                privacy_manager = components['privacy_manager']
                pdf_handler = components['pdf_handler']
                
                # Map slider to privacy level string
                privacy_level_map = {1: "low", 2: "low", 3: "medium", 4: "high", 5: "high"}
                privacy_pref = privacy_level_map[privacy_level_slider]
                
                # Get privacy config
                privacy_config = get_privacy_config("medium", privacy_pref)
                
                # Extract PDF text
                pdf_result = pdf_handler.extract_text(uploaded_file)
                
                if not pdf_result.get('success'):
                    st.error(f"Error extracting PDF: {pdf_result.get('error')}")
                    return
                
                extracted_text = pdf_result.get('text', '')
                page_count = pdf_result.get('page_count', 'Unknown')
                
                if not extracted_text:
                    st.warning("No text extracted from PDF.")
                    return
                
                # Analyze for sensitivity score
                sensitivity_score = analyzer.analyze_score(extracted_text)
                
                # Analyze for entities
                entities = analyzer.analyze(extracted_text)
                
                # Display metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Pages", page_count)
                with col2:
                    st.metric("Sensitivity", f"{sensitivity_score:.2%}")
                with col3:
                    st.metric("Entities", len(entities) if entities else 0)
                with col4:
                    st.metric("Privacy Level", privacy_config.privacy_level)
                
                # Apply privacy measures
                protected_text = privacy_manager.apply_privacy_measures(
                    text=extracted_text,
                    privacy_level=privacy_config.privacy_level,
                    analyzer_results=entities
                )
                
                # Display results
                tab1, tab2, tab3 = st.tabs(["Extracted Text", "Entities", "Protected"])
                
                with tab1:
                    st.text(extracted_text[:1000] + "..." if len(extracted_text) > 1000 else extracted_text)
                
                with tab2:
                    if entities:
                        entity_data = [
                            {
                                "Entity Type": e.entity_type,
                                "Text": extracted_text[e.start:e.end] if hasattr(e, 'start') else e.text,
                                "Confidence": f"{e.score:.2%}" if hasattr(e, 'score') else "N/A"
                            }
                            for e in entities
                        ]
                        st.dataframe(pd.DataFrame(entity_data), width='stretch')
                    else:
                        st.info("No entities detected.")
                
                with tab3:
                    st.success("Protected Text:")
                    st.text(protected_text[:1000] + "..." if len(protected_text) > 1000 else protected_text)
                
                # Save to history
                st.session_state.history.append({
                    "type": "document",
                    "filename": uploaded_file.name,
                    "entities": len(entities) if entities else 0
                })
                
                # Download button
                st.download_button(
                    "📥 Download Protected Document",
                    data=protected_text,
                    file_name="protected_document.txt",
                    key="download_doc"
                )
                
            except Exception as e:
                st.error(f"Error processing document: {str(e)}")
                st.exception(e)




def display_about_tab():
    """Display about page."""
    st.header("ℹ️ About")
    
    st.markdown("""
    ## Privacy-Preserving GenAI System
    
    This application provides secure text and document analysis with automatic PII/PHI detection and anonymization.
    
    ### Features
    - **Text Analysis**: Detect and anonymize PII/PHI in text
    - **Document Processing**: Extract and protect text from PDF documents
    - **Privacy Control**: Adjustable privacy levels (1-5)
    - **Entity Detection**: Identifies sensitive information types
    
    ### Privacy Levels
    - **Level 1-2 (Low)**: Minimal protection
    - **Level 3 (Medium)**: Balanced protection
    - **Level 4-5 (High)**: Maximum protection
    
    ### Technology Stack
    - Presidio for entity detection
    - spaCy for NLP
    - EasyOCR for document processing
    - Streamlit for UI
    """)
    
    if "history" in st.session_state and st.session_state.history:
        st.subheader("📊 Analysis History")
        history_df = pd.DataFrame(st.session_state.history)
        st.dataframe(history_df, width='stretch')


def main():
    """Main app."""
    # Initialize session state
    if "history" not in st.session_state:
        st.session_state.history = []
    
    st.title("🔒 Privacy-Preserving GenAI System")
    
    # Sidebar
    with st.sidebar:
        st.header("Navigation")
        st.markdown("---")
        st.markdown("### Features")
        st.markdown("- ✅ Text Analysis & Protection")
        st.markdown("- ✅ Document Processing")
        st.markdown("- ✅ PII/PHI Detection")
    
    # Tabs
    tab1, tab2, tab3 = st.tabs(["📝 Text Analysis", "📄 Documents", "ℹ️ About"])
    
    with tab1:
        display_text_analysis_tab()
    
    with tab2:
        display_document_tab()
    
    with tab3:
        display_about_tab()


if __name__ == "__main__":
    main()
