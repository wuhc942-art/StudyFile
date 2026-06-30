import tempfile
import unittest
from pathlib import Path

from material_learning.document_indexer import classify_document, scan_documents


class DocumentIndexerTest(unittest.TestCase):
    def test_classify_document_detects_report_types(self):
        self.assertEqual(classify_document("OKT-PI8025 MSDS 中英文.pdf")["document_type"], "MSDS")
        self.assertEqual(classify_document("PI补强 TSCA 报告 2026.05.30.pdf")["document_type"], "TSCA")
        self.assertEqual(classify_document("IATF 16949 2016 中文.pdf")["document_type"], "IATF")

    def test_scan_documents_indexes_supported_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "OKT-PI8025 MSDS 中英文.pdf").write_bytes(b"pdf")
            (root / "Thumbs.db").write_bytes(b"ignore")

            docs = scan_documents(root)

            self.assertEqual(len(docs), 1)
            self.assertEqual(docs[0]["document_type"], "MSDS")
            self.assertEqual(docs[0]["status"], "ready")

    def test_scan_documents_reports_archive_as_needs_extraction(self):
        with tempfile.TemporaryDirectory() as tmp:
            archive = Path(tmp) / "AriFile.rar"
            archive.write_bytes(b"rar")

            docs = scan_documents(archive)

            self.assertEqual(len(docs), 1)
            self.assertEqual(docs[0]["document_type"], "ARCHIVE")
            self.assertEqual(docs[0]["status"], "needs_extraction")


if __name__ == "__main__":
    unittest.main()
