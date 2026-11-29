"""Small fictional documents used to bring up corpus tooling."""

from pathlib import Path

OUT = Path.cwd() / ".delta" / "corpus" / "seed"
FIXTURES = {
    "en": {"font": "Noto Sans", "title": "Technical process fixture",
           "body": "The system preserves the order of text, tables, diagrams, and source graphics.",
           "caption": "Reference equation:", "table": ["PDF input", "OCR stage", "Editable DOCX"],
           "formula": "x + y = z", "language": "en"},
    "ru": {"font": "Noto Sans", "title": "Технический документ для проверки",
           "body": "Система сохраняет порядок текста, таблиц, схем и исходной графики.",
           "caption": "Эталонная формула:", "table": ["Вход PDF", "Распознавание", "Редактируемый DOCX"],
           "formula": "x + y = z", "language": "ru"},
    "zh-cn": {"font": "Noto Sans CJK SC", "title": "技术文档测试样例",
              "body": "系统保留文本、表格、示意图和原始图形的顺序。", "caption": "参考公式：",
              "table": ["PDF 输入", "识别阶段", "可编辑 DOCX"], "formula": "x + y = z", "language": "zh-Hans"},
    "zh-tw": {"font": "Noto Sans CJK TC", "title": "技術文件測試樣例",
              "body": "系統保留文字、表格、示意圖和原始圖形的順序。", "caption": "參考公式：",
              "table": ["PDF 輸入", "辨識階段", "可編輯 DOCX"], "formula": "x + y = z", "language": "zh-Hant"},
}


MULTIPAGE_DOCUMENTS = {
    "multilingual-handbook": {
        "evaluation_split": "pilot",
        "pages": [
            {**FIXTURES["en"], "title": "PDF Workflow — Page 1: Inputs",
             "body": "This page records the source document, detected text layer, and page dimensions before conversion.",
             "caption": "Control relation:"},
            {**FIXTURES["ru"], "title": "Рабочий процесс PDF — Страница 2: Компоновка",
             "body": "Порядок блоков и исходная геометрия фиксируются перед восстановлением документа.",
             "caption": "Контрольная зависимость:"},
            {**FIXTURES["zh-cn"], "title": "PDF 工作流程 — 第三页：图形与文本",
             "body": "转换前记录源文档、文本层和页面尺寸，并保留图形的位置。", "caption": "控制关系："},
            {**FIXTURES["zh-tw"], "title": "PDF 工作流程 — 第四頁：輸出驗收",
             "body": "轉換前記錄來源文件、文字層與頁面尺寸，並保留圖形的位置。", "caption": "控制關係："},
        ],
    },
    "engineering-report": {
        "evaluation_split": "holdout",
        "pages": [
            {**FIXTURES["en"], "title": "Engineering Report — Page 1: Measurements",
             "body": "Measured values are grouped by instrument and retain their source coordinates.",
             "caption": "Measurement relation:"},
            {**FIXTURES["en"], "title": "Engineering Report — Page 2: Alignment",
             "body": "Blocks follow the recorded reading order. Diagram and table coordinates are checked against the PDF page.",
             "caption": "Alignment relation:",
             "table": ["Source blocks", "OCR stage", "DOCX layout"]},
            {**FIXTURES["en"], "title": "Engineering Report — Page 3: Release Approval",
             "body": "The report retains its source graphic and records approval with a synthetic raster signature.",
             "caption": "Release relation:", "signature": True},
        ],
    },
}
