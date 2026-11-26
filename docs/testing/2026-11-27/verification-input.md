你是同一个BigAuto项目修订后的独立源码复核者。请用中文，最多1200字，仅核对下面补丁的修复是否有效、是否引入明确回归。不要泛泛重提已裁定误报，未运行代码请说明。若有阻塞问题给精确触发条件与最小修法；无则说明源码层面未发现新增阻塞，不能声称你运行了测试。
基线fd0dbd583185c921ba23ce1f4dfd369ab76a32b6。之前审查来自kimi-k3和glm-5.3。
裁定：Kimi所称emptyartifact误验收、换主产物仍跳过都被真实API反例否定；证据改变返回非零并可新回执恢复是既定契约；Windows多写者会丢更新，已明确单调度者契约，不改上游。GLM评分列表建议错误：官方ICLR2024前8条逐条验证rating_avg=[均值,标准差]，首项才正确，不能再平均。Kimi的4张图满足expect6也被原代码测试否定。
修复目标：未知录用状态保守统计；字面搜索/显式regex；缺pool友好提示；真实负结果不被文风计数误拦；宽图不能忽略、margin可配置；位图字号未知需复核(退出2，实际失败1)；安装同名冲突预检、Windows原生链接探测；批图锁留owner和明确人工恢复，不自动删锁。
下面是完整代码/测试/skill补丁。只按可见证据判定，说明保留边界。
diff --git a/skills/ba-figure/SKILL.md b/skills/ba-figure/SKILL.md
index ebfe95c..50e5525 100644
--- a/skills/ba-figure/SKILL.md
+++ b/skills/ba-figure/SKILL.md
@@ -33,11 +33,11 @@ description: "BigAuto 非数据图：用选定的参考图直接指导 Codex 生
    - 重建时保留通过复核的分面、证据标记和批注关系。视频帧等素材可以嵌入，文字和连线保持可编辑。
    - 结构简单的流程图也可以用 `aris:figure-spec`（JSON → SVG → PDF）直接出矢量。
    - 最终交付：`<name>.pdf`（入稿）、`<name>.pptx`（可编辑）、原始生图 PNG（留档）。
-4. **QA**：编译后 `python tools/fig_qa.py Writing/paper/main.pdf --out Writing/figures/_qa --check --expect-figures <正文图数>` 检查图内最小字号、图幅、裁切。全文图片使用同一栏宽时加 `--width-mm <实测栏宽>`。检查报告 `notes` 中需目视确认的图内文字，再通读 PDF 确认风格一致。
+4. **QA**：编译后 `python tools/fig_qa.py Writing/paper/main.pdf --out Writing/figures/_qa --check --expect-figures <正文图数>` 检查图内最小字号、图幅、裁切。全文图片使用同一栏宽时加 `--width-mm <实测栏宽>`。检查报告 `needs_review`：含位图或没有可提取文字时，程序不能证明字号达标，`--check` 返回 2（待复核）；实际尺寸/裁切/可提取字号不合格返回 1。对待复核项查看最终 PDF 与可编辑源件，在 `STYLE.md` 记录图名、核查依据和结论；无文字的图片也注明。人工复核完成才可过门，再通读 PDF 确认风格一致。
 
 ## 过门
 
 - FIGURE_PLAN.md 里每张图都对应 claim 或 finding；
 - 已用选定参考作为视觉输入，`STYLE.md` 记录借鉴点；成图并排复核时能看出这些设计如何帮助阅读；
 - 需要逐字或精确符号的标签与原文一致；事件次序、箭头和证据关系正确；
-- 有 PDF 和可编辑 PPTX；fig_qa 通过（正文图字号 ≥8pt、宽度等于栏宽）。
+- 有 PDF 和可编辑 PPTX；fig_qa 的 `fails` 为空，`needs_review` 逐项完成复核并记录依据（正文图字号 ≥8pt、宽度等于栏宽）。程序的自动检查不代替位图文字复核。
diff --git a/skills/ba-plot/SKILL.md b/skills/ba-plot/SKILL.md
index 6d708be..2b0ee88 100644
--- a/skills/ba-plot/SKILL.md
+++ b/skills/ba-plot/SKILL.md
@@ -24,10 +24,10 @@ description: "BigAuto 数据图：先确定范围（参考论文的图）、再
    - 样式底座：`styles/bigauto.mplstyle`（Times、8pt 下限、Okabe-Ito、去顶右脊线）；期刊另有要求时叠加 `third_party/scienceplots` 的对应样式。尺寸用 `tools/bigauto_style.py` 按栏宽出图，使用预设或给 `figure()` 传入实测的 `width_inches`。用约束布局安排图内留白，导出时保留画布尺寸。
    - 数据只来自 `Experiment/` 下的结果文件，脚本放在 `Writing/figures/<name>/build.py`，能一条命令重画。
 5. **caption**：第一句是 takeaway，第二句写设定（分母、模型、条件），误差注明是什么区间。
-6. **QA**：`python tools/fig_qa.py Writing/paper/main.pdf --check --expect-figures <正文图数>`。全部图采用同一栏宽时加 `--width-mm <实测栏宽>`；有多个宽度时逐图比对报告。小多图共享坐标轴和图例，空面板不进正文，同一实体全文同色。
+6. **QA**：`python tools/fig_qa.py Writing/paper/main.pdf --check --expect-figures <正文图数>`。全部图采用同一栏宽时加 `--width-mm <实测栏宽>`；有多个宽度时逐图比对报告。`--check` 返回 1 表示检测到不合格项，返回 2 表示含位图或无可提取文字、字号待人工复核；在图目录记录对最终 PDF 和源件的复核依据与结论，不能把待复核当作通过。小多图共享坐标轴和图例，空面板不进正文，同一实体全文同色。
 
 ## 过门
 
 - 每张图对应 FIGURE_PLAN 中的一个 finding 和一个对比；
 - 脚本可复跑、数据路径可追溯；
-- fig_qa 通过；caption 首句是结论。
+- fig_qa 的 `fails` 为空，`needs_review` 已逐项复核并记录；caption 首句是结论。
diff --git a/skills/ba-robust/SKILL.md b/skills/ba-robust/SKILL.md
index b2a83be..a34b1f7 100644
--- a/skills/ba-robust/SKILL.md
+++ b/skills/ba-robust/SKILL.md
@@ -41,3 +41,5 @@ description: "BigAuto 错误鲁棒性：长实验与远程任务的续跑、超
 ARIS 的 `accepted` 保存评审身份和回执标识，但不读取证据文件。实验阶段使用 `tools/experiment_review.py` 的 `accept` / `resume` 适配入口，绑定已保存的评审回执、主产物及冻结输入的 SHA-256；具体命令和回执格式见 [实验验收回执](references/experiment-review.md)。验收后文件丢失或改变时停止跳过，先核对变化并重新评审；不要自动重跑实验，也不要覆盖失败尝试。
 
 文件检查只证明回执存在且证据未变，不证明回执中的身份真实或科研结论正确。真实评审回执仍须来自实际评审者；同家族的新上下文只能记为 provisional，不能冒充跨模型 accepted。旧的 accepted 若没有文件指纹，先回看已有证据补验收，不重新计算已完成的实验。
+
+同一个 run 由一个调度者集中写状态；监控器返回观察结果，由调度者更新。当前接口不支持多个写者同时修改同一 run，Windows 上原子保存只能防止 JSON 写到一半，不能防止两个写者互相覆盖更新；多个独立实验使用各自的 run。
diff --git a/skills/ba-table/SKILL.md b/skills/ba-table/SKILL.md
index 64df630..8116bf6 100644
--- a/skills/ba-table/SKILL.md
+++ b/skills/ba-table/SKILL.md
@@ -32,4 +32,4 @@ description: "BigAuto 表：区分主表与次表（正文还是附录），按
 
 - 主表 ≤2 张且每张对应正文 finding；
 - 表由脚本生成；排版符合上面的要点；
-- `aris:paper-claim-audit` 核对正文数字与表一致。
+- `aris:paper-claim-audit` 核对正文数字与表一致。`tools/fig_qa.py` 不负责表格识别与验收；表的字号、宽度和裁切需在编译后对照渲染页面检查。
diff --git a/skills/ba-writing/SKILL.md b/skills/ba-writing/SKILL.md
index ed78495..4e5e351 100644
--- a/skills/ba-writing/SKILL.md
+++ b/skills/ba-writing/SKILL.md
@@ -34,12 +34,12 @@ description: "BigAuto 写作：预实验后即开始，先列大纲、再多版
 3. **intro 多版**：同一条主线写 2–3 版 intro（例如从领域趋势切入 / 从反常现象切入 / 从实际代价切入），每版标注差异，交给人选或合并。intro 第一段讲领域，不讲本文。
 4. **人定故事线**：停下来让人定稿 STORYLINE.md。之后的每一节都对照它写。
 5. **正文**：按 `ccfa:ccf-paper-writer` 或 `aris:paper-write` 逐节写进 `Writing/paper/`；分节写法参考 research-paper-writing。主实验和 findings 回来时更新对应节，不推倒重来。
