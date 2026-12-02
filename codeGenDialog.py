from PyQt6.QtWidgets import (QDialog, QListWidgetItem, QFileDialog, QMessageBox)
from PyQt6.QtCore import Qt
from ui_codegen_dialog import Ui_codeGenDialog
from codeGenerator import ClassSpec, BaseCodeGenerator


class CodeGenerationDialog(QDialog):
    def __init__(
        self,
        classSpecs: list[ClassSpec],
        generators: dict[str, BaseCodeGenerator],
        parent=None,
    ):
        super().__init__(parent)
        self.ui = Ui_codeGenDialog()
        self.ui.setupUi(self)

        self.classSpecs = classSpecs
        self.generators = generators

        self._populateLanguages()
        self._populateClasses()
        self._connectSignals()

    def _populateLanguages(self):
        self.ui.langCombo.clear()
        self.ui.langCombo.addItems(list(self.generators.keys()))

    def _populateClasses(self):
        self.ui.classListWidget.clear()
        for spec in self.classSpecs:
            item = QListWidgetItem(f"[{spec.nodeType}] {spec.name}")
            item.setData(Qt.ItemDataRole.UserRole, spec.nodeId)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            self.ui.classListWidget.addItem(item)

    def _connectSignals(self):
        self.ui.selectAllButton.clicked.connect(
            lambda: self._setAllCheckState(Qt.CheckState.Checked)
        )
        self.ui.clearSelectionButton.clicked.connect(
            lambda: self._setAllCheckState(Qt.CheckState.Unchecked)
        )
        self.ui.browseDirButton.clicked.connect(self.chooseDirectory)
        self.ui.generateButton.clicked.connect(self.runGeneration)
        self.ui.cancelButton.clicked.connect(self.reject)

    def _setAllCheckState(self, state: Qt.CheckState):
        for i in range(self.ui.classListWidget.count()):
            item = self.ui.classListWidget.item(i)
            item.setCheckState(state)

    def chooseDirectory(self):
        selectedDir = QFileDialog.getExistingDirectory(
            self, "Выберите папку для сохранения файлов"
        )
        if selectedDir:
            self.ui.dirInput.setText(selectedDir)

    def getSelectedSpecs(self) -> list[ClassSpec]:
        selectedIds = set()
        for i in range(self.ui.classListWidget.count()):
            item = self.ui.classListWidget.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                selectedIds.add(item.data(Qt.ItemDataRole.UserRole))
        return [spec for spec in self.classSpecs if spec.nodeId in selectedIds]

    def runGeneration(self):
        selectedSpecs = self.getSelectedSpecs()
        if not selectedSpecs:
            QMessageBox.warning(self, "Внимание", "Выберите хотя бы один класс.")
            return

        outputDir = self.ui.dirInput.text().strip()
        if not outputDir:
            QMessageBox.warning(self, "Внимание", "Укажите папку для сохранения файлов.")
            return

        selectedLang = self.ui.langCombo.currentText()
        generator = self.generators.get(selectedLang)

        try:
            createdFiles = generator.generateFiles(selectedSpecs, outputDir)
        except Exception as exc:
            QMessageBox.critical(self, "Ошибка генерации", str(exc))
            return

        fileNames = "\n".join(path.name for path in createdFiles)
        QMessageBox.information(
            self,
            "Готово",
            f"Сгенерировано файлов ({len(createdFiles)}) в:\n{outputDir}\n\n{fileNames}",
        )
        self.accept()