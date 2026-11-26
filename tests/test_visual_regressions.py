import contextlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]

def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    with patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
        spec.loader.exec_module(module)
    return module

class VisualRegressionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def run_tool(self, name, *args):
        return subprocess.run([sys.executable, str(ROOT/'tools'/name), *map(str,args)], capture_output=True, text=True, encoding='utf-8')
    def make_pdf(self, name, rects):
        image = io.BytesIO()
        Image.new('RGB', (200, 100), 'blue').save(image, format='PNG')
        pdf = self.path / name
        with pymupdf.open() as document:
            page = document.new_page(width=600, height=800)
            for rect in rects:
                page.insert_image(rect, stream=image.getvalue())
            document.save(pdf)
        return pdf
    def test_fig_qa_rejects_top_clipping(self):
        pdf = self.make_pdf('top.pdf', [pymupdf.Rect(100,-10,300,90)])
        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 1)
        self.assertEqual(result.returncode, 1, result.stdout+result.stderr)
    def test_fig_qa_rejects_bottom_clipping(self):
        pdf = self.make_pdf('bottom.pdf', [pymupdf.Rect(100,720,300,820)])
        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 1)
        self.assertEqual(result.returncode, 1, result.stdout+result.stderr)
    def test_fig_qa_reports_two_images_and_unknown_font(self):
        pdf = self.make_pdf('valid.pdf', [pymupdf.Rect(100,100,300,200),pymupdf.Rect(100,300,300,400)])
        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 2)
        self.assertEqual(result.returncode,2,result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report["status"], "needs_review")
        self.assertEqual(len(report["needs_review"]), 2)
        self.assertEqual(len(report['figures']),2)
        self.assertEqual(len(report['notes']),2)
    def test_fig_qa_raster_with_extractable_label_still_needs_review(self):
        pdf = self.make_pdf('mixed.pdf', [pymupdf.Rect(100,100,300,200)])
        with pymupdf.open(pdf) as document:
            document[0].insert_text((110,130), 'Readable overlay', fontsize=10)
            document.saveIncr()
        result = self.run_tool('fig_qa.py', pdf, '--check')
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(report['figures'][0]['min_font_pt'], 10)
        self.assertTrue(report['figures'][0]['has_raster'])
        self.assertTrue(report['needs_review'])
    def test_fig_qa_readable_vector_passes_without_manual_typography(self):
        with pymupdf.open() as source:
            page = source.new_page(width=200, height=100)
            page.insert_text((20,50), 'Readable vector', fontsize=10)
            pdf = self.path / 'readable-vector.pdf'
            with pymupdf.open() as document:
                page = document.new_page(width=600, height=800)
                page.show_pdf_page(pymupdf.Rect(100,100,300,200), source, 0)
                document.save(pdf)
        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 1)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'passed')
    def test_fig_qa_missing_figure_fails(self):
        pdf = self.make_pdf('missing.pdf', [pymupdf.Rect(100,100,300,200)])
        self.assertEqual(self.run_tool('fig_qa.py',pdf,'--check','--expect-figures',2).returncode,1)
    def test_vector_figure_tiny_font_fails(self):
        source=pymupdf.open(); srcpage=source.new_page(width=200,height=100)
        srcpage.draw_rect(pymupdf.Rect(1,1,199,99),color=(0,0,1))
        srcpage.insert_text((20,50),'tiny evidence label',fontsize=6)
        pdf=self.path/'vector.pdf'
        with pymupdf.open() as document:
            page=document.new_page(width=600,height=800)
            page.show_pdf_page(pymupdf.Rect(100,100,300,200),source,0)
            document.save(pdf)
        source.close()
        result=self.run_tool('fig_qa.py',pdf,'--check','--expect-figures',1)
        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
        self.assertTrue(any('min font' in failure for failure in json.loads(result.stdout)['fails']))
    def test_contact_sheets_include_late_pages(self):
        qa=load('fig_qa')
        qa.write_contact_sheets([Image.new('RGB',(20,20),'blue') for _ in range(7)],self.path)
        self.assertTrue((self.path/'pages_01-06.png').exists())
        self.assertTrue((self.path/'pages_07-07.png').exists())
    def test_prose_real_negative_results_are_review_candidates_not_failures(self):
        paragraph = (
            'We evaluated the same frozen protocol across three model sizes and two data regimes. '
            'Each comparison used the registered seeds and retained every failed attempt in the denominator. '
            'The observed effect was present in the high resource condition at all measured scales. '
            'The effect does not transfer to low-resource settings.'
        )
        manuscript = self.path / 'negative-results.tex'
        manuscript.write_text('\n\n'.join([paragraph] * 3), encoding='utf-8')
        result = self.run_tool('prose_scan.py', manuscript, '--check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('3 of 3', result.stdout)
        self.assertIn('review', result.stdout.lower())
    def test_prose_potential_disclaimer_remains_visible_for_review(self):
        manuscript = self.path / 'disclaimer.tex'
        manuscript.write_text('This observation does not imply a universal guarantee.', encoding='utf-8')
        result = self.run_tool('prose_scan.py', manuscript, '--check')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('This observation', result.stdout)
        self.assertIn('review', result.stdout.lower())
    def test_fig_qa_wide_image_is_detected_and_default_margin_fails(self):
        pdf = self.make_pdf('wide.pdf', [pymupdf.Rect(10,100,590,390)])
        result = self.run_tool('fig_qa.py', pdf, '--check')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(len(json.loads(result.stdout)['figures']), 1)
    def test_fig_qa_margin_is_configurable_without_ignoring_image(self):
        pdf = self.make_pdf('narrow-margin.pdf', [pymupdf.Rect(10,100,590,390)])
        result = self.run_tool('fig_qa.py', pdf, '--check', '--margin-pt', 10, '--expect-figures', 1)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['fails'], [])
        self.assertEqual(len(json.loads(result.stdout)['figures']), 1)
    def test_fig_qa_zero_margin_still_rejects_real_clipping(self):
        pdf = self.make_pdf('outside-page.pdf', [pymupdf.Rect(-10,100,590,400)])
        result = self.run_tool('fig_qa.py', pdf, '--check', '--margin-pt', 0)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(len(report['figures']), 1)
        self.assertTrue(any('outside' in fail for fail in report['fails']))
    def test_fig_qa_rejects_invalid_margin(self):
        for margin in ['nan', 'inf', '-1']:
            result = self.run_tool('fig_qa.py', 'unused.pdf', '--margin-pt', margin)
            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
            self.assertIn('finite and nonnegative', result.stderr)
    def test_fig_qa_wide_vector_is_detected(self):
        with pymupdf.open() as source:
            srcpage = source.new_page(width=580, height=200)
            srcpage.draw_rect(pymupdf.Rect(1,1,579,199), color=(0,0,1))
            srcpage.insert_text((20,50), 'wide evidence label', fontsize=10)
            pdf = self.path / 'wide-vector.pdf'
            with pymupdf.open() as document:
                page = document.new_page(width=600,height=800)
                page.show_pdf_page(pymupdf.Rect(10,100,590,300), source, 0)
                document.save(pdf)
        result = self.run_tool('fig_qa.py', pdf, '--check')
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertEqual(len(json.loads(result.stdout)['figures']), 1)
    def test_fig_qa_four_images_cannot_satisfy_expect_six(self):
        pdf = self.make_pdf('four.pdf', [pymupdf.Rect(100,y,300,y+100) for y in [50,220,390,560]])
        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 6)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn('found 4 figures, expected 6', json.loads(result.stdout)['fails'])
    def test_prose_ignores_optional_citation_and_figure_paths(self):
        prose = load('prose_scan')
        text = r'Results match \citep[see][p. 2]{robust2024,novel}. \includegraphics[width=0.5\linewidth]{robust/novel.pdf}'
        cleaned = prose.strip(text)
        self.assertNotIn('novel',cleaned)
        self.assertNotIn('robust',cleaned)
    def test_prose_still_checks_visible_link_text(self):
        prose = load('prose_scan')
        cleaned=prose.strip(r'\href{https://example.org/robust}{A novel method}')
        self.assertNotIn('robust', cleaned)
        self.assertIn('novel',cleaned)
    def test_prose_nested_include_and_real_word(self):
        (self.path/'part.tex').write_text('A novel method.',encoding='utf-8')
        main=self.path/'main.tex'; main.write_text(r'\input{part}',encoding='utf-8')
        self.assertEqual(self.run_tool('prose_scan.py',main,'--check').returncode,1)
    def test_prose_cycle_fails_cleanly(self):
        main=self.path/'main.tex'; main.write_text(r'\input{main}',encoding='utf-8')
        result=self.run_tool('prose_scan.py',main,'--check')
        self.assertEqual(result.returncode,2)
        self.assertIn('cyclic',result.stderr)
    def test_crop_transparency_and_blank_failure(self):
        src=self.path/'source.png'; dst=self.path/'out.png'
        im=Image.new('RGBA',(200,200),(0,0,0,0)); im.paste((0,0,0,255),(80,80,120,120)); im.save(src)
        self.assertEqual(self.run_tool('crop.py',src,dst,100).returncode,0)
        with Image.open(dst) as cropped: self.assertEqual(cropped.size,(88,88))
        Image.new('RGBA',(200,200),(0,0,0,0)).save(src)
        self.assertEqual(self.run_tool('crop.py',src,self.path/'blank.png',100).returncode,1)
        self.assertFalse((self.path/'blank.png').exists())
    def test_crop_rejects_invalid_print_width(self):
        self.assertEqual(self.run_tool('crop.py','missing.png','out.png','nan').returncode,2)
    def test_gallery_unknown_id_fails(self):
        result=self.run_tool('gallery.py','fetch','not-a-real-gallery-id','--out',self.path/'gallery')
        self.assertNotEqual(result.returncode,0,result.stdout)
    def test_gallery_same_basename_keeps_distinct_sources(self):
        gallery=load('gallery')
        from argparse import Namespace
        entries=[{'id':'first','image':'a/figure.png'},{'id':'second','image':'b/figure.png'}]
        with patch.object(gallery,'figures',return_value=entries), patch.object(gallery.urllib.request,'urlopen',side_effect=[io.BytesIO(b'first'),io.BytesIO(b'second')]) as request:
            with contextlib.redirect_stdout(io.StringIO()):
                gallery.fetch(Namespace(ids=['first','second'],out=str(self.path)))
        self.assertEqual(request.call_count,2)
        self.assertEqual({p.read_bytes() for p in self.path.glob('*.png')},{b'first',b'second'})

if __name__ == '__main__':
    unittest.main()