-6. **去防御**：每写完一节，按 anti-defensive-writing 的规则改一遍，再跑 `python tools/prose_scan.py Writing/paper/main.tex`。交付检查加 `--check`，超出禁用词或段末 limitation 的阈值时命令失败。保留真实的负结果、分母和协议事实；删掉没有信息量的免责句、段末习惯性 limitation、重复的范围声明。每个 finding 在正文只讲一次。
+6. **去防御**：每写完一节，按 anti-defensive-writing 的规则改一遍，再跑 `python tools/prose_scan.py Writing/paper/main.tex`。交付检查加 `--check`，出现禁用词时命令失败。防御句式和段末否定句仅列为待复核候选，不用正则或句数判定它们是否应删除；由人工或独立评审结合 finding 与证据判断。保留真实的负结果、适用边界、分母和协议事实；删掉没有信息量的免责句、段末习惯性 limitation、重复的范围声明。每个 finding 在正文只讲一次。
 7. **核对**：数字与表一致（`aris:paper-claim-audit`），引用都在 research-wiki 里且存在（`aris:citation-audit`）。
 
 ## 过门
 
 - STORYLINE.md 由人定稿，贡献点 ≤4 条且每条指向 finding 和图表；
 - intro 第一段是领域级陈述；
-- prose_scan 禁用词为 0，段末 limitation 全文不超过 2 处；
+- prose_scan 禁用词为 0；候选语句经人工或独立评审复核，无信息免责已清理，真实负结果与适用边界保留；
 - claim 审计与引用审计通过。
diff --git a/tests/test_install.py b/tests/test_install.py
index f232380..830230d 100644
--- a/tests/test_install.py
+++ b/tests/test_install.py
@@ -22,9 +22,10 @@ class InstallContractTests(unittest.TestCase):
 
     def run_install(self, *args):
         env = os.environ.copy()
