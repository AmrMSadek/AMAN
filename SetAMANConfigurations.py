
from PyQt6 import QtWidgets, QtCore, QtGui
import joblib
from pathlib import Path
from shutil import copy2
from tempfile import NamedTemporaryFile, TemporaryDirectory

from ReadDocumentFiles import open_product_document, add_learning_sources, remove_learning_source, load_learning_sources



def get_current_page_info(window):
    page = window.AssessmentPages.currentWidget()
    data = {"AssessmentStage": page.objectName()}
    saved_data = {"AssessmentStage": page.objectName()}
    labels = {}
    for field in page.findChildren(QtWidgets.QLabel):
        labels[field.objectName()] = field.text()
    for field in page.findChildren(QtWidgets.QComboBox):
        if field.objectName() + "_label" not in labels: continue
        filedName = labels[field.objectName() + "_label"]
        data[filedName] = field.currentText()
        saved_data[field.objectName()] = field.currentText()
        
    for field in page.findChildren(QtWidgets.QLineEdit):
        if field.objectName() + "_label" not in labels: continue
        fieldName = labels[field.objectName() + "_label"]
        data[fieldName] = field.text()
        saved_data[field.objectName()] = field.text()
        
    return saved_data, data


def get_page_info(window):
    saved_data = {"pages": {}}
    data = {"pages":{}}
    # Collecting the pages
    pages = []
    for i in range(window.AssessmentPages.count()):
        page = window.AssessmentPages.widget(i)
        pages.append(page.objectName())

    for page_name in pages:
        saved_data["pages"][page_name] = {}
        data["pages"][page_name] = {}

    for i in range(window.AssessmentPages.count()):
        page = window.AssessmentPages.widget(i); page_name = page.objectName()
        labels = {}
        for field in page.findChildren(QtWidgets.QLabel):
            labels[field.objectName()] = field.text()
            
        for field in page.findChildren(QtWidgets.QComboBox):
            saved_data["pages"][page_name][field.objectName()] = field.currentText();
            if field.objectName() + "_label" not in labels: continue 
            field_name =  field.objectName() + "_label"; 
            arabic_label = labels[field_name]; 
            data["pages"][page_name][arabic_label] = field.currentText(); 
            
        for field in page.findChildren(QtWidgets.QLineEdit):
            saved_data["pages"][page_name][field.objectName()] = field.text()
            if field.objectName() + "_label" not in labels: continue
            field_name =  field.objectName() + "_label"
            arabic_label = labels[field_name]
            data["pages"][page_name][arabic_label] = field.text()


    
    return saved_data, data

            
def set_app_configurations(window):
    from AISystem import AMANAssistant
    window.AppName.setStyleSheet(""" QLabel {background-color: #18394A;} """)
    window.MainTitle.setStyleSheet(""" QLabel {background-color: transparent;}""")
    window.OllamaStatus.setStyleSheet(""" QLabel {background-color: transparent;}""")
    
    for field in window.findChildren(QtWidgets.QLineEdit):  # Find all Line Edit widgets
        field.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)  # Set right-to-left layout
        field.setAlignment(QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignAbsolute | QtCore.Qt.AlignmentFlag.AlignVCenter)  # Force right alignment alignment
    window.Assistant = AMANAssistant(window, model="qwen3:8b")
    question = "عرف من انت"
    window.Assistant.send_question(question, "التعريف بنظام أمان الذكي", button=window.ReviewData)

    tree = window.WorkflowTree
    tree.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
    iterator = QtWidgets.QTreeWidgetItemIterator(tree)
    while iterator.value():
        item = iterator.value()
        item.setTextAlignment(0,QtCore.Qt.AlignmentFlag.AlignRight | QtCore.Qt.AlignmentFlag.AlignAbsolute |QtCore.Qt.AlignmentFlag.AlignVCenter)
        iterator += 1

    tree.setIconSize(QtCore.QSize(26,26))
    for i in range(tree.topLevelItemCount()):
        item = tree.topLevelItem(i)
        item.setIcon(0, create_stage_icon(i+1, "#587483"))
    tree.itemClicked.connect(lambda item, column: change_workflow_page(window, item, column))
    window.AssessmentPages.setCurrentWidget(window.ProductInfo)
    tree.setCurrentItem(tree.topLevelItem(0))
    configure_input_fields(window)

    # Create back_up folders
    backup_folder = Path(r"C:\AMAN")
    backup_folder.mkdir(parents=True, exist_ok=True)

    # Setting document list properties:
    window.DocumentTempFolder = TemporaryDirectory(prefix="AMAN_documents_", ignore_cleanup_errors=True)
    window.ProductDocumentsList.itemDoubleClicked.connect(lambda item: open_product_document(window, item))

    # Add these two lines inside set_app_configurations(window):
    load_learning_sources(window)
    window.AddRAG.clicked.connect(lambda checked=False: add_learning_sources(window))
    window.RemoveRAG.clicked.connect(lambda checked=False: remove_learning_source(window))


