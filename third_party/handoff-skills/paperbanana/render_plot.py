#!/usr/bin/env python3
"""Render one or more local JSON plot specs to PDF + PNG, without network access."""
import argparse
import importlib.util
import json
import math
import os
from pathlib import Path
import sys

# Reuse the already-installed environment, never pip-install or import API agents.
if importlib.util.find_spec('matplotlib') is None:
    venv = Path(__file__).resolve().parent.parent / 'PaperBanana/.venv/bin/python'
    if venv.is_file() and not os.environ.get('PAPERBANANA_PLOT_REEXEC'):
        env = dict(os.environ, PAPERBANANA_PLOT_REEXEC='1')
        os.execve(str(venv), [str(venv), str(Path(__file__).resolve()), *sys.argv[1:]], env)
    raise SystemExit('matplotlib unavailable; use PaperBanana/.venv/bin/python (no installation attempted)')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


def numbers(value, name, length=None, nonnegative=False):
    if not isinstance(value, list) or not value: raise ValueError(f'{name}: nonempty numeric array required')
    if length is not None and len(value) != length: raise ValueError(f'{name}: length mismatch')
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in value):
        raise ValueError(f'{name}: finite numbers required')
    if nonnegative and min(value) < 0: raise ValueError(f'{name}: negative error magnitude')
    return value


def validate(s):
    if s.get('kind', 'plot') != 'plot': raise ValueError('not a plot spec')
    for field in ('data_source', 'x_label', 'y_label', 'x_unit', 'y_unit'):
        if not isinstance(s.get(field), str) or not s[field].strip(): raise ValueError(f'{field} is required; use "1" for dimensionless quantities')
    size = numbers(s.get('size_mm', [84, 65]), 'size_mm', 2)
    if min(size) < 30 or max(size) > 500: raise ValueError('size_mm must be within 30..500')
    fs = s.get('font_size', 8.5)
    if isinstance(fs, bool) or not isinstance(fs, (int,float)) or not 8 <= fs <= 9: raise ValueError('font_size must be 8..9 pt')
    if s.get('font_family', 'DejaVu Serif') not in ('DejaVu Serif', 'Times New Roman', 'Times'): raise ValueError('use a supported serif font')
    if not isinstance(s.get('series'), list) or not s['series']: raise ValueError('series must be nonempty')
    lows, highs, xs = [], [], []
    for row in s['series']:
        if not isinstance(row.get('label'), str) or not row['label'].strip(): raise ValueError('each series needs a legend label')
        x = numbers(row.get('x'), 'series.x'); y = numbers(row.get('y'), 'series.y', len(x))
        err = row.get('yerr')
        if err is not None:
            if not isinstance(row.get('error_source'),str) or not row['error_source'].strip(): raise ValueError('error bars require error_source')
            if row.get('error_type') not in ('SD','SEM','CI','measurement'): raise ValueError('error_type must be SD, SEM, CI or measurement')
            err = numbers(err, 'yerr', len(y), True)
        else: err = [0]*len(y)
        lows.extend(a-b for a,b in zip(y,err)); highs.extend(a+b for a,b in zip(y,err)); xs.extend(x)
    lo, hi = min(0, min(lows)), max(0, max(highs))
    if 'ylim' in s:
        lim = numbers(s['ylim'], 'ylim', 2)
        if not lim[0] < lim[1] or lim[0] > lo or lim[1] < hi: raise ValueError('ylim must include zero and all data/error bars; no truncation')
    if 'xlim' in s:
        lim = numbers(s['xlim'], 'xlim', 2)
        if not lim[0] < lim[1] or lim[0] > min(xs) or lim[1] < max(xs): raise ValueError('xlim cannot hide data')
    dpi = s.get('dpi', 600)
    if isinstance(dpi,bool) or not isinstance(dpi,int) or not 300 <= dpi <= 1200: raise ValueError('dpi must be an integer in 300..1200')
    if not isinstance(s.get('legend',True),bool): raise ValueError('legend must be boolean')
    for axis in ('x','y'):
        if f'{axis}_ticks' in s:
            ts = numbers(s[f'{axis}_ticks'], f'{axis}_ticks')
            if any(v != int(v) for v in ts): raise ValueError('explicit ticks must be integers; rescale units rather than round data')
    return lo, hi


def render(path):
    s = json.loads(path.read_text(encoding='utf-8')); lo, hi = validate(s)
    out = Path(s.get('output', path.name.removesuffix('.spec.json')))
    if not out.is_absolute(): out = path.parent / out
    out.parent.mkdir(parents=True, exist_ok=True)
    # output is a basename: append extensions without discarding dotted names.
    with plt.rc_context({'font.family':s.get('font_family','DejaVu Serif'), 'font.size':s.get('font_size',8.5), 'axes.linewidth':0.8, 'lines.linewidth':0.8, 'xtick.major.width':0.8, 'ytick.major.width':0.8, 'pdf.fonttype':42, 'ps.fonttype':42}):
        w,h = s.get('size_mm',[84,65]); fig,ax = plt.subplots(figsize=(w/25.4,h/25.4),layout='constrained')
        colors = ['#27638C','#B55232','#427A52','#735C93']; markers=['o','s','^','D']
        for i,row in enumerate(s['series']):
            ax.errorbar(row['x'],row['y'],yerr=row.get('yerr'),label=row['label'],color=row.get('color',colors[i%4]),marker=row.get('marker',markers[i%4]),linestyle=row.get('linestyle','-'),markersize=3,capsize=2,elinewidth=0.8,linewidth=0.8)
        ax.set_xlabel(f"{s['x_label']} ({s['x_unit']})"); ax.set_ylabel(f"{s['y_label']} ({s['y_unit']})")
        ax.spines[['top','right']].set_visible(False)
        for axis in (ax.xaxis, ax.yaxis): axis.set_major_locator(MaxNLocator(nbins=5,integer=True,min_n_ticks=1))
        span = hi-lo or 1
        ax.set_ylim(s.get('ylim',[lo-0.05*span if lo<0 else 0, hi+0.08*span]))
        if 'xlim' in s: ax.set_xlim(s['xlim'])
        for axis in ('x','y'):
            if f'{axis}_ticks' in s: getattr(ax,f'set_{axis}ticks')(s[f'{axis}_ticks'])
        if s.get('legend',True): ax.legend(frameon=False,loc=s.get('legend_loc','best'))
        if s.get('title'): ax.set_title(s['title'],fontsize=s.get('font_size',8.5))
        for ext in ('pdf','png'):
            fig.savefig(str(out)+'.'+ext,dpi=s.get('dpi',600),facecolor='white')
        plt.close(fig)
    return {'spec':str(path),'pdf':str(out)+'.pdf','png':str(out)+'.png','data_source':s['data_source']}


def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('--spec',required=True,type=Path,nargs='+'); a=ap.parse_args()
    result=[]
    for p in a.spec:
        try: result.append(render(p.resolve()))
        except (OSError,ValueError,TypeError,KeyError) as e: ap.exit(2,f'{p}: {e}\n')
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=='__main__': main()