-        env['MSYS'] = 'winsymlinks:nativestrict'
+        # Exercise the normal Windows launch path; the installer must require real links itself.
+        env.pop('MSYS', None)
         return subprocess.run([BASH, str(ROOT / 'tools/install.sh'), *map(str, args)],
-                              cwd=self.base, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
+                              cwd=self.base, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
 
     def assert_rejected_without_project(self, *args):
         result = self.run_install(*args)
@@ -55,6 +56,81 @@ class InstallContractTests(unittest.TestCase):
         profile.write_text('ARIS_SKILLS=(idea-creator)\n', encoding='utf-8')
         self.assert_rejected_without_project(self.project, '--profile', profile)
 
+    def test_conflicting_skill_does_not_report_success_or_change_root(self):
+        skill = self.project / '.claude/skills/ba-topic'
+        skill.mkdir(parents=True)
+        sentinel = skill / 'SKILL.md'
+        sentinel.write_text('Existing user-managed skill', encoding='utf-8')
+        marker = self.project / '.bigauto/root'
+        marker.parent.mkdir()
+        marker.write_text('existing-installation', encoding='utf-8')
+        before = {p.relative_to(self.project): p.read_bytes()
+                  for p in self.project.rglob('*') if p.is_file()}
+        profile = self.base / 'minimal.sh'
+        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=()\n', encoding='utf-8')
+        result = self.run_install(self.project, '--init', '--profile', profile)
+        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('ba-topic', result.stderr)
+        self.assertNotIn('Done. In', result.stdout)
+        after = {p.relative_to(self.project): p.read_bytes()
+                 for p in self.project.rglob('*') if p.is_file()}
+        self.assertEqual(before, after)
+
+    def snapshot_project(self):
+        return {str(p.relative_to(self.project)): (
+            ('link', os.readlink(p)) if p.is_symlink() else
+            ('file', p.read_bytes()) if p.is_file() else ('directory', None))
+            for p in self.project.rglob('*')}
+
+    def test_upstream_link_conflict_rejected_before_any_project_write(self):
+        skill = self.project / '.claude/skills/session-handoff'
+        skill.mkdir(parents=True)
+        (skill / 'SKILL.md').write_text('User-owned upstream skill', encoding='utf-8')
+        profile = self.base / 'upstream.sh'
+        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=(third_party/hero/skills/session-handoff)\n', encoding='utf-8')
+        before = self.snapshot_project()
+        result = self.run_install(self.project, '--profile', profile, '--init')
+        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('session-handoff', result.stderr)
+        self.assertEqual(before, self.snapshot_project())
+        self.assertFalse((self.project / '.bigauto').exists())
+
+    def test_aris_conflict_rejected_before_bigauto_links_or_root_write(self):
+        skill = self.project / '.claude/skills/research-wiki'
+        skill.mkdir(parents=True)
+        (skill / 'SKILL.md').write_text('User-owned ARIS skill', encoding='utf-8')
+        profile = self.base / 'minimal.sh'
+        profile.write_text('ARIS_SKILLS=(research-wiki)\nLINK_DIRS=()\n', encoding='utf-8')
+        before = self.snapshot_project()
+        result = self.run_install(self.project, '--profile', profile, '--init')
+        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('research-wiki', result.stdout + result.stderr)
+        self.assertNotIn('Done. In', result.stdout)
+        self.assertEqual(before, self.snapshot_project())
+
+    def test_foreign_skill_symlink_is_preserved(self):
+        target = self.base / 'user skill'
+        target.mkdir()
+        (target / 'SKILL.md').write_text('Foreign skill', encoding='utf-8')
+        skill = self.project / '.claude/skills/ba-topic'
+        skill.parent.mkdir(parents=True)
+        skill.symlink_to(target, target_is_directory=True)
+        before = self.snapshot_project()
+        result = self.run_install(self.project, '--init')
+        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('ba-topic', result.stderr)
+        self.assertEqual(before, self.snapshot_project())
+        self.assertEqual((target / 'SKILL.md').read_text(encoding='utf-8'), 'Foreign skill')
+
+    def test_dry_run_reports_conflict_without_writes(self):
+        skill = self.project / '.claude/skills/ba-topic'
+        skill.mkdir(parents=True)
+        before = self.snapshot_project()
+        result = self.run_install(self.project, '--dry-run', '--init')
+        self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('ba-topic', result.stderr)
+        self.assertEqual(before, self.snapshot_project())
+
     def test_help_has_no_side_effects(self):
         result = self.run_install('--help')
         self.assertEqual(result.returncode, 0, result.stderr)
@@ -66,6 +142,8 @@ class InstallContractTests(unittest.TestCase):
         state = self.project / 'bigauto.yaml'
         self.assertTrue(state.is_file())
         self.assertTrue((self.project / '.claude/skills/bigauto/SKILL.md').is_file())
+        self.assertTrue((self.project / '.claude/skills/bigauto').is_symlink())
+        self.assertTrue((self.project / '.claude/skills/research-wiki').is_symlink())
         self.assertTrue((self.project / '.aris/installed-skills.txt').is_file())
         state.write_text('project: 已有人类决定\nstage: pilot\n', encoding='utf-8')
         protected = self.project / 'Research/topic-board.md'
diff --git a/tests/test_research_pool.py b/tests/test_research_pool.py
index 0799565..2f4b227 100644
--- a/tests/test_research_pool.py
+++ b/tests/test_research_pool.py
@@ -1,12 +1,16 @@
 import contextlib
 import io
+import gzip
 import json
+import subprocess
+import sys
+import statistics
 import tempfile
 import unittest
 from pathlib import Path
 from types import SimpleNamespace
 from unittest.mock import patch
-from tools import paper_pool
+from tools import paper_pool, gallery
 
 class ResearchPoolRegressionTests(unittest.TestCase):
     def test_rating_variants_and_missing_values(self):
@@ -47,4 +51,129 @@ class ResearchPoolRegressionTests(unittest.TestCase):
             self.assertLess(found.index('retrieval scalar'),found.index('retrieval fallback'))
             self.assertLess(found.index('retrieval fallback'),found.index('retrieval unavailable'))
 
+class ResearchStatusRegressionTests(unittest.TestCase):
+    def test_decisions_distinguish_unknown_rejection_and_withdrawal(self):
+        cases = {
+            "": ("unknown", None), "Submitted": ("unknown", None),
+            "Under Review": ("unknown", None), "Not Oral": ("unknown", None),
+            "Not Spotlight": ("unknown", None), "oral-nominated": ("unknown", None),
+            "Temporal": ("unknown", None), "Reject (oral-nominated)": ("rejected", 0),
+            "Desk Rejected": ("rejected", 0), "Withdrawn (Oral)": ("withdrawn", 0),
+            "Not Accepted": ("rejected", 0), "unaccepted": ("unknown", None),
+            "Not accepted (Oral)": ("rejected", 0), "Accepted": ("accepted", 1),
+            "Accept (Oral)": ("accepted", 3), "Accept (Spotlight)": ("accepted", 2),
+            "Poster (not oral)": ("accepted", 1),
+            "finding": ("accepted", 1), "Highlight": ("accepted", 2),
+            "Not Highlight": ("unknown", None),
+        }
+        for status, (decision, tier) in cases.items():
+            with self.subTest(status=status):
+                self.assertEqual(paper_pool.status_info(status)[0], decision)
+                self.assertEqual(paper_pool.tier(status), tier)
+
+    def make_legacy_pool(self, root):
+        statuses = ["Submitted", "Under Review", "", "Oral", "Not Oral",
+                    "Reject (oral-nominated)", "Withdrawn", "Poster", "Accept (Spotlight)"]
+        path = root / "legacy.jsonl.gz"
+        with gzip.open(path, "wt", encoding="utf-8") as stream:
+            for index, status in enumerate(statuses):
+                # Deliberately wrong old tiers must not control filtering/statistics.
+                row = dict(venue="iclr", year=2025, title=f"Fixture-{index}",
+                           status=status, tier=3, rating=index + 1, url="", source="paperlists")
+                stream.write(json.dumps(row) + "\n")
+        return path
+
+    def test_legacy_pool_filters_and_sorts_by_current_decisions(self):
+        with tempfile.TemporaryDirectory() as scratch:
+            pool = self.make_legacy_pool(Path(scratch))
+            for selector, wanted in [("oral", [3]), ("spotlight", [8]),
+                                     ("accepted", [3, 7, 8]), ("rejected", [5]),
+                                     ("withdrawn", [6]), ("unknown", [0, 1, 2, 4])]:
+                with self.subTest(selector=selector):
+                    stream = io.StringIO()
+                    with contextlib.redirect_stdout(stream):
+                        paper_pool.search(SimpleNamespace(pool=pool, query="Fixture", venue="", year=None,
+                                                          status=selector, source="", n=30))
+                    self.assertEqual({i for i in range(9) if f"Fixture-{i} " in stream.getvalue()}, set(wanted))
+            stream = io.StringIO()
+            with contextlib.redirect_stdout(stream):
+                paper_pool.search(SimpleNamespace(pool=pool, query="Fixture", venue="", year=None,
+                                                  status="", source="", n=30))
+            result = stream.getvalue()
+            self.assertLess(result.index("Fixture-3"), result.index("Fixture-8"))
+            self.assertLess(result.index("Fixture-8"), result.index("Fixture-7"))
+            self.assertLess(result.index("Fixture-7"), result.index("Fixture-4"))
+
+    def test_legacy_pool_stats_keep_unknown_and_withdrawn_out_of_decision_means(self):
+        with tempfile.TemporaryDirectory() as scratch:
+            pool = self.make_legacy_pool(Path(scratch))
+            stream = io.StringIO()
+            with contextlib.redirect_stdout(stream):
+                paper_pool.stats(SimpleNamespace(pool=pool, query="Fixture"))
+            fields = stream.getvalue().splitlines()[1].split()
+            # total, accepted, oral+spot, rejected, withdrawn, unknown
+            self.assertEqual(list(map(int, fields[2:8])), [9, 3, 2, 1, 1, 4])
+            self.assertEqual(fields[8:], ["7.00", "6.00"])
+
+    def test_build_cannot_promote_unknown_rejected_or_withdrawn_via_award(self):
+        with tempfile.TemporaryDirectory() as scratch:
+            root = Path(scratch); cache = root / "cache"; cache.mkdir()
+            gallery = root / "gallery"; gallery.mkdir()
+            rows = [dict(title=status or "Empty status", status=status, award="Best Paper")
+                    for status in ["Submitted", "Reject", "Withdrawn", "Poster", ""]]
+            (cache / "iclr2025.json").write_text(json.dumps(rows), encoding="utf-8")
+            path = root / "built.jsonl.gz"
+            with patch.object(paper_pool, "GALLERY_POOL", gallery):
+                paper_pool.build(SimpleNamespace(cache=cache, output=path))
+            # Inspect serialized values as well as load-time migration.
+            with gzip.open(path, "rt", encoding="utf-8") as stream:
+                raw = [json.loads(line) for line in stream]
+            self.assertEqual([r["tier"] for r in raw], [None, 0, 0, 3, None])
+            self.assertEqual([r["tier"] for r in paper_pool.load(path)], [None, 0, 0, 3, None])
+
+class ResearchQueryRegressionTests(unittest.TestCase):
+    def test_literals_alternatives_and_explicit_regex(self):
+        self.assertTrue(paper_pool.match({"title": "C++ retrieval"}, "C++"))
+        self.assertFalse(paper_pool.match({"title": "C language"}, "C++"))
+        self.assertTrue(paper_pool.match({"title": "a(b"}, "a(b"))
+        self.assertTrue(paper_pool.match({"title": "retrieval"}, "agent|retrieval"))
+        self.assertTrue(paper_pool.match({"title": "query?"}, "query?"))
+        self.assertFalse(paper_pool.match({"title": "query"}, "query?"))
+        self.assertTrue(paper_pool.compile_query("a.*b", regex=True).search("a to b"))
+        with self.assertRaisesRegex(SystemExit, "Invalid --regex"):
+            paper_pool.compile_query("a(b", regex=True)
+
+    def test_gallery_uses_literal_queries_and_keeps_alternatives(self):
+        rows = [dict(id=str(i), title=title, pattern="pipeline", venue="iclr", year=2025)
+                for i, title in enumerate(["C language", "C++", "a(b", "retrieval"])]
+        for query, expected in [("C++", ["1"]), ("a(b", ["2"]), ("C++|retrieval", ["1", "3"])]:
+            with self.subTest(query=query), patch.object(gallery, "figures", return_value=rows):
+                stream = io.StringIO()
+                with contextlib.redirect_stdout(stream):
+                    gallery.search(SimpleNamespace(query=query, pattern=None, venue=None, min_year=2024, n=10))
+                self.assertEqual([line.split()[0] for line in stream.getvalue().splitlines()], expected)
+
+    def test_missing_pool_cli_gives_recovery_without_traceback(self):
+        with tempfile.TemporaryDirectory() as scratch:
+            missing = Path(scratch) / "not built.gz"
+            for command in ["search", "stats"]:
+                result = subprocess.run([sys.executable, "-X", "utf8", str(paper_pool.ROOT / "tools/paper_pool.py"),
+                                         command, "a(b", "--pool", str(missing)], capture_output=True, text=True,
+                                        encoding="utf-8", timeout=20)
+                self.assertNotEqual(result.returncode, 0)
+                self.assertIn("fetch", result.stderr)
+                self.assertIn("build", result.stderr)
+                self.assertIn(str(missing), result.stderr)
+                self.assertNotIn("Traceback", result.stderr)
+                self.assertFalse(missing.exists())
+
+    def test_upstream_mean_std_pair_is_not_averaged(self):
+        # Official paperlists/iclr/iclr2024.json, id 0074qaufB6.
+        scores = [1, 3, 5]
+        summary = [3.0, 1.632993161855452]
+        self.assertEqual(summary[0], statistics.mean(scores))
+        self.assertAlmostEqual(summary[1], statistics.pstdev(scores))
+        self.assertEqual(paper_pool.mean_rating({"rating_avg": summary}), 3.0)
+        self.assertIsNone(paper_pool.mean_rating({"rating_avg": ["N/A", 5]}))
+
 if __name__=='__main__': unittest.main()
diff --git a/tests/test_visual_batch.py b/tests/test_visual_batch.py
index b9aeeb5..92b40a6 100644
--- a/tests/test_visual_batch.py
+++ b/tests/test_visual_batch.py
@@ -40,6 +40,7 @@ class BatchTests(unittest.TestCase):
         self.fake('text'); result=self.run_batch()
         self.assertEqual(result.returncode,1,result.stdout+result.stderr)
         self.assertFalse((self.figure/'.imagegen-prompt.sha256').exists())
+        self.assertFalse((self.figure/'.imagegen-active').exists())
     def test_valid_images_skip_then_changed_reference_regenerates(self):
         self.fake();ref=self.root/'reference.png';ref.write_bytes(self.png)
         self.assertEqual(self.run_batch('--reference',str(ref).replace('\\','/')).returncode,0)
@@ -55,6 +56,7 @@ class BatchTests(unittest.TestCase):
             self.fake(mode); result=self.run_batch()
             self.assertEqual(result.returncode,1,result.stdout+result.stderr)
             self.assertFalse((self.figure/'.imagegen-prompt.sha256').exists())
+            self.assertFalse((self.figure/'.imagegen-active').exists())
         self.fake();self.assertEqual(self.run_batch().returncode,0)
     def test_corrupted_cached_candidate_is_not_skipped(self):
         self.fake();self.assertEqual(self.run_batch().returncode,0)
@@ -68,4 +70,52 @@ class BatchTests(unittest.TestCase):
         backup=next(self.figure.glob('.imagegen-previous.*'))
         self.assertTrue((backup/'run.log').exists())
 
+    def test_lock_records_owner_and_success_cleans_lock(self):
+        self.fake()
+        self.mock.write_text(self.mock.read_text(encoding='utf-8').replace(
+            'printf "run\\n" >> calls.txt',
+            'cp .imagegen-active/owner.txt owner-observed.txt\nprintf "run\\n" >> calls.txt'), encoding='utf-8')
+        result=self.run_batch()
+        self.assertEqual(result.returncode,0,result.stdout+result.stderr)
+        observed=(self.figure/'owner-observed.txt').read_text(encoding='utf-8')
+        self.assertRegex(observed,r'pid=[0-9]+')
+        self.assertIn('host=',observed)
+        self.assertIn('started_utc=',observed)
+        self.assertFalse((self.figure/'.imagegen-active').exists())
+    def test_legacy_lock_reports_manual_recovery_and_stays_intact(self):
+        self.fake();lock=self.figure/'.imagegen-active';lock.mkdir()
+        result=self.run_batch()
+        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
+        self.assertIn('owner metadata unavailable',result.stderr)
+        self.assertIn('child processes',result.stderr)
+        self.assertIn('rmdir --',result.stderr)
+        self.assertTrue(lock.is_dir())
+        self.assertFalse((self.figure/'calls.txt').exists())
+    def test_unknown_owner_is_not_automatically_reclaimed(self):
+        self.fake();lock=self.figure/'.imagegen-active';lock.mkdir()
+        metadata='pid=999999999\nhost=another-host\nstarted_utc=2000-01-01T00:00:00Z\n'
+        (lock/'owner.txt').write_text(metadata,encoding='utf-8')
+        result=self.run_batch()
+        self.assertEqual(result.returncode,1,result.stdout+result.stderr)
+        self.assertIn('pid=999999999',result.stderr)
+        self.assertIn('another-host',result.stderr)
+        self.assertEqual((lock/'owner.txt').read_text(encoding='utf-8'),metadata)
+        self.assertFalse((self.figure/'calls.txt').exists())
+    def test_manual_recovery_commands_handle_spaces_and_allow_retry(self):
+        self.fake()
+        renamed=self.root/"figure ' space";self.figure.rename(renamed);self.figure=renamed
+        lock=self.figure/'.imagegen-active';lock.mkdir()
+        (lock/'owner.txt').write_text('pid=999999999\nhost=test-fixture\n',encoding='utf-8')
+        result=self.run_batch()
+        commands=[line.strip() for line in result.stderr.splitlines()
+                  if line.startswith('  rm -f -- ') or line.startswith('  rmdir -- ')]
+        self.assertEqual(len(commands),2,result.stderr)
+        # The fixture has no owner process. Execute only the emitted recovery commands.
+        cleanup=subprocess.run([str(BASH),'-c','\n'.join(commands)],capture_output=True,text=True)
+        self.assertEqual(cleanup.returncode,0,cleanup.stderr)
+        self.assertFalse(lock.exists())
+        retry=self.run_batch()
+        self.assertEqual(retry.returncode,0,retry.stdout+retry.stderr)
+        self.assertFalse(lock.exists())
+
 if __name__=='__main__': unittest.main()
diff --git a/tests/test_visual_regressions.py b/tests/test_visual_regressions.py
index 18489a3..23f3706 100644
--- a/tests/test_visual_regressions.py
+++ b/tests/test_visual_regressions.py
@@ -18,7 +18,8 @@ ROOT = Path(__file__).resolve().parents[1]
 def load(name):
     spec = importlib.util.spec_from_file_location(name, ROOT / 'tools' / (name + '.py'))
     module = importlib.util.module_from_spec(spec)
-    spec.loader.exec_module(module)
+    with patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
+        spec.loader.exec_module(module)
     return module
 
 class VisualRegressionTests(unittest.TestCase):
@@ -50,10 +51,35 @@ class VisualRegressionTests(unittest.TestCase):
     def test_fig_qa_reports_two_images_and_unknown_font(self):
         pdf = self.make_pdf('valid.pdf', [pymupdf.Rect(100,100,300,200),pymupdf.Rect(100,300,300,400)])
         result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 2)
