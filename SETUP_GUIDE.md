## Privacy-Preserving GenAI System - Setup & Running Guide

### ✅ Project Completion Status

All features have been successfully implemented:
- ✅ Multi-modal analysis (text, documents, images)
- ✅ PHI (Protected Health Information) detection
- ✅ OCR (Optical Character Recognition) with EasyOCR
- ✅ Face detection and anonymization
- ✅ Image text redaction
- ✅ PDF document processing
- ✅ Batch processing
- ✅ Comprehensive Streamlit UI

---

## 📋 Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [Project Structure](#project-structure)
4. [Running the Project](#running-the-project)
5. [Features Overview](#features-overview)
6. [Testing Scenarios](#testing-scenarios)
7. [Troubleshooting](#troubleshooting)

---

## System Requirements

- **Operating System**: Windows 10/11, macOS, or Linux
- **Python**: 3.8 or higher
- **RAM**: 8GB minimum (16GB recommended)
- **Disk Space**: 2GB for dependencies
- **GPU**: Optional (CPU works fine, GPU speeds up OCR)

---

## Installation

### Step 1: Navigate to Project Directory

```powershell
cd c:\privacy_preserving_genai
```

### Step 2: Create Virtual Environment (Recommended)

```powershell
# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
.\venv\Scripts\Activate.ps1

# If above fails, try:
.\venv\Scripts\activate
```

**For Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```powershell
pip install -r requirements.txt
```

**⚠️ Important Notes:**
- The first installation may take 5-10 minutes due to large dependencies (PyTorch, EasyOCR)
- If you have GPU support (CUDA), PyTorch will automatically use GPU acceleration
- Some packages like `spacy` may require downloading language models after installation

### Step 4: Download Spacy Language Model

```powershell
python -m spacy download en_core_web_lg
```

### Step 5: Verify Installation

```powershell
python -c "import streamlit; import presidio_analyzer; import easyocr; print('✅ All packages installed successfully')"
```

---

## Project Structure

```
privacy_preserving_genai/
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── privacy/
│   │   ├── __init__.py
│   │   ├── privacy_manager.py (existing)
│   │   ├── config.py (existing)
│   │   ├── controller.py (existing)
│   │   └── phi_manager.py (NEW - PHI detection)
│   ├── sensitivity/
│   │   ├── __init__.py
│   │   ├── detector.py (existing)
│   │   └── sensitivity_analyzer.py (UPDATED - with PHI)
│   ├── models/
│   │   ├── __init__.py
│   │   └── model_handler.py (existing)
│   ├── images/ (NEW)
│   │   ├── __init__.py
│   │   ├── ocr_processor.py (OCR using EasyOCR)
│   │   ├── face_detector.py (Face detection & blurring)
│   │   └── image_anonymizer.py (Comprehensive image anonymization)
│   ├── documents/ (NEW)
│   │   ├── __init__.py
│   │   └── pdf_handler.py (PDF processing & OCR)
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── app.py (COMPLETELY REWRITTEN - Multi-modal UI)
│   │   ├── app_backup.py (Old version - for reference)
│   │   └── requirements.txt (existing)
│   └── utils/
│       ├── __init__.py
│       └── config_handler.py (existing)
├── temp_uploads/ (NEW - temporary file storage)
├── requirements.txt (UPDATED - new dependencies)
├── README.md
└── SETUP_GUIDE.md (this file)
```

---

## Running the Project

### Quick Start (Recommended)

```powershell
# 1. Navigate to project
cd c:\privacy_preserving_genai

# 2. Activate virtual environment
.\venv\Scripts\Activate.ps1

# 3. Run Streamlit app
streamlit run src/ui/app.py
```

### The app will open in your browser at:
```
http://localhost:8501
```

---

## Features Overview

### 1. **📝 Text Analysis Tab**
- Input any text for sensitivity analysis
- Real-time PII & PHI entity detection
- Configurable privacy levels (1-5)
- Side-by-side original vs. protected text comparison
- Download protected text

**Example Input:**
```
My name is John Doe, SSN: 123-45-6789, working at ABC Hospital.
Doctor assigned: Dr. Jane Smith. Diagnosis: Type 2 Diabetes.
MRN: 654321. Insurance ID: INS-987654
```

### 2. **📄 Medical Document Tab**
- Upload PDF files
- Automatic OCR text extraction
- Page-by-page analysis
- Entity detection in documents
- Download protected documents

**Supported Formats:** PDF

### 3. **🖼️ Image Analysis Tab**
Four sub-tabs:
- **OCR**: Extract text from images using EasyOCR
- **Faces**: Detect and blur faces in images
- **Anonymize**: Full image anonymization (blur faces + redact text)
- **Full Analysis**: Complete sensitivity analysis

**Supported Formats:** JPG, JPEG, PNG, TIFF, BMP

### 4. **📦 Batch Processing Tab**
- Upload multiple text files
- Process all files in batch
- Generate CSV report
- Download results

### 5. **ℹ️ About Tab**
- System information
- Feature descriptions
- Privacy levels explanation
- Technology stack

---

## Testing Scenarios

### Test 1: Basic Text Analysis
1. Go to **Text Analysis** tab
2. Paste this text:
   ```
   Patient: John Doe
   Date of Birth: 01/15/1980
   Social Security: 123-45-6789
   Diagnosis: Hypertension
   ```
3. Set Privacy Level to 4
4. Click "Analyze & Protect"
5. Verify entities are detected and protected

**Expected Output:**
- Should detect: PERSON, DATE_TIME, US_SSN
- Protected text should show: `<PERSON>`, `<DATE_TIME>`, `<US_SSN>`

### Test 2: Medical Document (PDF)
1. Go to **Documents** tab
2. Create a sample PDF with:
   ```
   Patient Name: Jane Smith
   MRN: 654321
   Diagnosis: Type 2 Diabetes
   Medication: Metformin 500mg
   Insurance: XYZ Health, Policy: POL-123456
   ```
3. Upload the PDF
4. Click "Process All Files"
5. Review detected entities and protected content

### Test 3: Image OCR
1. Go to **Images** tab
2. Upload an image with text (screenshot or scan)
3. Click "Analyze & Protect" on the OCR tab
4. Verify text extraction accuracy
5. Review confidence scores

### Test 4: Face Detection
1. Go to **Images** tab
2. Upload an image with faces
3. Click "Blur Faces" button
4. Verify faces are blurred
5. Download anonymized image

### Test 5: Batch Processing
1. Go to **Batch Processing** tab
2. Upload 3-5 text files
3. Set Privacy Level to 3
4. Click "Process All"
5. Review results and download CSV

---

## Troubleshooting

### Issue: "ModuleNotFoundError" when running

**Solution:**
```powershell
# Make sure virtual environment is activated
.\venv\Scripts\Activate.ps1

# Check Python path
python -c "import sys; print(sys.path)"

# Reinstall requirements
pip install -r requirements.txt --force-reinstall
```

### Issue: Streamlit not found

**Solution:**
```powershell
# Install streamlit directly
pip install streamlit>=1.31.0

# Run again
streamlit run src/ui/app.py
```

### Issue: spaCy model not found

**Solution:**
```powershell
python -m spacy download en_core_web_lg
```

### Issue: EasyOCR very slow on first run

**Explanation:** EasyOCR downloads models (~130MB) on first use
**Solution:** Wait for initial download to complete (5-10 minutes)

### Issue: Face detection not working

**Solution:**
```powershell
# Reinstall opencv
pip install opencv-python --force-reinstall
pip install opencv-contrib-python --force-reinstall
```

### Issue: PDF processing errors

**Solution:**
```powershell
# Reinstall pdf2image
pip install pdf2image --force-reinstall

# On Windows, you may also need poppler
# Download from: https://github.com/oschwartz10612/poppler-windows/releases/
```

### Issue: Out of memory during OCR

**Solution:**
- Close other applications
- Process smaller images
- Reduce image resolution before upload

### Issue: Port 8501 already in use

**Solution:**
```powershell
# Use different port
streamlit run src/ui/app.py --server.port 8502
```

---

## Key Features Implemented

### ✅ PHI Detection
- Medical Record Numbers (MRN)
- Patient IDs
- Doctor names
- Hospital/Clinic names
- Diagnoses
- Medications
- Prescription information
- Lab results
- Insurance IDs
- Blood types
- Visit dates

### ✅ Privacy Transformations
- Masking: Replace with `<ENTITY_TYPE>`
- Hashing: Hash sensitive values
- Replacement: Use fake data
- Redaction: Remove completely
- Encryption: Encrypt values

### ✅ Image Processing
- OCR (Optical Character Recognition)
- Face detection (Haar Cascades)
- Face blurring
- Face pixelation
- Text redaction
- Image anonymization

### ✅ Document Processing
- PDF text extraction
- Page-by-page analysis
- Multi-language support (English default)
- Confidence scoring
- Batch processing

---

## Performance Tips

1. **GPU Acceleration**: If you have CUDA-capable GPU, PyTorch will use it automatically
2. **Large PDFs**: Split into smaller sections for faster processing
3. **Image Processing**: Use 300-1000px width for optimal speed
4. **First OCR Run**: Initial run downloads models (~130MB), allow time for completion

---

## Important Security Notes

⚠️ **Privacy and Security Warnings:**

1. **Local Processing**: All processing happens on your machine (no cloud uploads)
2. **Temporary Files**: Remove files from `temp_uploads/` manually if needed
3. **Sensitive Data**: Do not share processed data unless anonymization is verified
4. **Testing**: Always test with non-sensitive data first
5. **Compliance**: Ensure usage complies with GDPR, HIPAA, and other regulations

---

## Next Steps for Production Use

1. **Security Audit**: Have security team review code
2. **Encryption**: Add encryption for data at rest
3. **Authentication**: Add user authentication/authorization
4. **Logging**: Implement comprehensive audit logging
5. **Testing**: Conduct penetration testing
6. **Deployment**: Use secure deployment platform (Docker, Kubernetes, etc.)

---

## Files to Prepare for Teacher Presentation

📦 **Complete Project Package:**
```
privacy_preserving_genai/
├── src/ (all source code)
├── requirements.txt
├── SETUP_GUIDE.md (this file)
├── Sample_Test_Data/ (optional)
│   ├── sample_text.txt
│   ├── sample_document.pdf
│   └── sample_image.png
└── README.md
```

**Files to Highlight:**
1. `src/privacy/phi_manager.py` - PHI detection
2. `src/images/ocr_processor.py` - OCR processing
3. `src/images/face_detector.py` - Face anonymization
4. `src/ui/app.py` - Multi-modal UI
5. `requirements.txt` - Dependencies

---

## Support & Questions

If you encounter issues:
1. Check the **Troubleshooting** section above
2. Review error messages carefully
3. Verify Python version (`python --version`)
4. Check virtual environment is activated
5. Ensure all dependencies are installed (`pip list | findstr streamlit`)

---

## Summary

Your privacy-preserving GenAI system is now **complete and ready to use**! 

### To Run:
```powershell
cd c:\privacy_preserving_genai
.\venv\Scripts\Activate.ps1
streamlit run src/ui/app.py
```

### Browser:
```
http://localhost:8501
```

### Key Features:
✅ Text, Document, and Image Analysis
✅ PHI & PII Detection
✅ Multi-level Privacy Protection
✅ OCR with Face Anonymization
✅ Batch Processing
✅ User-Friendly Streamlit UI

Good luck with your presentation! 🎉