def configure_ai_assistance(window):
    window.AIResponse.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)
    window.AIResponse.setAlighment(QtCore.Qt.AlignmentFlag.AlignRight)


def add_product_image(window):
    file,_ = QtWidgets.QFileDialog.getOpenFileName(window, "اختيار صورة المنتج", "", "Images(*.png *.jpg *.jpeg *.bmp *.tif *.tiff)")
    if not file: return
    pixmap = QtGui.QPixmap(file)
    if pixmap.isNull(): return
    pixmap = pixmap.scaled(window.ProductImage.size(), QtCore.Qt.AspectRatioMode.KeepAspectRatio, QtCore.Qt.TransformationMode.SmoothTransformation)  # Resize without distortion
    window.ProductImage.setPixmap(pixmap)
    window.ProductImagePath = Path(file)


def remove_product_image(window):
    window.ProductImage.clear()
    window.ProductImage.setText("لم يتم اضافة صورة")


def save_file_as(window):
    
    file_path, selected_filter = QtWidgets.QFileDialog.getSaveFileName(window, "حفظ الملف بأسم", "", "AMAN file (*.AMAN)")
    if not file_path: return  # Exit if the user cancels
    if not file_path.lower().endswith(".aman"): file_path += ".AMAN"  # Ensure the extensio
    save_file_path(window, file_path)


def save_file(window):
    file_path = window.FileName.text()
    if not file_path or not file_path.lower().endswith(".aman"): window.SaveFileAs.click(); return
    else: save_file_path(window, file_path)


def save_file_path(window, file_path):
    original_file_path = Path(file_path)
    saved_data, data = get_page_info(window)

    # Saving image:
    product_image = window.ProductImage.pixmap()
    if product_image is not None and not product_image.isNull():
        buffer = QtCore.QBuffer()
        buffer.open(QtCore.QIODevice.OpenModeFlag.WriteOnly)
        if product_image.save(buffer,"PNG"):
            saved_data["product_image"] = bytes(buffer.data())  # Store the PNG bytes
        buffer.close()

    # Saving documents
    saved_data["product_documents"] = []
    for i in range(window.ProductDocumentsList.count()):
        item = window.ProductDocumentsList.item(i)
        source = item.data(QtCore.Qt.ItemDataRole.UserRole)
        print("Attachment:", item.text(), "| Source type:", type(source).__name__, flush=True)
        if not isinstance(source, bytes):
            print("Source:", repr(source), flush=True)
        if isinstance(source, bytes):
            content = source  # Document restored from the .AMAN file
        elif source and Path(source).is_file():
            content = Path(source).read_bytes()  # Newly attached document
        else:
            QtWidgets.QMessageBox.warning(window, "تعذر حفظ الوثيقة", f"يرجى إعادة إرفاق الوثيقة: {item.text()}")
            return
        saved_data["product_documents"].append({"name": item.text(), "content": content})

    joblib.dump(saved_data, file_path)

    # Back-up file
    
    new_folder = Path(r"C:\AMAN") / original_file_path.stem
    if not new_folder.is_dir():
        new_folder.mkdir(parents=True, exist_ok=True)
    
    new_file_path = Path(new_folder) / original_file_path.name
    copy2(original_file_path, new_file_path)    

    window.FileName.setText(file_path)
    msg = QtWidgets.QMessageBox(window)  # Create a message box
    msg.setWindowTitle("حفظ الملف")  # Set the window title
    msg.setText("تم حفظ الملف بنجاح")  # Set the displayed message
    msg.setIcon(QtWidgets.QMessageBox.Icon.Information)  # Display the information icon
    msg.setLayoutDirection(QtCore.Qt.LayoutDirection.RightToLeft)  # Set Arabic layout direction
    msg.setStyleSheet("QMessageBox {background-color: #FFFFFF;} QLabel {color: #18394A; background-color: transparent; font: 11pt 'Segoe UI';} QPushButton {background-color: #087F83; color: white; border: none; border-radius: 5px; padding: 7px; min-width: 80px;} QPushButton:hover {background-color: #21696E;}")  # Apply AMAN colors
    msg.setStandardButtons(QtWidgets.QMessageBox.StandardButton.Ok)  # Add the OK button
    msg.button(QtWidgets.QMessageBox.StandardButton.Ok).setText("موافق")  # Translate the button
    msg.exec()  # Display the message box