-        self.assertEqual(result.returncode,0,result.stderr)
+        self.assertEqual(result.returncode,2,result.stderr)
         report = json.loads(result.stdout)
+        self.assertEqual(report["status"], "needs_review")
+        self.assertEqual(len(report["needs_review"]), 2)
         self.assertEqual(len(report['figures']),2)
         self.assertEqual(len(report['notes']),2)
+    def test_fig_qa_raster_with_extractable_label_still_needs_review(self):
+        pdf = self.make_pdf('mixed.pdf', [pymupdf.Rect(100,100,300,200)])
+        with pymupdf.open(pdf) as document:
+            document[0].insert_text((110,130), 'Readable overlay', fontsize=10)
+            document.saveIncr()
+        result = self.run_tool('fig_qa.py', pdf, '--check')
+        report = json.loads(result.stdout)
+        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
+        self.assertEqual(report['figures'][0]['min_font_pt'], 10)
+        self.assertTrue(report['figures'][0]['has_raster'])
+        self.assertTrue(report['needs_review'])
+    def test_fig_qa_readable_vector_passes_without_manual_typography(self):
+        with pymupdf.open() as source:
+            page = source.new_page(width=200, height=100)
+            page.insert_text((20,50), 'Readable vector', fontsize=10)
+            pdf = self.path / 'readable-vector.pdf'
+            with pymupdf.open() as document:
+                page = document.new_page(width=600, height=800)
+                page.show_pdf_page(pymupdf.Rect(100,100,300,200), source, 0)
+                document.save(pdf)
+        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 1)
+        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertEqual(json.loads(result.stdout)['status'], 'passed')
     def test_fig_qa_missing_figure_fails(self):
         pdf = self.make_pdf('missing.pdf', [pymupdf.Rect(100,100,300,200)])
         self.assertEqual(self.run_tool('fig_qa.py',pdf,'--check','--expect-figures',2).returncode,1)
@@ -75,6 +101,67 @@ class VisualRegressionTests(unittest.TestCase):
         qa.write_contact_sheets([Image.new('RGB',(20,20),'blue') for _ in range(7)],self.path)
         self.assertTrue((self.path/'pages_01-06.png').exists())
         self.assertTrue((self.path/'pages_07-07.png').exists())
+    def test_prose_real_negative_results_are_review_candidates_not_failures(self):
+        paragraph = (
+            'We evaluated the same frozen protocol across three model sizes and two data regimes. '
+            'Each comparison used the registered seeds and retained every failed attempt in the denominator. '
+            'The observed effect was present in the high resource condition at all measured scales. '
+            'The effect does not transfer to low-resource settings.'
+        )
+        manuscript = self.path / 'negative-results.tex'
+        manuscript.write_text('\n\n'.join([paragraph] * 3), encoding='utf-8')
+        result = self.run_tool('prose_scan.py', manuscript, '--check')
+        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('3 of 3', result.stdout)
+        self.assertIn('review', result.stdout.lower())
+    def test_prose_potential_disclaimer_remains_visible_for_review(self):
+        manuscript = self.path / 'disclaimer.tex'
+        manuscript.write_text('This observation does not imply a universal guarantee.', encoding='utf-8')
+        result = self.run_tool('prose_scan.py', manuscript, '--check')
+        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
+        self.assertIn('This observation', result.stdout)
+        self.assertIn('review', result.stdout.lower())
+    def test_fig_qa_wide_image_is_detected_and_default_margin_fails(self):
+        pdf = self.make_pdf('wide.pdf', [pymupdf.Rect(10,100,590,390)])
+        result = self.run_tool('fig_qa.py', pdf, '--check')
+        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
+        self.assertEqual(len(json.loads(result.stdout)['figures']), 1)
+    def test_fig_qa_margin_is_configurable_without_ignoring_image(self):
+        pdf = self.make_pdf('narrow-margin.pdf', [pymupdf.Rect(10,100,590,390)])
+        result = self.run_tool('fig_qa.py', pdf, '--check', '--margin-pt', 10, '--expect-figures', 1)
+        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
+        self.assertEqual(json.loads(result.stdout)['fails'], [])
+        self.assertEqual(len(json.loads(result.stdout)['figures']), 1)
+    def test_fig_qa_zero_margin_still_rejects_real_clipping(self):
+        pdf = self.make_pdf('outside-page.pdf', [pymupdf.Rect(-10,100,590,400)])
+        result = self.run_tool('fig_qa.py', pdf, '--check', '--margin-pt', 0)
+        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
+        report = json.loads(result.stdout)
+        self.assertEqual(len(report['figures']), 1)
+        self.assertTrue(any('outside' in fail for fail in report['fails']))
+    def test_fig_qa_rejects_invalid_margin(self):
+        for margin in ['nan', 'inf', '-1']:
+            result = self.run_tool('fig_qa.py', 'unused.pdf', '--margin-pt', margin)
+            self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
+            self.assertIn('finite and nonnegative', result.stderr)
+    def test_fig_qa_wide_vector_is_detected(self):
+        with pymupdf.open() as source:
+            srcpage = source.new_page(width=580, height=200)
+            srcpage.draw_rect(pymupdf.Rect(1,1,579,199), color=(0,0,1))
+            srcpage.insert_text((20,50), 'wide evidence label', fontsize=10)
+            pdf = self.path / 'wide-vector.pdf'
+            with pymupdf.open() as document:
+                page = document.new_page(width=600,height=800)
+                page.show_pdf_page(pymupdf.Rect(10,100,590,300), source, 0)
+                document.save(pdf)
+        result = self.run_tool('fig_qa.py', pdf, '--check')
+        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
+        self.assertEqual(len(json.loads(result.stdout)['figures']), 1)
+    def test_fig_qa_four_images_cannot_satisfy_expect_six(self):
+        pdf = self.make_pdf('four.pdf', [pymupdf.Rect(100,y,300,y+100) for y in [50,220,390,560]])
+        result = self.run_tool('fig_qa.py', pdf, '--check', '--expect-figures', 6)
+        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
+        self.assertIn('found 4 figures, expected 6', json.loads(result.stdout)['fails'])
     def test_prose_ignores_optional_citation_and_figure_paths(self):
         prose = load('prose_scan')
         text = r'Results match \citep[see][p. 2]{robust2024,novel}. \includegraphics[width=0.5\linewidth]{robust/novel.pdf}'
