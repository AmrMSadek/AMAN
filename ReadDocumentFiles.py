
from pathlib import Path  # Handle document paths
from PyQt6 import QtWidgets, QtCore, QtGui  # Import Qt interface components
from io import BytesIO
from pypdf import PdfReader  # Extract selectable text from PDF files
from docx import Document  # Read modern Word documents
from docx.text.paragraph import Paragraph  # Identify Word paragraphs
from docx.table import Table  # Identify Word tables
from tempfile import NamedTemporaryFile, TemporaryDirectory
import os
from shutil import copy2
import re

def open_product_document(window, item):
    source = item.data(QtCore.Qt.ItemDataRole.UserRole)
    try:
        if isinstance(source, bytes):
            suffix = Path(item.text()).suffix  # Keep .pdf, .docx, etc.
            with NamedTemporaryFile(dir=window.DocumentTempFolder.name, suffix=suffix, delete=False) as temp_file:
                temp_file.write(source)
                file_path = Path(temp_file.name)
            # The file is closed before the viewer opens it, which matters on Windows.
        elif source and Path(source).is_file():
            file_path = Path(source).resolve()  # Open a newly attached source file
        else:
            QtWidgets.QMessageBox.warning(window, "تعذر فتح الوثيقة", "لم يتم العثور على ملف الوثيقة.")
            return

        if not QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(file_path))):
            QtWidgets.QMessageBox.warning(window, "تعذر فتح الوثيقة", f"تعذر فتح: {item.text()}")
    except (OSError, ValueError) as error:
        QtWidgets.QMessageBox.warning(window, "تعذر فتح الوثيقة", str(error))


def read_product_document(file_path):  # Extract document text and report extraction limitations
    path = Path(file_path)  # Convert the filename to a path object
    parts, notes = [], []  # Store extracted content and reading notes
    if path.suffix.lower() == ".pdf":  # Read a PDF document
        reader = PdfReader(str(path))  # Open the PDF
        if reader.is_encrypted: raise ValueError("يرجى إرفاق نسخة PDF غير محمية بكلمة مرور.")  # Reject password-protected PDFs
        for page_number, page in enumerate(reader.pages, start=1):  # Process each page
            text = (page.extract_text() or "").strip()  # Extract the page's selectable text
            if text: parts.append(f"[صفحة {page_number}]\n{text}")  # Preserve page references
            else: notes.append(f"الصفحة {page_number}: لا يوجد نص مستخرج؛ قد تكون فارغة أو تحتاج إلى OCR.")  # Flag pages without readable text
    elif path.suffix.lower() == ".docx":  # Read a Word document
        document = Document(str(path))  # Open the document
        for block in document.iter_inner_content():  # Read body paragraphs and tables in order
            if isinstance(block, Paragraph) and block.text.strip(): parts.append(block.text.strip())  # Extract paragraph text
            elif isinstance(block, Table):  # Extract table contents
                for row in block.rows:  # Process each table row
                    cells = [cell.text.strip() for cell in row.cells]  # Obtain the cell text
                    if any(cells): parts.append(" | ".join(cells))  # Preserve the row as readable text
        notes.append("تم استخراج نص المتن والجداول؛ الصور والعناصر الرسومية لم تُقرأ.")  # Describe the extraction scope
    elif path.suffix.lower() == ".txt":  # Read a plain-text document
        raw = path.read_bytes()  # Read the original file bytes
        encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"  # Support UTF-16 with BOM and UTF-8
        parts.append(raw.decode(encoding).strip())  # Decode the text without silently replacing characters
    else: raise ValueError("صيغة الملف غير مدعومة.")  # Reject unsupported document formats
    return "\n\n".join(parts).strip(), notes  # Return the extracted content and notes


