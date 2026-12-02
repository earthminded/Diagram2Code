from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path

@dataclass
class AttributeSpec:
    vis: str
    name: str
    attrType: str

@dataclass
class OperationSpec:
    vis: str
    name: str
    params: str = "()"
    returnType: str = "void"
    doc: str = ""

@dataclass
class ClassSpec:
    nodeId: int
    nodeType: str
    name: str
    documentation: str = ""
    attributes: list[AttributeSpec] = field(default_factory=list)
    operations: list[OperationSpec] = field(default_factory=list)

class BaseCodeGenerator(ABC):
    """
    шаблонизатор для генерации года
    """
    languageName: str = ""

    @abstractmethod
    def renderClass(self, classSpec: ClassSpec) -> str:
        """
        Формирует исходный код одного класса через f-строки
        """

    def generateFiles(self, classSpecs: list[ClassSpec], outputDir: str | Path) -> list[Path]:
        """
        Сохраняет каждый класс в отдельный файл и возвращает пути файлов
        """
        targetDir = Path(outputDir)
        targetDir.mkdir(parents=True, exist_ok=True)
        createdFiles: list[Path] = []

        for spec in classSpecs:
            filePath = targetDir / f"{spec.name}.py"
            content = self.renderClass(spec)
            filePath.write_text(content, encoding="utf-8")
            createdFiles.append(filePath)

        return createdFiles


class PythonTemplateGenerator(BaseCodeGenerator):
    """
    Генератор кода на Python
    """

    languageName: str = "Python"

    def formatDocstring(self, docText: str, indent: str) -> str:
        cleaned = docText.strip()
        if not cleaned:
            return ""
        lines = cleaned.splitlines()
        formattedLines = "\n".join(f"{indent}{line}" for line in lines)
        return f'{indent}"""\n{formattedLines}\n{indent}"""\n'

    def formatParams(self, rawParams: str) -> str:
        text = (rawParams or "()").strip()
        if text.startswith("(") and text.endswith(")"):
            inner = text[1:-1].strip()
        else:
            inner = text.strip("()")

        if not inner:
            return "self"
        if inner.startswith("self"):
            return inner
        return f"self, {inner}"

    def renderInit(self, attributes: list[AttributeSpec]) -> str:
        if not attributes:
            return ""

        lines = ["    def __init__(self):"]
        for attr in attributes:
            prefix = "_" if attr.vis in ("-", "#") else ""
            fieldName = f"{prefix}{attr.name}"
            lines.append(f"        self.{fieldName}: {attr.attrType} # vis: {attr.vis}")
        return "\n".join(lines) + "\n\n"

    def renderMethod(self, op: OperationSpec) -> str:
        prefix = "_" if op.vis in ("-", "#") else ""
        methodName = f"{prefix}{op.name}"
        paramsStr = self.formatParams(op.params)
        returnHint = "" if not op.returnType or op.returnType == "void" else f" -> {op.returnType}"
        docBlock = self.formatDocstring(op.doc, "        ")

        if docBlock:
            return (
                f"    def {methodName}({paramsStr}){returnHint}:\n"
                f"{docBlock}"
                f"        pass\n"
            )
        return (
            f"    def {methodName}({paramsStr}){returnHint}:\n"
            f"        pass\n"
        )

    def renderClass(self, classSpec: ClassSpec) -> str:
        classDoc = self.formatDocstring(classSpec.documentation, "    ")
        initBlock = self.renderInit(classSpec.attributes)

        methodsBlocks = [self.renderMethod(op) for op in classSpec.operations]
        methodsCode = "\n".join(methodsBlocks)

        bodyParts = []
        if classDoc:
            bodyParts.append(classDoc.rstrip("\n"))
        if initBlock:
            bodyParts.append(initBlock.rstrip("\n"))
        if methodsCode:
            bodyParts.append(methodsCode.rstrip("\n"))

        if not bodyParts:
            bodyCode = "    pass\n"
        else:
            bodyCode = "\n\n".join(bodyParts) + "\n"

        return f"class {classSpec.name}:\n{bodyCode}"


def createGeneratorRegistry() -> dict[str, BaseCodeGenerator]:
    pythonGen = PythonTemplateGenerator()
    return {
        pythonGen.languageName: pythonGen,
    }