def load_file(window):
    window.ProductDocumentsList.clear(); window.ProductImage.clear()
    file_path, selected_filter = QtWidgets.QFileDialog.getOpenFileName(window, "تحميل ملف منتج", "", "AMAN file (*.AMAN)")
    
    if not file_path: return
    D= joblib.load(file_path)
    # load page info for both QComboBox and QLineEdit
    for i in range(window.AssessmentPages.count()):
        page = window.AssessmentPages.widget(i)
        page_name = page.objectName()
        page_saved_info = D["pages"][page_name]
        for field in page.findChildren(QtWidgets.QComboBox):
            field_name = field.objectName()
            field_value = page_saved_info[field_name]
            field.setCurrentText(field_value)
        for field in page.findChildren(QtWidgets.QLineEdit):
            field_name = field.objectName()
            field_value = page_saved_info[field_name]
            field.setText(field_value)

    image_bytes = D.get("product_image")
    pixmap = QtGui.QPixmap()
    if image_bytes and pixmap.loadFromData(image_bytes):
        window.ProductImage.setPixmap(pixmap)
    else:
        window.ProductImage.setText("لم يتم إضافة صورة")

    for document in D.get("product_documents", []):
        item = QtWidgets.QListWidgetItem(document["name"])
        item.setData(QtCore.Qt.ItemDataRole.UserRole, document["content"])
        window.ProductDocumentsList.addItem(item)

    window.FileName.setText(file_path)






def create_stage_icon(text, bg_color, text_color="white"):
    size = 26
    pixmap = QtGui.QPixmap(size, size)
    pixmap.fill(QtCore.Qt.GlobalColor.transparent)
    painter = QtGui.QPainter(pixmap)
    painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)
    # Draw circle
    painter.setPen(QtCore.Qt.PenStyle.NoPen)
    painter.setBrush(QtGui.QColor(bg_color))
    painter.drawEllipse(1, 1, size - 2, size - 2)
    # Draw number or check mark
    font = QtGui.QFont("Segoe UI", 10)
    font.setBold(True)
    painter.setFont(font)
    painter.setPen(QtGui.QColor(text_color))
    painter.drawText(pixmap.rect(),QtCore.Qt.AlignmentFlag.AlignCenter,str(text))
    painter.end()
    return QtGui.QIcon(pixmap)


def set_stage_status(window, stage_number, status="pending"):
    tree = window.WorkflowTree
    item = tree.topLevelItem(stage_number - 1)
    if item is None: return
    if status == "completed":
        icon = create_stage_icon("✓", "#42B68F")
    elif status == "incomplete":
        icon = create_stage_icon("✕", "#D9534F")
    elif status == "active":
        icon = create_stage_icon("!", "#C8F8F3", "#087F83")
    else:
        icon = create_stage_icon(stage_number, "#587483")
    item.setIcon(0, icon)


def change_workflow_page(window, item, column):
    pages = ["ProductInfo","Hazards","ExposedPersons","Scenarios","Severity","Likelihood","Riskevaluation","Confidence","Report","Effectiveness"]
    index = window.WorkflowTree.indexOfTopLevelItem(item)
    page_name = pages[index]
    selected_page = getattr(window, page_name, None)
    window.AssessmentPages.setCurrentWidget(selected_page)


def update_field_color(field):  # Update the background color of the input field
    if isinstance(field, QtWidgets.QComboBox):  # Check whether the field is a Combo Box
        text = field.currentText().strip()  # Obtain the selected text
    else:  # The field is a Line Edit
        text = field.text().strip()  # Obtain the entered text
    color = "#E3E3E3" if text in ["", "غير محدد"] else "#E0F2E9"  # Determine the background color
    palette = field.palette()  # Obtain the existing color palette
    palette.setColor(QtGui.QPalette.ColorRole.Base, QtGui.QColor(color))  # Set the Line Edit background
    palette.setColor(QtGui.QPalette.ColorRole.Button, QtGui.QColor(color))  # Set the Combo Box background
    field.setPalette(palette)  # Apply the updated palette
    field_type = "QComboBox" if isinstance(field, QtWidgets.QComboBox) else "QLineEdit"  # Determine the widget class
    field.setStyleSheet(f"{field_type} {{background-color: {color}; color: #18394A; border: 1px solid #ACBEC8; border-radius: 5px; padding: 5px;}} QComboBox QAbstractItemView {{background-color: #E3E3E3; color: #18394A; selection-background-color: #9A9A9A; selection-color: #FFFFFF;}}")  # Apply the stylesheet


def configure_input_fields(window):  # Configure ProductInfo input fields
    for combo in window.ProductInfo.findChildren(QtWidgets.QComboBox):  # Find all Combo Boxes
        combo.currentTextChanged.connect(lambda text, c=combo: update_field_color(c))  # Detect selection changes
        update_field_color(combo)  # Apply the initial color
    for field in window.ProductInfo.findChildren(QtWidgets.QLineEdit):  # Find all Line Edit widgets
        field.textChanged.connect(lambda text, f=field: update_field_color(f))  # Detect text changes
        update_field_color(field)  # Apply the initial color