def add_product_documents(MainWindow):  # Attach one or more product documents
    files, _ = QtWidgets.QFileDialog.getOpenFileNames(MainWindow, "اختيار وثائق المنتج", "", "Documents (*.pdf *.docx *.txt)")  # Select multiple files
    for file in files:  # Process each selected document
        key = str(Path(file).resolve())  # Use its full path as the attachment identifier
        if key in MainWindow.ProductDocuments: continue  # Avoid attaching the same path twice
        try:
            text, notes = read_product_document(key)  # Extract the document contents
            MainWindow.ProductDocuments[key] = {"name": Path(key).name, "path": key, "text": text, "notes": notes}  # Store the attachment and extracted text
            status = "نص مستخرج" if text else "لا يوجد نص مستخرج"  # Display whether readable text was obtained
            item = QtWidgets.QListWidgetItem(f"{Path(key).name} — {status}")  # Create the attachment-list entry
            item.setData(QtCore.Qt.ItemDataRole.UserRole, key)  # Associate the entry with its stored document
            item.setToolTip(key + "\n" + "\n".join(notes))  # Show the path and reading notes when hovered
            MainWindow.ProductDocumentsList.addItem(item)  # Display the attachment
            if not text:  # Warn when the attachment contains no extracted text
                message = QtWidgets.QMessageBox(MainWindow)  # Create a separately styled dialog
                message.setWindowTitle("قراءة الوثيقة")  # Set the dialog title
                message.setIcon(QtWidgets.QMessageBox.Icon.Warning)  # Display the warning icon
                message.setTextFormat(QtCore.Qt.TextFormat.PlainText)  # Display the message as plain text
                message.setText(f"تم إرفاق الملف:\n{Path(key).name}\n\nلم يتم استخراج نص قابل للقراءة. قد يحتاج الملف إلى التعرف الضوئي على الحروف (OCR).")  # Explain the extraction result
                message.setStandardButtons(QtWidgets.QMessageBox.StandardButton.Ok)  # Add a confirmation button
                message.button(QtWidgets.QMessageBox.StandardButton.Ok).setText("حسنًا")  # Label the button
                message.setStyleSheet("QMessageBox { background-color: white; } QLabel { color: #202020; background-color: transparent; font-size: 10pt; } QPushButton { color: #202020; background-color: #eeeeee; border: 1px solid #888888; padding: 5px 18px; font-size: 10pt; }")  # Ensure readable text and button colors
                message.exec()  # Show the warning
        except Exception as error:  # Handle document-reading failures
            import traceback  # Obtain the complete error details
            details = traceback.format_exc()  # Capture the traceback
            print(details)  # Display the actual error in your notebook or terminal
            message = QtWidgets.QMessageBox(MainWindow)  # Create a separately styled error dialog
            message.setWindowTitle("تعذر إرفاق الوثيقة")  # Set the dialog title
            message.setIcon(QtWidgets.QMessageBox.Icon.Warning)  # Display the warning icon
            message.setTextFormat(QtCore.Qt.TextFormat.PlainText)  # Display the error as plain text
            message.setText(f"{Path(key).name}\n\n{type(error).__name__}: {error}")  # Show the filename and actual error
            message.setDetailedText(details)  # Make the full traceback available
            message.setStandardButtons(QtWidgets.QMessageBox.StandardButton.Ok)  # Add a confirmation button
            message.button(QtWidgets.QMessageBox.StandardButton.Ok).setText("حسنًا")  # Label the confirmation button
            message.setStyleSheet("QMessageBox { background-color: white; } QLabel, QTextEdit { color: #202020; background-color: white; font-size: 10pt; } QPushButton { color: #202020; background-color: #eeeeee; border: 1px solid #888888; padding: 5px 18px; font-size: 10pt; }")  # Ensure readable dialog colors
            message.exec()  # Display the error


def remove_product_documents(MainWindow):  # Remove selected attachments from this assessment
    for item in MainWindow.ProductDocumentsList.selectedItems():  # Obtain the selected list entries
        key = item.data(QtCore.Qt.ItemDataRole.UserRole)  # Retrieve the attachment identifier
        MainWindow.ProductDocuments.pop(key, None)  # Remove its stored text and metadata
        MainWindow.ProductDocumentsList.takeItem(MainWindow.ProductDocumentsList.row(item))  # Remove the displayed entry without deleting the original file


def product_document_context(window, list_widget = None, max_chars_per_document = 3000):
    if list_widget is None: list_widget = window.ProductDocumentsList  # Use product documents by default
    sections = []  # Keep your existing extraction loop below
    for i in range(list_widget.count()):
        item = list_widget.item(i)
        name = item.text().removesuffix(" — نص مستخرج").strip()
        suffix = Path(name).suffix.lower()  # Returns ".pdf"
        source = item.data(QtCore.Qt.ItemDataRole.UserRole)
        try:
            if not source:
                raise ValueError("لا توجد بيانات مرفقة")
            content = source if isinstance(source, bytes) else Path(source).read_bytes()
            suffix = Path(name).suffix.lower()
            if suffix == ".pdf":
                reader = PdfReader(BytesIO(content))
                pages = []
                for n, page in enumerate(reader.pages, 1):
                    page_text = (page.extract_text() or "").strip()
                    if page_text:
                        pages.append(f"[صفحة {n}] {page_text}")
                text = "\n".join(pages)
            elif suffix == ".docx":
                document = Document(BytesIO(content))
                paragraphs = [p.text for p in document.paragraphs]
                rows = [" | ".join(cell.text for cell in row.cells) for table in document.tables for row in table.rows]
                text = "\n".join(paragraphs + rows)
            elif suffix == ".txt":
                text = content.decode("utf-8-sig")
            else:
                raise ValueError("صيغة الملف غير مدعومة")
            if not text.strip():
                raise ValueError("تعذر استخراج النص؛ قد تتطلب الوثيقة التعرف الضوئي على الحروف (OCR)")
            excerpt = text if max_chars_per_document is None else text[:max_chars_per_document]  # Allow full text for local search
            if max_chars_per_document is not None and len(text) > max_chars_per_document:  # Mark a shortened excerpt
                excerpt += "\n[تم اقتطاع النص؛ لم تُراجع الوثيقة كاملة]"
            sections.append(f"الوثيقة: {name}\n{excerpt}")
        except Exception as error:
            sections.append(f"الوثيقة: {name}\n[تعذرت قراءتها: {error}]")
    return "\n\n".join(sections)




