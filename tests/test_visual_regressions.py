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

    def test_fig_qa_translated_and_scaled_form_xobject_has_no_phantom_box(self):
        # Simulate pdflatex \includegraphics placement (cm translation + scale on a local (0,0,w,h) Form XObject).
        with pymupdf.open() as fig_doc:
            fpg = fig_doc.new_page(width=466.58, height=209.96)
            fpg.draw_rect(pymupdf.Rect(5, 5, 461, 204), color=(0, 0.4, 0.7))
            fpg.insert_text((30, 100), 'Placed vector label', fontsize=10)
            fig_bytes = fig_doc.tobytes()
        with pymupdf.open() as doc:
            page = doc.new_page(width=595.28, height=841.89)
            # Use show_pdf_page first, then rewrite the page stream to pdflatex-style cm + /Do placement.
            with pymupdf.open(stream=fig_bytes, filetype='pdf') as src:
                page.show_pdf_page(pymupdf.Rect(0, 841.89 - 209.96, 466.58, 841.89), src, 0)
            xname = page.get_xobjects()[0][1]
            # Place scaled to 50% width (~82.3mm) centered at (150, 450) in PDF coords.
            new_stream = f'q 1 0 0 1 150 450 cm q 0.5 0 0 0.5 0 0 cm /{xname} Do Q Q\n'.encode('latin1')
            doc.update_stream(page.get_contents()[0], new_stream)
            pdf = self.path / 'pdflatex-like.pdf'
            doc.save(pdf)
        result = self.run_tool('fig_qa.py', pdf, '--out', self.path / 'qa', '--check', '--expect-figures', 1, '--width-mm', 82.3, '--min-pt', 4.5)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(len(report['figures']), 1)
        self.assertAlmostEqual(report['figures'][0]['width_mm'], 82.3, delta=0.5)
        self.assertEqual(report['fails'], [])

    def test_fig_qa_missing_and_corrupt_pdf_fail_cleanly_without_mkdir(self):
        out_missing = self.path / 'out-missing'
        res = self.run_tool('fig_qa.py', self.path / 'no-such.pdf', '--out', out_missing, '--check')
        self.assertEqual(res.returncode, 2)
        self.assertFalse(out_missing.exists())
        self.assertNotIn('Traceback', res.stderr)
        bad_pdf = self.path / 'corrupt.pdf'
        bad_pdf.write_text('not a pdf', encoding='utf-8')
        out_bad = self.path / 'out-bad'
        res2 = self.run_tool('fig_qa.py', bad_pdf, '--out', out_bad, '--check')
        self.assertEqual(res2.returncode, 2)
        self.assertFalse(out_bad.exists())

    def test_svg_overview_exports_pdf_closes_handle_and_passes_fig_qa(self):
        import xml.etree.ElementTree as ET
        so = load('svg_overview')
        svg = so.SVG(164.6, 65.0)
        svg.panel(2, 2, 76, 60, 'Stage 1 & 2')
        svg.box(6, 14, 30, 14, 'Score > 0')
        svg.arrow(36, 21, 50, 21, label='p < 0.05')
        svg.text(6, 40, 'Quoted "ok"', family='"Times New Roman", serif')
        out_svg = self.path / 'nested' / 'arch.svg'
        svg.dump(out_svg, pdf=True)
        ET.fromstring(out_svg.read_text(encoding='utf-8'))
        out_pdf = out_svg.with_suffix('.pdf')
        self.assertTrue(out_pdf.is_file())
        # Embed in a manuscript page and verify fig_qa passes >= 8pt default gate.
        manuscript = self.path / 'svg-manuscript.pdf'
        with pymupdf.open(out_pdf) as src, pymupdf.open() as doc:
            page = doc.new_page(width=595.28, height=841.89)
            page.show_pdf_page(pymupdf.Rect(64, 150, 64 + src[0].rect.width, 150 + src[0].rect.height), src, 0)
            doc.save(manuscript)
        res = self.run_tool('fig_qa.py', manuscript, '--out', self.path / 'qa-svg', '--check', '--expect-figures', 1)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        # Verify Windows file handle is not leaked by dump().
        out_pdf.unlink()
        self.assertFalse(out_pdf.exists())

    def test_bigauto_style_defaults_unclipped_and_despine_accepts_list(self):
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        bs = load('bigauto_style')
        for key in bs.WIDTHS:
            fig, ax = bs.figure(key, height_ratio=0.55)
            ax.plot([0, 10], [1, 2])
            ax.set_xlabel('Budget (tokens)')
            ax.set_ylabel('Accuracy (%)')
            ax.set_title('Default layout')
            bs.panel_label(ax, 'a')
            out = self.path / f'{key}.pdf'
            fig.savefig(out)
            plt.close(fig)
            with pymupdf.open(out) as doc:
                pg = doc[0]
                for b in pg.get_text('dict')['blocks']:
                    for line in b.get('lines', []):
                        for span in line.get('spans', []):
                            if span['text'].strip():
                                r = pymupdf.Rect(span['bbox'])
                                self.assertTrue(pg.rect.contains(r), f'{key} clipped span {span["text"]!r}: {r} vs {pg.rect}')
        fig, (ax1, ax2) = bs.figure('cas-sc-full', nrows=1, ncols=2)
        bs.despine_all([ax1, ax2])
        self.assertFalse(ax1.spines['top'].get_visible())
        self.assertFalse(ax2.spines['right'].get_visible())
        plt.close(fig)

    def test_prose_wrapped_phrases_root_includes_and_non_prose_stripping(self):
        sec = self.path / 'sections'
        sec.mkdir()
        (sec / 'sub.tex').write_text('Clean subsection text.\n', encoding='utf-8')
        (sec / 'ch1.tex').write_text(r'\input{sections/sub}' + '\n', encoding='utf-8')
        clean = self.path / 'clean_main.tex'
        clean.write_text(
            r'\documentclass{article}' '\n'
            r'\newcommand{\mycmd}{novel}' '\n'
            r'\begin{document}' '\n'
            r'\input{sections/ch1}' '\n'
            r'$$ x_{\text{novel}} $$ \[ y_{\text{robust}} \]' '\n'
            r'\begin{equation} z_{\text{novel}} = 1 \end{equation}' '\n'
            r'\begin{verbatim} novel robust \end{verbatim}' '\n'
            r'See \cref{fig:novel}, \autoref{sec:robust}, \texttt{novel-id}, \verb|novel|, \bibliography{novel-refs}.' '\n'
            r'\end{document}' '\n',
            encoding='utf-8',
        )
        res_clean = self.run_tool('prose_scan.py', clean, '--check')
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
        wrapped = self.path / 'wrapped.tex'
        wrapped.write_text(
            'First, we\nbelieve this holds. Second, it is worth\nnoting that variance drops.\n\n'
            + ' '.join(['word'] * 42) + ' Our evaluation cannot isolate hardware variance.\\footnote{A100.}\n\\end{document}\n',
            encoding='utf-8',
        )
        res_wrap = self.run_tool('prose_scan.py', wrapped, '--check')
        self.assertEqual(res_wrap.returncode, 1, res_wrap.stdout + res_wrap.stderr)
        self.assertIn("'we believe': 1", res_wrap.stdout)
        self.assertIn("'it is worth noting': 1", res_wrap.stdout)
        self.assertIn('1 of 1', res_wrap.stdout)

    def test_crop_creates_parent_dir_handles_corrupt_and_custom_threshold(self):
        src = self.path / 'pale.png'
        im = Image.new('RGB', (200, 200), 'white')
        im.paste((242, 242, 242), (60, 60, 140, 140))  # #F2F2F2 (diff=13)
        im.save(src)
        dst = self.path / 'new_subdir' / 'cropped.png'
        res = self.run_tool('crop.py', src, dst, 80, '--threshold', 10)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertTrue(dst.is_file())
        bad = self.path / 'bad.png'
        bad.write_text('corrupt', encoding='utf-8')
        res_bad = self.run_tool('crop.py', bad, self.path / 'bad-out.png', 80)
        self.assertEqual(res_bad.returncode, 1)
        self.assertNotIn('Traceback', res_bad.stderr)

if __name__ == '__main__':
    unittest.main()