diff --git a/tools/fig_qa.py b/tools/fig_qa.py
index a36e47c..22acbcd 100644
--- a/tools/fig_qa.py
+++ b/tools/fig_qa.py
@@ -11,11 +11,13 @@ from PIL import Image
 PT_TO_MM = 25.4 / 72
 
 
-def sizeable(rect, page):
-    return (
-        60 < rect.width < page.rect.width * 0.95
-        and 24 < rect.height < page.rect.height * 0.95
-    )
+def sizeable(rect, page, *, embedded=False):
+    if rect.width <= 60 or rect.height <= 24:
+        return False
+    # Explicit embedded images/forms remain measurable even when near-full-page.
+    # The upper bound is only a heuristic for unstructured drawing clusters.
+    return embedded or (rect.width < page.rect.width * 0.95
+                        and rect.height < page.rect.height * 0.95)
 
 
 def vector_form_boxes(page):
@@ -28,7 +30,7 @@ def vector_form_boxes(page):
     for _, _, invoker, bounds in xobjects:
         if invoker == 0:
             rect = pymupdf.Rect(bounds) * page.transformation_matrix
-            if sizeable(rect, page) and not any(rect in outer for outer in boxes):
+            if sizeable(rect, page, embedded=True) and not any(rect in outer for outer in boxes):
                 boxes.append(rect)
     drawings = page.get_drawings(extended=True)
     for group, clip in zip(drawings, drawings[1:]):
@@ -39,7 +41,7 @@ def vector_form_boxes(page):
         rect = pymupdf.Rect(group["rect"])
         # A figure imported as a Form XObject has a group and clipping path
         # at the embedded size. Internal drawing clips omit the outer padding.
-        if rect != clip["scissor"] or not sizeable(rect, page):
+        if rect != clip["scissor"] or not sizeable(rect, page, embedded=True):
             continue
         if any(rect in outer for outer in boxes):
             continue
@@ -52,7 +54,7 @@ def page_figure_boxes(page):
     boxes = [("vector", "form", rect) for rect in forms]
     for image in page.get_image_info():
         rect = pymupdf.Rect(image["bbox"])
-        if sizeable(rect, page) and not any(rect in form for form in forms):
+        if sizeable(rect, page, embedded=True) and not any(rect in form for form in forms):
             boxes.append(("image", "image", rect))
     if not boxes:
         # Direct page drawings have no embedded canvas from which to measure
@@ -94,11 +96,15 @@ def main():
     parser.add_argument("--min-pt", type=float, default=8)
     parser.add_argument("--width-mm", type=float, help="expected embedded width for all figures")
     parser.add_argument("--expect-figures", type=int)
-    parser.add_argument("--check", action="store_true", help="exit nonzero when the report lists failures")
+    parser.add_argument("--margin-pt", type=float, default=20,
+                        help="minimum distance from the page edge; outside-page clipping always fails")
+    parser.add_argument("--check", action="store_true", help="exit 1 for failures, 2 for typography needing manual review, otherwise 0")
     args = parser.parse_args()
     for option, value in (("--min-pt", args.min_pt), ("--width-mm", args.width_mm)):
         if value is not None and (not math.isfinite(value) or value <= 0):
             parser.error(f"{option} must be finite and greater than zero")
+    if not math.isfinite(args.margin_pt) or args.margin_pt < 0:
+        parser.error("--margin-pt must be finite and nonnegative")
     if args.expect_figures is not None and args.expect_figures < 0:
         parser.error("--expect-figures cannot be negative")
 
@@ -109,27 +115,37 @@ def main():
         report = {
             "pdf": str(args.pdf), "pages": len(document),
             "page_size_mm": [round(value * PT_TO_MM, 1) for value in (document[0].rect.width, document[0].rect.height)],
-            "figures": [], "fails": [], "notes": [],
+            "margin_pt": args.margin_pt,
+            "figures": [], "fails": [], "notes": [], "needs_review": [],
         }
         for number, page in enumerate(document, start=1):
             pixmap = page.get_pixmap(dpi=60)
             thumbs.append(Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples))
+            raster_boxes = [pymupdf.Rect(item["bbox"]) for item in page.get_image_info()]
             for kind, source, rect in page_figure_boxes(page):
                 minimum, spans = min_font_in(page, rect)
                 width_mm = rect.width * PT_TO_MM
+                # Extractable labels do not certify text inside a bitmap in the same figure.
+                has_raster = any(rect.intersects(box) for box in raster_boxes)
                 report["figures"].append({
                     "page": number, "kind": kind, "source": source,
                     "width_mm": round(width_mm, 1), "height_mm": round(rect.height * PT_TO_MM, 1),
                     "min_font_pt": minimum, "n_text_spans": spans,
+                    "has_raster": has_raster,
                 })
                 location = f"p{number} {kind}"
-                if minimum is None:
-                    report["notes"].append(f"{location}: no extractable text; visually verify typography")
-                elif minimum < args.min_pt:
+                if minimum is None or has_raster:
+                    reason = "contains raster content" if has_raster else "no extractable text"
+                    message = f"{location}: {reason}; typography requires manual review"
+                    report["notes"].append(message)
+                    report["needs_review"].append(message)
+                if minimum is not None and minimum < args.min_pt:
                     report["fails"].append(f"{location}: min font {minimum:g}pt < {args.min_pt:g}pt")
-                if (rect.x0 < page.rect.x0 + 20 or rect.x1 > page.rect.x1 - 20
-                        or rect.y0 < page.rect.y0 + 20 or rect.y1 > page.rect.y1 - 20):
-                    report["fails"].append(f"{location}: figure touches page margin (possible clipping)")
+                if not page.rect.contains(rect):
+                    report["fails"].append(f"{location}: figure extends outside page bounds (clipping)")
+                elif (rect.x0 < page.rect.x0 + args.margin_pt or rect.x1 > page.rect.x1 - args.margin_pt
+                        or rect.y0 < page.rect.y0 + args.margin_pt or rect.y1 > page.rect.y1 - args.margin_pt):
+                    report["fails"].append(f"{location}: figure is within {args.margin_pt:g}pt of page edge")
                 if args.width_mm is not None:
                     if source == "drawing cluster":
                         report["fails"].append(f"{location}: cannot measure exact width of a drawing cluster")
@@ -138,11 +154,12 @@ def main():
     if args.expect_figures is not None and len(report["figures"]) != args.expect_figures:
         report["fails"].append(f"found {len(report['figures'])} figures, expected {args.expect_figures}")
 
+    report["status"] = "failed" if report["fails"] else ("needs_review" if report["needs_review"] else "passed")
     write_contact_sheets(thumbs, out)
     result = json.dumps(report, indent=2, ensure_ascii=False)
     (out / "qa.json").write_text(result + "\n", encoding="utf-8")
     print(result)
-    return int(args.check and bool(report["fails"]))
+    return (1 if report["fails"] else 2 if report["needs_review"] else 0) if args.check else 0
 
 
 if __name__ == "__main__":
