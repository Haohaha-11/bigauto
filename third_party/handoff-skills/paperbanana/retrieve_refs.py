#!/usr/bin/env python3
"""Offline, deterministic PaperBanana reference retrieval; stdout is JSON only."""
import argparse
import ast
import json
import math
import re
import shutil
import sys
from pathlib import Path

DEFAULT = Path(__file__).resolve().parent.parent / 'PaperBanana/data/PaperBananaBench/diagram/ref.json'
STOP = set('a an the of for and in on to with is by from this that as at multi'.split())
DOMAINS = [
    'agent agents multiagent multi-agent planner planning reasoning llm language collaboration 多智能体 智能体 推理'.split(),
    'vision image visual segmentation detection perception 图像 视觉 分割'.split(),
    'graph node edge gnn network 图网络 图神经网络'.split(),
    'diffusion generation generative denoising 扩散 生成'.split(),
    'robot robotics control action policy embodied 机器人 控制'.split(),
    'retrieval retriever rag knowledge 检索 知识'.split(),
    'pipeline architecture framework workflow flowchart 流程 架构 流水线'.split(),
]

def tokens(s):
    s = str(s).lower().replace('multi-agent', 'multiagent')
    return set(re.findall(r'[a-z0-9]+|[\u4e00-\u9fff]+', s)) - STOP

def title(item):
    info = item.get('additional_info', {})
    if isinstance(info, str):
        try: info = ast.literal_eval(info)
        except (ValueError, SyntaxError): info = {}
    if not isinstance(info, dict): info = {}
    name = info.get('file_name')
    if name: return Path(name).stem, 'additional_info.file_name (filename-derived)'
    return Path(item['path_to_gt_image']).stem.removesuffix('_diagram'), 'image filename (fallback)'

def retrieve(query, topk, ref_file, copy_to=None):
    rows = json.loads(ref_file.read_text(encoding='utf-8'))
    q = tokens(query)
    if not q: raise ValueError('query must contain searchable words')
    groups = [set().union(*(tokens(w) for w in g)) for g in DOMAINS]
    expanded = set().union(*(g for g in groups if q & g)) - q
    docs = []
    for row in rows:
        t, provenance = title(row)
        fields = [tokens(t), tokens(row.get('visual_intent', '')), tokens(row.get('content', '')), tokens(row.get('category', ''))]
        docs.append((row, t, provenance, fields))
    idf = {w: math.log(1 + len(docs) / (1 + sum(any(w in f for f in d[3]) for d in docs))) for w in q}
    ranked = []
    for row, t, provenance, fields in docs:
        p = (ref_file.parent / row['path_to_gt_image']).resolve()
        if not p.is_file(): continue
        score = sum(weight * sum(idf[w] for w in q & f) for weight, f in zip((4, 3, 1, 2), fields))
        score += sum(weight * min(6, len(expanded & f)) for weight, f in zip((0.8, 0.6, 0.2, 0.5), fields))
        if score <= 0: continue
        ranked.append({'id': row['id'], 'score': round(score, 6), 'image_path': str(p), 'caption': row.get('visual_intent', ''), 'paper_title': t, 'title_source': provenance, 'category': row.get('category'), 'matched_terms': sorted(q & set().union(*fields))})
    ranked.sort(key=lambda r: (-r['score'], r['id']))
    result = ranked[:topk]
    if copy_to:
        copy_to.mkdir(parents=True, exist_ok=True)
        for r in result:
            src = Path(r['image_path']); dst = copy_to / (r['id'] + src.suffix)
            if src != dst.resolve(): shutil.copy2(src, dst)
            r['copied_path'] = str(dst.resolve())
    return result

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--query', required=True); ap.add_argument('--topk', type=int, default=5)
    ap.add_argument('--ref-file', type=Path, default=DEFAULT); ap.add_argument('--copy-to', type=Path)
    a = ap.parse_args()
    if a.topk < 1: ap.error('--topk must be positive')
    try: result = retrieve(a.query, a.topk, a.ref_file.resolve(), a.copy_to)
    except (OSError, ValueError, KeyError) as e: ap.exit(2, f'retrieve_refs: {e}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))
if __name__ == '__main__': main()
