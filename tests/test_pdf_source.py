import pathlib,unittest
ROOT=pathlib.Path(__file__).resolve().parents[1]
class PdfPublishingSourceChecks(unittest.TestCase):
    def test_pdf_source_and_website_entry(self):
        site=(ROOT/"docs"/"index.html").read_text(encoding="utf-8")
        self.assertIn('pdf/youtube-faceless-guide.pdf',site)
        self.assertIn('https://www.a6no1.cn/',site)
        self.assertIn('https://metaver.vip/',site)
        self.assertIn('AIPMAndy',site)
        self.assertTrue((ROOT/"scripts"/"build_pdf.py").is_file())
        self.assertTrue((ROOT/"scripts"/"check_pdf.py").is_file())
if __name__=="__main__":unittest.main()