diff --git a/tools/gallery.py b/tools/gallery.py
index df5dbc5..87c1bfd 100644
--- a/tools/gallery.py
+++ b/tools/gallery.py
@@ -7,12 +7,19 @@ Used by ba-figure step 1: pick a few reference figures of the right pattern befo
   python tools/gallery.py fetch <id> [<id> ...] [--out DIR]     # download images (not committed; cached)
   python tools/gallery.py patterns                               # counts per visual pattern
 
+Queries use literal keyword alternatives separated by |. Add --regex for regular expressions.
+
 Patterns: teaser, architecture, conceptual, pipeline, framework, taxonomy.
 """
-import argparse, hashlib, json, re, sys, urllib.request
+import argparse, hashlib, json, sys, urllib.request
 from collections import Counter
 from pathlib import Path
 
+if __package__:
+    from .paper_pool import compile_query
+else:
+    from paper_pool import compile_query
+
 ROOT = Path(__file__).resolve().parent.parent
 FIGS = ROOT / "third_party" / "topconf-gallery" / "data" / "figures.json"
 SELECTED = ROOT / "third_party" / "topconf-gallery" / "data" / "selected.json"
@@ -25,7 +32,7 @@ def figures():
 
 
 def search(a):
-    pat = re.compile(a.query, re.I)
+    pat = compile_query(a.query, getattr(a, "regex", False))
     hits = [f for f in figures() if pat.search(f["title"])
             and (not a.pattern or f["pattern"] == a.pattern)
             and (not a.venue or f["venue"] == a.venue) and f["year"] >= a.min_year]
@@ -62,7 +69,7 @@ def patterns(_):
 
 def main():
     ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
-    p = sub.add_parser("search"); p.add_argument("query"); p.add_argument("--pattern"); p.add_argument("--venue")
+    p = sub.add_parser("search"); p.add_argument("query", help="literal keywords separated by |; use --regex for a regular expression"); p.add_argument("--regex", action="store_true"); p.add_argument("--pattern"); p.add_argument("--venue")
     p.add_argument("--min-year", type=int, default=2023); p.add_argument("-n", type=int, default=12)
     p = sub.add_parser("fetch"); p.add_argument("ids", nargs="+"); p.add_argument("--out")
     sub.add_parser("patterns")
diff --git a/tools/imagegen_batch.sh b/tools/imagegen_batch.sh
index 9a85b3d..10c179a 100755
--- a/tools/imagegen_batch.sh
+++ b/tools/imagegen_batch.sh
@@ -97,10 +97,41 @@ run_figure() (
   fi
   lock=.imagegen-active
   if ! mkdir "$lock" 2>/dev/null; then
-    echo "$directory: could not acquire figure lock ($lock)" >&2
+    echo "$directory: could not acquire figure lock ($PWD/$lock)" >&2
+    if [[ -d $lock ]]; then
+      if [[ -r $lock/owner.txt ]]; then
+        echo 'Recorded owner (diagnostic only; do not infer inactivity from PID alone):' >&2
+        cat -- "$lock/owner.txt" >&2
+      else
+        echo 'owner metadata unavailable (legacy lock or interrupted acquisition).' >&2
+      fi
+      echo 'Check the recorded host, batch process and Codex child processes. No lock was removed.' >&2
+      echo 'Only after confirming no task is using this figure directory, recover in Bash with:' >&2
+      printf '  rm -f -- %q\n' "$PWD/$lock/owner.txt" >&2
+      printf '  rmdir -- %q\n' "$PWD/$lock" >&2
+      echo 'Then rerun the original command. Leave the lock intact if ownership is uncertain.' >&2
+    else
+      echo 'Lock directory could not be created; check the path and write permissions.' >&2
+    fi
+    exit 1
+  fi
+  cleanup_lock() {
+    result=$?
+    if ! rm -f -- "$lock/owner.txt" || ! rmdir -- "$lock"; then
+      echo "$directory: could not clean owned lock; inspect $PWD/$lock before retrying." >&2
+      [[ $result -ne 0 ]] || result=1
+    fi
+    exit "$result"
+  }
+  trap cleanup_lock EXIT
+  # BASHPID identifies this per-figure subshell; it is diagnostic, not a lease.
+  owner_pid=${BASHPID:-$$}
+  owner_host=$(hostname 2>/dev/null || printf 'unknown')
+  owner_started=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || printf 'unknown')
+  if ! printf 'pid=%s\nhost=%s\nstarted_utc=%s\n' "$owner_pid" "$owner_host" "$owner_started" > "$lock/owner.txt"; then
+    echo "$directory: could not record lock owner." >&2
     exit 1
   fi
-  trap 'rmdir -- "$lock"' EXIT
   # The same prompt with a changed reference must produce a fresh candidate set.
   reference_hashes=()
   for reference in "${references[@]}"; do
diff --git a/tools/install.sh b/tools/install.sh
index 157218f..b8be737 100755
--- a/tools/install.sh
+++ b/tools/install.sh
@@ -10,7 +10,15 @@
 set -euo pipefail
 # Git Bash launched from Windows can otherwise pick up Windows sort/find.
 case "$(uname -s)" in
-  MINGW*|MSYS*) export PATH="$(dirname "$BASH"):$PATH" ;;
+  MINGW*|MSYS*)
+    export PATH="$(dirname "$BASH"):$PATH"
+    # Git Bash otherwise silently copies directories when native links are unavailable.
+    msys_options=()
+    for option in ${MSYS:-}; do
+      case "$option" in winsymlinks:*) ;; *) msys_options+=("$option") ;; esac
+    done
+    export MSYS="${msys_options[*]} winsymlinks:nativestrict"
+    ;;
 esac
 ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
 PROJECT="" PROFILE="$ROOT/profiles/default.sh" DRY=false INIT=false
@@ -43,40 +51,60 @@ for array_name in ARIS_SKILLS LINK_DIRS; do
   [[ "$declaration" == "declare -a "* ]] || usage_error "$array_name 必须是数组"
 done
 [ "${#ARIS_SKILLS[@]}" -gt 0 ] || usage_error "ARIS_SKILLS 不能为空"
+if command -v cygpath >/dev/null 2>&1; then PROJECT="$(cygpath -u "$PROJECT")"; fi
 [ ! -e "$PROJECT" ] || [ -d "$PROJECT" ] || usage_error "项目路径不是目录：$PROJECT"
-if $DRY && [ ! -e "$PROJECT" ]; then
+if [ ! -e "$PROJECT" ]; then
   case "$PROJECT" in /*|[A-Za-z]:/*) ;; *) PROJECT="$PWD/$PROJECT" ;; esac
 else
-  $DRY || mkdir -p -- "$PROJECT"
   PROJECT="$(cd -- "$PROJECT" && pwd)"
 fi
 SK="$PROJECT/.claude/skills"
 run() { if $DRY; then echo "(dry-run) $*"; else "$@"; fi; }
 
-link() {  # link <src_dir>
+link_conflicts=0
+check_link() {  # check_link <src_dir>; preflight must not mutate the project.
   local src="$1" name; name="$(basename "$src")"
   [ -f "$src/SKILL.md" ] || [ "$name" = "ccf-common" ] || [ "$name" = "ccf-latex-templates" ] || return 0
   local dst="$SK/$name"
   if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return 0; fi
-  if [ -e "$dst" ] || [ -L "$dst" ]; then echo "skip $name: $dst exists and is not BigAuto's link" >&2; return 0; fi
+  if [ -e "$dst" ] || [ -L "$dst" ]; then
+    echo "安装冲突：$name 的目标不是本仓库链接：$dst；请核对并保留已有内容。" >&2
+    link_conflicts=$((link_conflicts + 1))
+  fi
+}
+for d in "$ROOT"/skills/*/; do check_link "${d%/}"; done
+for pat in "${LINK_DIRS[@]}"; do for d in "$ROOT"/$pat; do [ ! -d "$d" ] || check_link "$d"; done; done
+if [ "$link_conflicts" -gt 0 ]; then
+  echo "安装取消：发现 $link_conflicts 个 skill 冲突，尚未写入项目或更改 root 指针。" >&2
+  exit 1
+fi
+
+link() {  # link <src_dir>; recheck in case the target changed after preflight.
+  local src="$1" name; name="$(basename "$src")"
+  [ -f "$src/SKILL.md" ] || [ "$name" = "ccf-common" ] || [ "$name" = "ccf-latex-templates" ] || return 0
+  local dst="$SK/$name"
+  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then return 0; fi
+  if [ -e "$dst" ] || [ -L "$dst" ]; then
+    echo "安装冲突：预检后目标发生变化，未覆盖：$dst" >&2; exit 1
+  fi
   run ln -s "$src" "$dst"; echo "link $name"
 }
 
-run mkdir -p "$SK" "$PROJECT/.bigauto"
-$DRY || printf '%s\n' "$ROOT" > "$PROJECT/.bigauto/root"
-echo "== BigAuto skills"
-for d in "$ROOT"/skills/*/; do link "${d%/}"; done
-echo "== upstream skills"
-for pat in "${LINK_DIRS[@]}"; do for d in "$ROOT"/$pat; do [ -d "$d" ] && link "$d"; done; done
-echo "== ARIS (${#ARIS_SKILLS[@]} skills via install_aris.sh)"
 aris_scratch="$(mktemp -d)"
 aris_runner="$aris_scratch/install_aris.sh"
 aris_project="$PROJECT"
-trap 'rm -f -- "$aris_runner"; if [ -d "$aris_scratch/project" ]; then rmdir -- "$aris_scratch/project"; fi; rmdir -- "$aris_scratch"' EXIT
-if $DRY && [ ! -d "$PROJECT" ]; then
+trap 'rm -f -- "$aris_runner" "$aris_scratch/probe-link" "$aris_scratch/probe-source" "$aris_scratch/preflight.log"; if [ -d "$aris_scratch/project" ]; then rmdir -- "$aris_scratch/project"; fi; rmdir -- "$aris_scratch"' EXIT
+if ! $DRY; then
+  printf 'link capability probe\n' > "$aris_scratch/probe-source"
+  if ! ln -s "$aris_scratch/probe-source" "$aris_scratch/probe-link" || [ ! -L "$aris_scratch/probe-link" ]; then
+    echo "安装取消：无法创建真正的符号链接；Windows 请检查开发者模式或符号链接权限。项目尚未写入；探测位置：$aris_scratch/probe-link" >&2
+    exit 1
+  fi
+fi
+if [ ! -d "$PROJECT" ]; then
   aris_project="$aris_scratch/project"
   mkdir -- "$aris_project"
-  printf '(dry-run) ARIS previews a new project at %s using an empty temporary directory\n' "$PROJECT"
+  printf '(preflight) ARIS checks a new project at %s using an empty temporary directory\n' "$PROJECT"
 fi
 # ARIS records a user-wide fallback pointer even for a project install, and
 # its dry run creates a project lock. Keep the local manifest and real install
@@ -90,9 +118,26 @@ if ! awk '
   echo "Cannot prepare the project-local ARIS installer. Check the vendored installer integration." >&2
   exit 1
 fi
-ARIS_ARGS=("$aris_project" --skills "$(IFS=,; echo "${ARIS_SKILLS[*]}")" --platform claude --aris-repo "$ROOT/third_party/aris" --no-doc --quiet)
-$DRY && ARIS_ARGS+=(--dry-run)
-"$BASH" "$aris_runner" "${ARIS_ARGS[@]}" </dev/null
+ARIS_ARGS=("$aris_project" --skills "$(IFS=,; echo "${ARIS_SKILLS[*]}")" --platform claude --aris-repo "$ROOT/third_party/aris" --no-doc)
+# Let ARIS resolve dependencies and detect its own conflicts before any project writes.
+if ! "$BASH" "$aris_runner" "${ARIS_ARGS[@]}" --dry-run </dev/null > "$aris_scratch/preflight.log" 2>&1; then
+  cat "$aris_scratch/preflight.log" >&2
+  echo "安装取消：ARIS 预检未通过，尚未写入项目或更改 root 指针。" >&2
+  exit 1
+fi
+$DRY && cat "$aris_scratch/preflight.log"
+
+run mkdir -p "$SK" "$PROJECT/.bigauto"
+$DRY || printf '%s\n' "$ROOT" > "$PROJECT/.bigauto/root"
+echo "== BigAuto skills"
+for d in "$ROOT"/skills/*/; do link "${d%/}"; done
+echo "== upstream skills"
+for pat in "${LINK_DIRS[@]}"; do for d in "$ROOT"/$pat; do [ ! -d "$d" ] || link "$d"; done; done
+echo "== ARIS (${#ARIS_SKILLS[@]} skills via install_aris.sh)"
+if ! $DRY; then
+  ARIS_ARGS[0]="$PROJECT"
+  "$BASH" "$aris_runner" "${ARIS_ARGS[@]}" --quiet </dev/null
+fi
 
 if $INIT; then
   echo "== scaffold project"
diff --git a/tools/paper_pool.py b/tools/paper_pool.py
index a69a170..6d79448 100644
--- a/tools/paper_pool.py
+++ b/tools/paper_pool.py
@@ -13,6 +13,8 @@ recorded through the ba-topic and ba-survey workflows.
       [--status oral,spotlight] [--source paperlists] [--pool FILE] [-n 30]
   python tools/paper_pool.py stats "keyword[|keyword]" [--pool FILE]
 
+Queries use literal keyword alternatives separated by |. Add --regex for regular expressions.
+
 Personal fields such as emails, gender, ORCID, affiliations, and author lists are not
 kept in the normalized pool.
 """
