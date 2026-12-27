# AMAN (أمان) — AI Support for Product Risk Assessment

AMAN is a Python desktop application with an Arabic interface for documenting product risk assessments and obtaining contextual reviews from a local AI assistant.

**Developed by Amr. M. Sadek, PhD.**

## Main features

- Structured assessment pages covering product information, hazards, exposed persons, injury scenarios, severity, likelihood, and risk evaluation.
- An Arabic AI assistant powered by Ollama.
- Review of the current assessment page, including suggestions for missing or inconsistent information.
- Attachment of product documents and images.
- A persistent reference library for retrieving relevant methodology excerpts during assessment reviews.
- Saving and reopening assessments using `.AMAN` files.

AI suggestions support the assessment process and require verification against product evidence, applicable standards, and professional judgment.

## Requirements

The current storage configuration targets Windows.

Required software:

- Python 3.10 or newer, with compatible package versions.
- Ollama installed and running locally.
- The Ollama model `qwen3:8b`.
- Sufficient computer resources to run the selected model.

Required Python packages:

- PyQt6
- ollama
- joblib
- pypdf
- python-docx
- IPython
- ipykernel
- JupyterLab

The Python `ollama` package is a client. Install the Ollama application separately.

## Application files

Keep these files in the same project folder:

| File | Purpose |
|---|---|
| `AMAN_MainWindow.ipynb` | Application startup notebook |
| `AMAN_MainWindow.ui` | Qt interface |
| `AISystem.py` | AI communication and assessment review |
| `ReadDocumentFiles.py` | Document reading and reference management |
| `SetAMANConfigurations.py` | Interface configuration and assessment saving/loading |

## Installation

1. Select **Code → Download ZIP** on the GitHub repository page.
2. Extract the archive.
3. Open a PowerShell terminal in the extracted project folder.
4. Run:

```powershell
# Create an isolated Python environment.
py -3 -m venv .venv

# Update the package installer.
.\.venv\Scripts\python.exe -m pip install --upgrade pip

# Install application and notebook dependencies.
.\.venv\Scripts\python.exe -m pip install PyQt6 ollama joblib pypdf python-docx ipython ipykernel jupyterlab

# Register the environment as a notebook kernel.
.\.venv\Scripts\python.exe -m ipykernel install --user --name aman --display-name "AMAN"
```

These commands use the environment directly; activation is not required.

## Set up Ollama

1. Download and install Ollama from:
   https://ollama.com/download/windows
2. Start the Ollama application.
3. Download the model by running:

```powershell
ollama pull qwen3:8b
```

The current AMAN configuration connects to:

```text
http://localhost:11434
```

and uses:

```text
qwen3:8b
```

Keep Ollama running while using AI assistance.

Model information:
https://ollama.com/library/qwen3:8b

## Start AMAN

From the extracted project folder, start JupyterLab:

```powershell
.\.venv\Scripts\python.exe -m jupyter lab
```

Then:

1. Open `AMAN_MainWindow.ipynb`.
2. Select the **AMAN** kernel.
3. Run the startup cell.
4. The application opens in a separate desktop window.

Alternatively, open the project folder in VS Code, open the notebook, select the **AMAN** kernel, and run the startup cell.

The notebook must run with the project folder as its working directory. Keep the notebook kernel running while using the application.

## Basic workflow

1. Enter the product information and attach supporting documents or an image.
2. Navigate through the assessment stages using the workflow tree.
3. Complete the available assessment fields.
4. Use the current-page review button to request an AI review.
5. Discuss questions with the assistant through the chat interface.
6. Review suggestions and update the assessment fields yourself.
7. Save the assessment as an `.AMAN` file.

The current-page review suggests improvements; it does not automatically change your assessment entries.

## Product documents

Supported formats:

- PDF with extractable text.
- Word `.docx`.
- UTF-8 plain-text `.txt`.

Document reviews use extracted text and may use shortened excerpts. Scanned PDFs may require OCR before they can provide useful text.

Product images can be attached, displayed, and saved. AI reviews currently use assessment fields and extracted document text.

## Reference library

Use the reference-library controls to add methodology documents and other relevant references.

AMAN retrieves matching passages for supported assessment stages. Adding a reference supplies context for reviews; it does not retrain the language model.

Reference documents are copied to:

```text
%LOCALAPPDATA%\AMAN\LearningSources
```

The library persists across application sessions and is maintained separately from individual assessment files.

## Saving assessments

`.AMAN` files store assessment field values, the attached product image, and attached product documents.

The current version also creates backup copies under:

```text
C:\AMAN\<assessment-name>\
```

Write access to this location is required.

Chat history is maintained during the current session and is not included in the saved assessment.

Only open `.AMAN` files from trusted sources because they use joblib serialization.

## Troubleshooting

- **Missing Python package:** Confirm that the notebook uses the AMAN kernel.
- **Interface file not found:** Start the notebook from the folder containing all five application files.
- **Ollama connection error:** Confirm that Ollama is running locally on port `11434`.
- **Model not found:** Run `ollama pull qwen3:8b`.
- **Slow AI responses:** Check available memory and the resources required by the model.
- **Unreadable document:** Check its format, text extraction, and encoding.
- **Permission denied during startup or saving:** Check write access to `C:\AMAN` and the local reference-library folder.

## License

Released under the GNU General Public License v3.0. See [LICENSE](LICENSE).

## Feedback

Report problems through the repository's Issues page:

https://github.com/AmrMSadek/AMAN/issues

Include reproduction steps, your Python version, and the complete error message.