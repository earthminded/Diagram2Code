from PyQt6.QtWidgets import (QGraphicsView, QGraphicsScene, QGraphicsRectItem, QGraphicsTextItem, QInputDialog, QGraphicsItem, 
                             QDialog, QVBoxLayout, QHBoxLayout, QComboBox, QPushButton, QTableWidget, QTableWidgetItem, 
                             QTabWidget, QWidget, QLabel, QTextEdit, QLineEdit, QGraphicsLineItem, QGraphicsPixmapItem, QMessageBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap, QPen, QIcon

class MethodDocDialog(QDialog):
    """
    Окно многострочного редактирования документации метода
    """
    def __init__(self, methodName, currentDoc, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Документация метода: {methodName}")
        self.resize(450, 280)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Документация операции:"))

        self.docEdit = QTextEdit()
        self.docEdit.setPlainText(currentDoc)
        layout.addWidget(self.docEdit)

        btnLayout = QHBoxLayout()
        btnOk = QPushButton("Сохранить")
        btnCancel = QPushButton("Отмена")
        btnOk.clicked.connect(self.accept)
        btnCancel.clicked.connect(self.reject)
        btnLayout.addWidget(btnOk)
        btnLayout.addWidget(btnCancel)
        layout.addLayout(btnLayout)

    def getDocText(self):
        return self.docEdit.toPlainText()
    
class ClassEditorDialog(QDialog):
    """
    Окно редактирования класса
    """
    def __init__(self, model, currentNodeId, parent = None):
        super().__init__(parent)
        self.model = model
        self.currentNodeId = currentNodeId
        self.setWindowTitle("Редактор класса")
        self.resize(650, 500)
        mainLayout = QVBoxLayout(self)

        topLayout = QHBoxLayout()
        topLayout.addWidget(QLabel("Выбранный класс:"))
        self.classCombo = QComboBox()

        for nid, node in self.model.nodes.items():
            self.classCombo.addItem(f"[{node.nodeType}] {node.name}", nid)
            if nid == self.currentNodeId:
                self.classCombo.setCurrentIndex(self.classCombo.count() - 1)

        self.classCombo.currentIndexChanged.connect(self.onClassSwitched)
        topLayout.addWidget(self.classCombo)

        self.renameClassBtn = QPushButton()
        self.renameClassBtn.setIcon(QIcon("rename.png"))
        self.renameClassBtn.setFixedSize(26, 26)
        self.renameClassBtn.setToolTip("Переименовать класс")
        self.renameClassBtn.clicked.connect(self.openRenameClassDialog)
        topLayout.addWidget(self.renameClassBtn)
        
        mainLayout.addLayout(topLayout)

        self.tabs = QTabWidget()
        
        # Вкладка Атрибуты
        self.attrWidget = QWidget()
        attrLayout = QVBoxLayout(self.attrWidget)
        self.attrTable = QTableWidget(0, 3)
        self.attrTable.setHorizontalHeaderLabels(["Видимость", "Имя атрибута", "Тип данных"])
        attrLayout.addWidget(self.attrTable)
        
        attrBtnLayout = QHBoxLayout()
        btnAddAttr = QPushButton("Добавить атрибут")
        btnDelAttr = QPushButton("Удалить выбранный")
        btnAddAttr.clicked.connect(lambda: self.addRow(self.attrTable, isOp=False))
        btnDelAttr.clicked.connect(lambda: self.delRow(self.attrTable))
        attrBtnLayout.addWidget(btnAddAttr)
        attrBtnLayout.addWidget(btnDelAttr)
        attrLayout.addLayout(attrBtnLayout)
        self.tabs.addTab(self.attrWidget, "Атрибуты")

        # Вкладка Операции
        self.opWidget = QWidget()
        opLayout = QVBoxLayout(self.opWidget)
        self.opTable = QTableWidget(0, 5)
        self.opTable.setHorizontalHeaderLabels(["Видимость", "Имя метода", "Параметры ()", "Возвращаемый тип", "Документация"])
        opLayout.addWidget(self.opTable)
        
        opBtnLayout = QHBoxLayout()
        btnAddOp = QPushButton("Добавить операцию")
        btnDelOp = QPushButton("Удалить выбранную")
        btnAddOp.clicked.connect(lambda: self.addRow(self.opTable, isOp=True))
        btnDelOp.clicked.connect(lambda: self.delRow(self.opTable))
        opBtnLayout.addWidget(btnAddOp)
        opBtnLayout.addWidget(btnDelOp)
        opLayout.addLayout(opBtnLayout)
        self.tabs.addTab(self.opWidget, "Операции (Методы)")

        # Вкладка Документация
        self.docWidget = QWidget()
        docLayout = QVBoxLayout(self.docWidget)
        docLayout.addWidget(QLabel("Описание / Документация класса:"))
        self.docTextEdit = QTextEdit()
        docLayout.addWidget(self.docTextEdit)
        self.tabs.addTab(self.docWidget, "Документация")

        mainLayout.addWidget(self.tabs)

        # Панель типов
        typeLayout = QHBoxLayout()
        self.newTypeInput = QLineEdit()
        self.newTypeInput.setPlaceholderText("Новый тип (например, MyClass)")
        btnAddType = QPushButton("Добавить в коллекцию типов")
        btnAddType.clicked.connect(self.addNewGlobalType)
        typeLayout.addWidget(self.newTypeInput)
        typeLayout.addWidget(btnAddType)
        mainLayout.addLayout(typeLayout)

        # Кнопки сохранения
        bottomButtons = QHBoxLayout()
        btnSave = QPushButton("Сохранить изменения")
        btnCancel = QPushButton("Отмена")
        btnSave.clicked.connect(self.saveAndClose)
        btnCancel.clicked.connect(self.reject)
        bottomButtons.addWidget(btnSave)
        bottomButtons.addWidget(btnCancel)
        mainLayout.addLayout(bottomButtons)

        self.loadClassData(self.currentNodeId)

    def createDocButton(self, row, docText=""):
        btn = QPushButton("Добавить" if not docText.strip() else "Изменить")
        btn.setProperty("docText", docText)
        btn.clicked.connect(lambda checked=False, r=row, b=btn: self.openMethodDoc(r, b))
        return btn

    def openMethodDoc(self, row, btn):
        nameItem = self.opTable.item(row, 1)
        methodName = nameItem.text().strip() if nameItem and nameItem.text().strip() else f"method{row + 1}"
        currentDoc = btn.property("docText") or ""

        dialog = MethodDocDialog(methodName, currentDoc, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            newDoc = dialog.getDocText()
            btn.setProperty("docText", newDoc)
            btn.setText("Добавить" if not newDoc.strip() else "Изменить")

    def loadClassData(self, nodeId):
        node = self.model.nodes.get(nodeId)
        if not node: return
        
        self.attrTable.setRowCount(0)
        self.opTable.setRowCount(0)

        for attr in node.attributes:
            row = self.attrTable.rowCount()
            self.attrTable.insertRow(row)
            
            visCombo = QComboBox()
            visCombo.addItems(["+", "-", "#"])
            visCombo.setCurrentText(attr.get('vis', '-'))
            self.attrTable.setCellWidget(row, 0, visCombo)

            self.attrTable.setItem(row, 1, QTableWidgetItem(attr.get('name', '')))

            typeCombo = QComboBox()
            typeCombo.addItems(self.model.availableTypes)
            typeCombo.setCurrentText(attr.get('type', 'int'))
            self.attrTable.setCellWidget(row, 2, typeCombo)

        for op in node.operations:
            row = self.opTable.rowCount()
            self.opTable.insertRow(row)
            
            visCombo = QComboBox()
            visCombo.addItems(["+", "-", "#"])
            visCombo.setCurrentText(op.get('vis', '-'))
            self.opTable.setCellWidget(row, 0, visCombo)

            self.opTable.setItem(row, 1, QTableWidgetItem(op.get('name', '')))
            
            params = op.get('params', '()')
            if not params.startswith('('): 
                params = f"({params})"
            self.opTable.setItem(row, 2, QTableWidgetItem(params))

            typeCombo = QComboBox()
            typeCombo.addItems(self.model.availableTypes)
            typeCombo.setCurrentText(op.get('type', 'void'))
            self.opTable.setCellWidget(row, 3, typeCombo)

            opDoc = op.get('doc', '')
            self.opTable.setCellWidget(row, 4, self.createDocButton(row, opDoc))

        self.docTextEdit.setPlainText(node.documentation)

    def onClassSwitched(self, index):
        nodeId = self.classCombo.itemData(index)
        if nodeId is not None:
            self.currentNodeId = nodeId
            self.loadClassData(nodeId)

    def addRow(self, table, isOp):
        row = table.rowCount()
        table.insertRow(row)
        
        visCombo = QComboBox()
        visCombo.addItems(["+", "-", "#"])
        visCombo.setCurrentText("-")
        table.setCellWidget(row, 0, visCombo)

        defaultName = (
    self.model.getNextAttrName(self.currentNodeId)
    if not isOp
    else self.model.getNextOpName(self.currentNodeId)
)
        table.setItem(row, 1, QTableWidgetItem(defaultName))

        if isOp:
            table.setItem(row, 2, QTableWidgetItem("()"))
            typeCombo = QComboBox()
            typeCombo.addItems(self.model.availableTypes)
            table.setCellWidget(row, 3, typeCombo)
            table.setCellWidget(row, 4, self.createDocButton(row, ""))
        else:
            typeCombo = QComboBox()
            typeCombo.addItems(self.model.availableTypes)
            table.setCellWidget(row, 2, typeCombo)

    def delRow(self, table):
        currentRow = table.currentRow()
        if currentRow >= 0:
            table.removeRow(currentRow)

    def addNewGlobalType(self):
        newType = self.newTypeInput.text().strip()
        if newType:
            self.model.addTypeToCollection(newType)
            self.newTypeInput.clear()
            self.loadClassData(self.currentNodeId)
            QMessageBox.information(self, "Успех", f"Тип '{newType}' добавлен в глобальную коллекцию!")

    def openRenameClassDialog(self):
        node = self.model.nodes.get(self.currentNodeId)
        if not node:
            return

        newName, ok = QInputDialog.getText(self, "Переименование класса", "Новое имя класса:", text=node.name)
        newName = newName.strip()
        if ok and newName:
            self.model.renameNode(self.currentNodeId, newName)
            currentIdx = self.classCombo.currentIndex()
            if currentIdx >= 0:
                self.classCombo.setItemText(currentIdx, f"[{node.nodeType}] {newName}")

    def saveAndClose(self):
        attributes = []
        for r in range(self.attrTable.rowCount()):
            visCombo = self.attrTable.cellWidget(r, 0)
            vis = visCombo.currentText() if visCombo else "-"
            nameItem = self.attrTable.item(r, 1)
            name = nameItem.text().strip() if nameItem else "unnamed"
            typeCombo = self.attrTable.cellWidget(r, 2)
            typeVal = typeCombo.currentText() if typeCombo else "int"
            attributes.append({'vis': vis, 'name': name, 'type': typeVal})

        operations = []
        for r in range(self.opTable.rowCount()):
            visCombo = self.opTable.cellWidget(r, 0)
            vis = visCombo.currentText() if visCombo else "-"
            nameItem = self.opTable.item(r, 1)
            name = nameItem.text().strip() if nameItem else "unnamed"

            paramItem = self.opTable.item(r, 2)
            params = paramItem.text().strip() if paramItem else "()"
            if not params.startswith('('):
                params = f"({params})"

            typeCombo = self.opTable.cellWidget(r, 3)
            typeVal = typeCombo.currentText() if typeCombo else "void"

            docBtn = self.opTable.cellWidget(r, 4)
            opDoc = docBtn.property("docText") if docBtn is not None else ""

            operations.append({'vis': vis, 'name': name, 'params': params, 'type': typeVal, 'doc': opDoc})

        documentation = self.docTextEdit.toPlainText()
        self.model.updateClassData(self.currentNodeId, attributes, operations, documentation)
        self.accept()
        
class IconButton(QGraphicsPixmapItem):
    def __init__(self, pixmap_path, callback, parent=None):
        super().__init__(QPixmap(pixmap_path).scaled(12, 12, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation), parent)
        self.callback = callback
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.callback()
            event.accept()

class NodeRectItem(QGraphicsRectItem):
    """
    Графический элемент прямоугольника для отображения элемента диаграммы на сцене.
    Поддерживает выделение, перемещение и обработку двойного клика.
    """
    def __init__(self, nodeId, nodeType, name, x, y, callbacks):
        """
        Инициализирует прямоугольник элемента.

        Аргументы:
        renameCallback -- функция обратного вызова для отправки нового имени в модель.
        moveCallback -- функция обратного вызова для отправки новых координат в модель.
        """
        self.nodeWidth = 180.0
        super().__init__(0.0, 0.0, self.nodeWidth, 60.0) 
        self.nodeId = nodeId
        self.callbacks = callbacks 
        
        self.setPos(x, y)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.setFlag(QGraphicsItem.GraphicsItemFlag.ItemSendsGeometryChanges, True)

        self.nameItem = QGraphicsTextItem(name, self)
        self.nameItem.setPos(5.0, 5.0)

        self.addBtn = IconButton("plus.png", self.openEditor, self)
        self.addBtn.setPos(self.nodeWidth - 15, 5)
        self.addBtn.hide() 
        self.contentItems = []

    def hoverEnterEvent(self, event):
        self.addBtn.show()
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.addBtn.hide()
        super().hoverLeaveEvent(event)

    def itemChange(self, change, value):
        if change == QGraphicsItem.GraphicsItemChange.ItemPositionHasChanged:
            if hasattr(self, 'nodeId'):
                self.callbacks['move'](self.nodeId, value.x(), value.y())
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        self.openEditor()
        super().mouseDoubleClickEvent(event)

    def openEditor(self):
        """
        Открывает диалог для добавления атрибута или операции
        """
        view = self.scene().views()[0]
        dialog = ClassEditorDialog(self.callbacks['modelRef'], self.nodeId, view)
        dialog.exec()

    def updateVisualName(self, newName):
        """
        Обновляет текст внутри класса
        """
        self.nameItem.setPlainText(newName)

    def updateContent(self, attributes, operations):
        """
        Динамическая перерисовка внутри класса
        """
        for item in self.contentItems:
            self.scene().removeItem(item)
        self.contentItems.clear()

        currentY = 30.0 

        line1 = QGraphicsLineItem(0, currentY, self.nodeWidth, currentY, self)
        self.contentItems.append(line1)
        currentY += 5

        for attr in attributes:
            text = f"{attr['vis']} {attr['name']}: {attr['type']}"
            item = QGraphicsTextItem(text, self)
            item.setPos(5.0, currentY)
            self.contentItems.append(item)
            currentY += 18
        
        line2 = QGraphicsLineItem(0, currentY, self.nodeWidth, currentY, self)
        self.contentItems.append(line2)
        currentY += 5

        for op in operations:
            params = op.get('params', '()')
            text = f"{op['vis']} {op['name']}{params}: {op['type']}"
            item = QGraphicsTextItem(text, self)
            item.setPos(5.0, currentY)
            self.contentItems.append(item)
            currentY += 18

        newHeight = max(60, currentY + 10)
        self.setRect(0.0, 0.0, self.nodeWidth, float(newHeight))

class CanvasView(QGraphicsView):
    """
    Графическое поле для отображения сцены.
    Перехватывает нажатия ЛКМ по пустой области для создания новых элементов.
    """
    def __init__(self, parent=None):
        """
        Инициализирует графическое поле, устанавливает базовый тип создаваемого элемента по умолчанию.
        """
        super().__init__(parent)
        self.model = None
        new_scene = QGraphicsScene(self)
        self.setScene(new_scene)
        self.setSceneRect(0, 0, 1200, 900)
        self.currentNodeType = "Class" 
        self.isAddMode = False
        self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
        self.setMouseTracking(True)

    def setModel(self, model):
        """
        Связывает графическое поле и модель данных.
        """
        self.model = model

    def setAddMode(self, enabled):
        self.isAddMode = enabled
        if enabled:
            self.setDragMode(QGraphicsView.DragMode.NoDrag)
            self.setCursor(Qt.CursorShape.CrossCursor) 
        else:
            self.setDragMode(QGraphicsView.DragMode.RubberBandDrag)
            self.setCursor(Qt.CursorShape.ArrowCursor)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Delete and self.model:
            selected = self.scene().selectedItems()
            nodeIds = [item.nodeId for item in selected if isinstance(item, NodeRectItem)]
            if nodeIds:
                self.model.deleteNodes(nodeIds)
        super().keyPressEvent(event)        

    def mousePressEvent(self, event):
        """
        Обрабатывает нажатией левой кнопки мыши по холсту. 
        Если клик пришелся на пустое место, то запрашивает у модели создание нового элемента в вычисленных координатах сцены.
        """
        if self.model:
            click_pos = event.position().toPoint() if hasattr(event, 'position') else event.pos()
            itemAtClick = self.itemAt(click_pos)
            
            if self.isAddMode and itemAtClick is None and event.button() == Qt.MouseButton.LeftButton:
                scene_pos = self.mapToScene(click_pos)
                self.model.addNode(self.currentNodeType, scene_pos.x(), scene_pos.y())
                event.accept()
                return 
        super().mousePressEvent(event)