LEARNING_FOLDER = Path(os.environ["LOCALAPPDATA"]) / "AMAN" / "LearningSources"
REFERENCE_EXTENSIONS = {".pdf", ".docx", ".txt"}

def load_learning_sources(window):  # Rebuild the list from the permanent folder
    LEARNING_FOLDER.mkdir(parents=True, exist_ok=True)
    documents = window.LearningSourcesList
    documents.clear()
    for path in sorted(LEARNING_FOLDER.iterdir()):
        if not path.is_file() or path.suffix.lower() not in REFERENCE_EXTENSIONS: continue
        item = QtWidgets.QListWidgetItem(path.name)
        item.setData(QtCore.Qt.ItemDataRole.UserRole, str(path))  # Store the path to AMAN's copy
        documents.addItem(item)

def add_learning_sources(window):  # Copy selected references into AMAN's folder
    files, _ = QtWidgets.QFileDialog.getOpenFileNames(window, "إضافة مصادر التعلّم", "", "Documents (*.pdf *.docx *.txt)")
    if not files: return
    LEARNING_FOLDER.mkdir(parents=True, exist_ok=True)
    for file in files:
        source = Path(file)
        destination = LEARNING_FOLDER / source.name
        if destination.exists():  # Preserve the existing reference instead of overwriting it
            QtWidgets.QMessageBox.information(window, "مصادر التعلّم", f"يوجد ملف بهذا الاسم بالفعل: {source.name}")
            continue
        try:
            copy2(source, destination)
        except OSError as error:
            QtWidgets.QMessageBox.warning(window, "تعذر نسخ المرجع", str(error))
    load_learning_sources(window)

def remove_learning_source(window):
    selected = window.LearningSourcesList.selectedItems()  # Use the selected reference
    if not selected: return
    item = selected[0]
    source = item.data(QtCore.Qt.ItemDataRole.UserRole)  # Path to AMAN's copy
    if not source: return
    path = Path(source).resolve()
    if path.parent != LEARNING_FOLDER.resolve() or not path.is_file():
        QtWidgets.QMessageBox.warning(window, "مصادر التعلّم", "لم يُعثر على المرجع في مجلد أمان.")
        return
    archive = LEARNING_FOLDER / "Archived"
    destination = archive / path.name
    try:
        archive.mkdir(exist_ok=True)
        if destination.exists():
            QtWidgets.QMessageBox.warning(window, "مصادر التعلّم", "يوجد مرجع مؤرشف بالاسم نفسه.")
            return
        path.rename(destination)  # Move AMAN's copy without deleting the original
    except OSError as error:
        QtWidgets.QMessageBox.warning(window, "تعذرت إزالة المرجع", str(error))
        return
    load_learning_sources(window)  # Refresh the list after the move



def learning_source_context(window, keywords, max_passages=3):
    context = product_document_context(window, window.LearningSourcesList, max_chars_per_document=None)
    terms = {term.casefold().strip() for term in keywords if term.strip()}
    matches = []
    for section in re.split(r"(?m)^الوثيقة: ", context):
        name, _, text = section.partition("\n")  # Separate the filename from its text
        if not text.strip() or text.lstrip().startswith("[تعذرت قراءتها:"): continue
        parts = re.split(r"\[صفحة (\d+)\]\s*", text)
        pages = list(zip(parts[1::2], parts[2::2])) if len(parts) > 1 else [(None, text)]
        for page_number, page_text in pages:
            words = page_text.split()
            for start in range(0, len(words), 120):
                passage = " ".join(words[start:start + 150])  # Overlap adjacent passages
                score = sum(term in passage.casefold() for term in terms)
                if not score: continue
                citation = f"{name}، صفحة {page_number}" if page_number else name
                matches.append((score, f"المرجع: {citation}\n{passage}"))
    matches.sort(key=lambda match: match[0], reverse=True)
    return "\n\n".join(passage for _, passage in matches[:max_passages])