@@ -52,8 +54,8 @@ SOURCES = {
     "papers.cool": "current-paper discovery through arXiv category and time views",
     "arxiv": "primary-preprint verification, IDs, abstracts, and PDFs via aris:arxiv",
 }
-TIER = {"oral": 3, "outstanding": 3, "best": 3, "spotlight": 2, "poster": 1,
-        "technical": 1, "findings": 1, "long": 1, "short": 1, "accept": 1}
+TIER = {"oral": 3, "outstanding": 3, "best": 3, "spotlight": 2, "highlight": 2, "poster": 1,
+        "technical": 1, "findings": 1, "finding": 1, "long": 1, "short": 1, "accept": 1}
 
 
 def years(spec):
@@ -166,11 +168,52 @@ def fetch(args):
             print("fetched", out.name, f"{len(data)/1e6:.1f}MB", f"via {source}")
 
 
+def status_info(status):
+    """Return a decision and affirmative presentation labels, never infer acceptance from silence."""
+    s = text_value(status).strip().lower()
+    s = re.sub(r"[-_]", " ", s)
+    # Negated distinctions and nominations are not presentation decisions.
+    s = re.sub(r"\b(?:not|non|no)\s+(?:selected\s+for\s+)?(?:oral|spotlight|highlight|poster|best|outstanding|technical|findings?|long|short|rejected?)\b", "", s)
+    if re.search(r"\bwithdraw(?:n|al)?\b", s):
+        return "withdrawn", set()
+    if re.search(r"\b(?:reject(?:ed|ion)?|desk\s+reject(?:ed|ion)?|not\s+accept(?:ed)?)\b", s):
+        return "rejected", set()
+    if re.search(r"\b(?:submitted|under\s+review|pending|awaiting)\b", s):
+        return "unknown", set()
+    labels = {key for key in TIER if re.search(
+        r"\b" + key + (r"(?:ed)?" if key == "accept" else "")
+        + r"\b(?!\s+(?:nominat\w*|candidate|consideration)\b)", s)}
+    return ("accepted", labels) if labels else ("unknown", set())
+
+
 def tier(status):
-    s = (status or "").lower()
-    if "reject" in s or "withdraw" in s or "desk" in s:
+    decision, labels = status_info(status)
+    if decision in {"rejected", "withdrawn"}:
         return 0
-    return next((t for k, t in TIER.items() if k in s), 1)
+    return max((TIER[label] for label in labels), default=None)
+
+
+def record_tier(record):
+    status_tier = tier(record.get("status"))
+    # Awards may elevate an accepted paper, but cannot override a rejection,
+    # withdrawal, or an unknown decision (including legacy pool tier values).
+    if status_tier is None or status_tier == 0:
+        return status_tier
+    return max(status_tier, tier(record.get("award")) or 0)
+
+
+def status_matches(status, requested):
+    decision, labels = status_info(status)
+    aliases = {"accept": "accepted", "reject": "rejected", "withdraw": "withdrawn"}
+    for name in requested:
+        if aliases.get(name, name) == decision:
+            return True
+        if decision == "accepted" and name in labels:
+            return True
+        # Preserve exact queries for upstream labels such as Submitted.
+        if name == text_value(status).strip().lower():
+            return True
+    return False
 
 
 def mean_rating(r):
@@ -181,8 +224,8 @@ def mean_rating(r):
                 v = json.loads(v)
             except ValueError:
                 continue
-        # Upstream averages may be scalars or metric lists; preserve the first
-        # metric convention instead of averaging unrelated review dimensions.
+        # Paper Copilot rating_avg is [mean, std] in ICLR 2024 records,
+        # not per-reviewer ratings. Never average the summary components.
         if isinstance(v, list):
             v = v[0] if v else None
         if isinstance(v, bool):
@@ -234,7 +277,6 @@ def write_pool(cache, fo):
             status = text_value(r.get("status", ""))
             award = text_value(r.get("award", ""))
             rating = mean_rating(r)
-            status_tier = tier(status)
             reviewers = r.get("reviewers") or ""
             if isinstance(reviewers, list):
                 n_reviews = len(reviewers)
@@ -248,7 +290,7 @@ def write_pool(cache, fo):
                 "title": text_value(r.get("title", "")).strip(),
                 "status": status,
                 "award": award,
-                "tier": max(status_tier, tier(award)) if status_tier else 0,
+                "tier": record_tier({"status": status, "award": award}),
                 "track": text_value(r.get("track", "")),
                 "area": text_value(r.get("primary_area", "")),
                 "keywords": text_value(r.get("keywords", "")),
@@ -294,7 +336,7 @@ def gallery_fallback(fo, seen, have):
             status = (r.get("accept_tier") or r.get("award") or "Accept").strip() or "Accept"
             rec = {"venue": v, "venue_name": VENUE_LABELS.get(v, v.upper()), "year": year,
                    "id": r.get("id", ""), "title": r.get("title", "").strip(), "status": status,
-                   "award": r.get("award", ""), "tier": max(1, tier(status)), "track": "main", "area": "",
+                   "award": r.get("award", ""), "tier": record_tier({"status": status, "award": r.get("award", "")}), "track": "main", "area": "",
                    "keywords": "", "tldr": "", "abstract": "", "rating": None, "n_reviews": 0,
                    "quality_signal": "venue_status", "url": r.get("page", ""), "source": "gallery-pool"}
             if rec["title"] and record_key(rec) not in seen:
@@ -307,26 +349,44 @@ def gallery_fallback(fo, seen, have):
 
 
 def load(pool=None):
-    with gzip.open(pool or POOL, "rt", encoding="utf-8") as f:
+    path = Path(pool or POOL)
+    if not path.is_file():
+        raise SystemExit(f"Paper pool missing: {path}. Run `python tools/paper_pool.py fetch --venues core` "
+                         f"then `python tools/paper_pool.py build --output \"{path}\"`.")
+    with gzip.open(path, "rt", encoding="utf-8") as f:
         for line in f:
-            yield json.loads(line)
+            record = json.loads(line)
+            record["tier"] = record_tier(record)
+            yield record
+
+
+def compile_query(query, regex=False):
+    """Keywords are literal; a vertical bar separates alternatives unless --regex is explicit."""
+    if not regex:
+        return re.compile("|".join(re.escape(term) for term in query.split("|")), re.I)
+    try:
+        return re.compile(query, re.I)
+    except re.error as exc:
+        raise SystemExit(f"Invalid --regex query: {exc}. Remove --regex to search literal keywords.") from None
 
 
 def match(rec, pat):
     text = " ".join([rec.get("title", ""), rec.get("keywords", ""), rec.get("area", ""),
                       rec.get("tldr", ""), rec.get("abstract", "")])
-    return re.search(pat, text, re.I) is not None
+    compiled = compile_query(pat) if isinstance(pat, str) else pat
+    return compiled.search(text) is not None
 
 
 def search(args):
+    pat = compile_query(args.query, getattr(args, "regex", False))
     st = {s.strip().lower() for s in args.status.split(",") if s.strip()}
     vf = venue_filter(args.venue)
     sf = venue_filter(args.source)
-    hits = [r for r in load(args.pool) if match(r, args.query)
+    hits = [r for r in load(args.pool) if match(r, pat)
             and (not vf or r.get("venue") in vf) and (not args.year or r["year"] == args.year)
             and (not sf or r.get("source") in sf)
-            and (not st or any(s in r["status"].lower() for s in st))]
-    hits.sort(key=lambda r: (r["tier"], r["rating"] or 0, r["year"]), reverse=True)
+            and (not st or status_matches(r["status"], st))]
+    hits.sort(key=lambda r: (r["tier"] if r["tier"] is not None else -1, r["rating"] or 0, r["year"]), reverse=True)
     for r in hits[:args.n]:
         rating = r['rating'] if r['rating'] is not None else '-'
         print(f"[{r['venue']}{r['year']} {r.get('source', '-')} {r['status']:<9} {rating:>4}] {r['title']}  {r['url']}")
@@ -334,16 +394,20 @@ def search(args):
 
 
 def stats(args):
+    pat = compile_query(args.query, getattr(args, "regex", False))
     g = defaultdict(list)
     for r in load(args.pool):
-        if match(r, args.query):
+        if match(r, pat):
             g[(r["venue"], r["year"])].append(r)
-    print("venue year  total  accepted  oral+spot  mean_rating(accepted)  mean_rating(rejected)")
+    print("venue year  total  accepted  oral+spot  rejected  withdrawn  unknown  mean_rating(accepted)  mean_rating(rejected)")
     for (v, y), rs in sorted(g.items()):
-        acc = [r for r in rs if r["tier"] > 0]; rej = [r for r in rs if r["tier"] == 0]
-        top = [r for r in rs if r["tier"] >= 2]
+        groups = defaultdict(list)
+        for r in rs:
+            groups[status_info(r.get("status"))[0]].append(r)
+        acc, rej = groups["accepted"], groups["rejected"]
+        top = [r for r in acc if status_info(r.get("status"))[1] & {"oral", "spotlight"}]
         mr = lambda xs: f"{statistics.mean([r['rating'] for r in xs if r['rating'] is not None]):.2f}" if any(r["rating"] is not None for r in xs) else "-"
-        print(f"{v:5s} {y}  {len(rs):5d}  {len(acc):8d}  {len(top):9d}  {mr(acc):>21}  {mr(rej):>21}")
+        print(f"{v:5s} {y}  {len(rs):5d}  {len(acc):8d}  {len(top):9d}  {len(rej):8d}  {len(groups['withdrawn']):9d}  {len(groups['unknown']):7d}  {mr(acc):>21}  {mr(rej):>21}")
 
 
 def list_venues(_args):
@@ -365,10 +429,10 @@ def main():
     p = sub.add_parser("fetch"); p.add_argument("--venues", default="core"); p.add_argument("--years", default="2023-2026")
     p.add_argument("--cache", type=Path, default=CACHE)
     p = sub.add_parser("build"); p.add_argument("--cache", type=Path, default=CACHE); p.add_argument("--output", type=Path, default=POOL)
-    p = sub.add_parser("search"); p.add_argument("query"); p.add_argument("--venue"); p.add_argument("--year", type=int)
+    p = sub.add_parser("search"); p.add_argument("query", help="literal keywords separated by |; use --regex for a regular expression"); p.add_argument("--regex", action="store_true"); p.add_argument("--venue"); p.add_argument("--year", type=int)
     p.add_argument("--status", default=""); p.add_argument("--source", default=""); p.add_argument("-n", type=int, default=30)
     p.add_argument("--pool", type=Path, default=POOL)
-    p = sub.add_parser("stats"); p.add_argument("query"); p.add_argument("--pool", type=Path, default=POOL)
+    p = sub.add_parser("stats"); p.add_argument("query", help="literal keywords separated by |; use --regex for a regular expression"); p.add_argument("--regex", action="store_true"); p.add_argument("--pool", type=Path, default=POOL)
     a = ap.parse_args()
     handlers = {"venues": list_venues, "sources": list_sources, "fetch": fetch, "build": build, "search": search, "stats": stats}
     handlers[a.cmd](a)
diff --git a/tools/prose_scan.py b/tools/prose_scan.py
index 72a7f31..9d09bb0 100644
--- a/tools/prose_scan.py
+++ b/tools/prose_scan.py
@@ -49,7 +49,7 @@ def strip(t):
 def main():
     parser = argparse.ArgumentParser(description=__doc__)
     parser.add_argument("files", nargs="+")
-    parser.add_argument("--check", action="store_true", help="fail on forbidden words or more than two paragraph-tail limitations")
+    parser.add_argument("--check", action="store_true", help="fail on forbidden words; defensive and paragraph-tail matches are review candidates only")
     args = parser.parse_args()
     tot = {}
     limitation_count = 0
@@ -69,13 +69,16 @@ def main():
         for s in sents:
             for pat in DEFENSIVE:
                 if re.search(pat, s, flags=re.I):
-                    print(f"  DEFENSIVE: {s.strip()[:220]}"); break
+                    print(f"  REVIEW CANDIDATE (possible defensive wording): {s.strip()[:220]}"); break
         paras = [p for p in re.split(r"\n\s*\n", t) if len(p.split()) > 40]
         lim = [p for p in paras if re.search(r"(limit|cannot|does not|do not|not (establish|imply|claim))[^.]*\.\s*$", p.strip(), flags=re.I)]
-        print(f"  paragraphs ending with a limitation/negation: {len(lim)} of {len(paras)}")
+        print(f"  paragraph-tail review candidates (not verdicts): {len(lim)} of {len(paras)}")
+        for paragraph in lim:
+            print(f"  REVIEW CANDIDATE (paragraph tail): {paragraph.strip()[-220:]}")
         limitation_count += len(lim)
     print("\nTOTAL FORBID:", tot)
-    return int(args.check and (bool(tot) or limitation_count > 2))
+    print(f"REVIEW CANDIDATES: {limitation_count} paragraph tails; assess claims and evidence before editing.")
+    return int(args.check and bool(tot))
 
 
 if __name__ == "__main__":
