"""Build the English MTR report from recorded results and the PA2 task baseline."""
import csv
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
MTR = ROOT / 'docs/mtr'
EVIDENCE = MTR / 'evidence'
OUT = Path(os.environ.get('PKB_MTR_REPORT_OUTPUT', ROOT / 'reports/MTR_PKB_Semantic_Search.docx'))

with (MTR / 'progress_data.csv').open(encoding='utf-8', newline='') as file:
    tasks = list(csv.DictReader(file))
total = sum(int(task['baseline_estimated_hours']) for task in tasks)
earned = sum(int(task['earned_baseline_hours']) for task in tasks)
remaining = total - earned
percentage = earned / total * 100
planned = [total - sum(int(task['baseline_estimated_hours']) for task in tasks
                       if int(task['baseline_week']) <= week) for week in range(11)]
chart = MTR / 'charts/burndown.png'
fig, (ax, snap) = plt.subplots(1, 2, figsize=(10.5, 4.1), gridspec_kw={'width_ratios':[2.4,1]})
ax.step(range(11), planned, where='post', color='#284c9b', linewidth=2.6, label='PA2 planned remaining')
ax.scatter(range(11), planned, color='#284c9b', s=18)
ax.set(xlabel='PA2 relative week', ylabel='Remaining baseline estimate (person-hours)', xticks=range(11), ylim=(0,360))
ax.grid(axis='y', alpha=.25)
ax.legend(loc='upper right', frameon=False)
ax.set_title('Planned burndown, 10-week baseline', loc='left', fontsize=11, fontweight='bold')
snap.bar(['Verified\nMTR snapshot'], [earned], color='#284c9b', width=.58)
snap.bar(['Verified\nMTR snapshot'], [remaining], bottom=[earned], color='#d8e0ec', width=.58)
snap.set_ylim(0,360)
snap.text(0, earned+remaining/2, f'{remaining} h\nremaining', ha='center', va='center', fontweight='bold',color='#28405e')
snap.text(0, earned/2, f'{earned} h verified\n({percentage:.2f}%)', color='white', ha='center',va='center',fontweight='bold')
snap.set_title('Current evidence', fontsize=11, fontweight='bold')
snap.set_yticks([])
for spine in ('top','right','left'):
    snap.spines[spine].set_visible(False)
fig.text(.5,.015,'Historical actual sprint points are unavailable. Snapshot is independent of calendar alignment.',ha='center',fontsize=9,color='#526073')
fig.tight_layout(rect=(0,.07,1,1))
fig.savefig(chart,dpi=180,bbox_inches='tight',facecolor='white')
plt.close(fig)

benchmark = json.loads((EVIDENCE / 'pilot_dev.json').read_text(encoding='utf-8'))
summary = benchmark['summary']
versions = json.loads((EVIDENCE / 'software_versions.json').read_text(encoding='utf-8'))
test_log = (EVIDENCE / 'pytest.txt').read_text(encoding='utf-8')
assert '15 passed' in test_log and len(benchmark['trials']) == 60

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.left_margin = sec.right_margin = Inches(.78)
sec.top_margin = sec.bottom_margin = Inches(.75)
for name, size in [('Normal',11),('Title',22),('Heading 1',16),('Heading 2',13),('Caption',10)]:
    style = doc.styles[name]
    style.font.name = 'Times New Roman'
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor(0,0,0)
    fonts = style.element.get_or_add_rPr().rFonts
    for attribute in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):
        fonts.attrib.pop(qn('w:'+attribute),None)
    for attribute in ('ascii','hAnsi','eastAsia','cs'):
        fonts.set(qn('w:'+attribute),'Times New Roman')
    style.paragraph_format.space_after = Pt(5)
    style.paragraph_format.line_spacing = 1.07
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'):
    border.set(qn('w:val'),'nil')
footer = sec.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'),'PAGE')
footer._p.append(field)


def p(text, style=None):
    return doc.add_paragraph(text, style)


def heading(text):
    doc.add_heading(text, 1)


def page(text):
    doc.add_page_break()
    heading(text)


def table(headers, rows, widths, compact=False):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.autofit = False
    for column, width in zip(t.columns,widths):
        column.width = Inches(width)
    for index, values in enumerate([headers]+list(rows)):
        row = t.rows[0] if index == 0 else t.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))
        if index == 0:
            row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
        for cell,value,width in zip(row.cells,values,widths):
            cell.width=Inches(width)
            para=cell.paragraphs[0]
            para.paragraph_format.space_after=Pt(1 if compact else 3)
            para.paragraph_format.space_before=Pt(1 if compact else 2)
            run=para.add_run(str(value))
            run.font.name='Times New Roman'
            run.font.size=Pt(9.5 if compact else 10)
            run.bold=index==0
    return t


def figure(path, caption, width=6.2):
    doc.add_picture(str(path), width=Inches(width))
    doc.paragraphs[-1].alignment=WD_ALIGN_PARAGRAPH.CENTER
    p(caption,'Caption').alignment=WD_ALIGN_PARAGRAPH.CENTER


def center(text, style=None):
    paragraph=p(text,style)
    paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER


center('Astana IT University\nSchool of Software Engineering\nCapstone Project (CP 2026)')
for _ in range(3): p('')
center('PKB Semantic Search','Title')
center('MTR — Midterm Review: Prototype Demonstration','Heading 1')
center('Development of a Semantic Search Module for a Personal Knowledge Base Based on PostgreSQL/pgvector with an Investigation into Search Strategy Effectiveness')
for _ in range(2): p('')
center('Team SE-2407\nDaniyal Adilbekuly — Database and Backend\nDaniyal Tapishev — Embedding Models and Frontend\nMarat Yerkanat — Data Engineering and Evaluation')
center('Supervisor: Айтмұханбетова Эльвира Айтмұханбетқызы\nAstana, December 2026')
center('Repository: https://github.com/Dan5365/pkb-semantic-search\nSubmission tag: mtr, set after the final pull request is approved and merged.')

page('1 Project overview')
p('The project compares lexical, dense and hybrid retrieval of short Russian personal notes. It supports local storage, note management and search. PA2 established the design, requirements, evaluation protocol and a 336-person-hour baseline [1]. MTR demonstrates an integrated prototype against the official requirement of at least 25% implementation and one complete core scenario [2].')
heading('2 Current progress')
p(f'Five baseline tasks have verified technical deliverables, equivalent to {earned} of {total} estimated person-hours ({percentage:.2f}%). This is a task-weighted completion estimate, not recorded labour. The formal supervisor review and final data collection remain outstanding.')
table(['Task','Verified technical output','Baseline h'],[(t['task_id'],t['evidence'],t['earned_baseline_hours']) for t in tasks if t['technical_status']=='Done'],[.8,5.0,.9])
heading('3 Working prototype')
p('The local FastAPI service manages notes through CRUD endpoints and calls the Sentence Transformers model in-process. PostgreSQL 16.16 stores notes, generated Russian search vectors and 384-dimensional chunk embeddings using pgvector 0.8.2. The React interface retrieves data via the actual API. The pilot database contains 120 notes and 120 chunks, with verified health and model readiness.')
table(['Component','Current evidence'],[['Database and retrieval','evidence/database.txt and actual comparison_response.json'],['Notes API','Real CRUD, revision conflict, transaction rollback, health'],['Frontend','Four views, actual search and comparison, source note opening'],['Evaluation','60 scored development requests across the three strategies']],[2.0,4.7])

page('4 Core scenario demonstration')
p('A note is created or imported, normalized into overlapping chunks, encoded locally and stored with the original body and vector. The user enters a Russian query, chooses a strategy and K, receives ranked notes and opens the original source. Comparison uses the same corpus snapshot. The following images were captured on 24 December 2026 from the running application with the 120-note pilot corpus.')
figure(EVIDENCE/'search.png','Figure 1. Hybrid search with real ranked notes and dependency status.')
p('The live browser smoke test executed all three strategy requests, verified successful responses and opened an original note. Both browser scenarios were repeated on 24 December after a layout fix for short notes and a correction that keeps capitals and the letter “й” in semantic excerpts. A second browser test on the dedicated empty test database created, searched, opened, edited, compared and deleted a note. The source note ID is retained throughout.')

page('Core scenario demonstration (continued)')
figure(EVIDENCE/'comparison.png','Figure 2. Live comparison for “индексы PostgreSQL”.',5.7)
figure(EVIDENCE/'note_detail.png','Figure 3. Original note opened from the hybrid result list.',5.7)

page('5 Technical implementation')
p('PostgreSQL FTS uses normalized Russian lexemes with OR matching and ts_rank_cd cover-density ranking [3]. Dense retrieval compares the query embedding with the best chunk per note using exact cosine distance [4]. The pinned MiniLM model produces 384-dimensional normalized vectors [5]. Hybrid retrieval sums 1/(60 + rank) across component rankings with deterministic note-ID ties [6]. The HNSW index is created for later deployment assessment.')
p('The schema migration adds note revision and update time. Database transactions serialize corpus writes, replace note chunks atomically and change corpus version. READ ONLY repeatable-read comparison uses one snapshot. Failure to generate replacement embeddings rolls back the write. Input validation returns 400, stale revision 409, missing note 404, unavailable service 503. Dense or hybrid may return explicitly degraded lexical results.')
figure(EVIDENCE/'swagger.png','Figure 4. Actual OpenAPI/Swagger interface, displayed by the running service.',5.8)
p('The application retains the PA2 search contract and adds GET/POST /notes and GET/PUT/DELETE /notes/{id}. FastAPI provides API documentation [7]; React provides the interactive interface [8].')

page('6 Initial test results')
p('The full pytest suite ran with the dedicated empty PostgreSQL test database and cached model in offline mode. Recorded result: 15 passed, 0 failed, 0 skipped, with one dependency deprecation warning (9.79 seconds). After the final review changes the suite has 16 tests, and all passed on 24 December on Linux with an ONNX export of the same model. The test database is separate from the pilot database.')
table(['Verification area','Evidence'],[['Metrics, qrels, hashes, duplicates, split leakage','Existing PA2 tests and missing-label checks'],['Chunk boundaries and API validation','test_chunk_overlap, test_chunks_keep_original_text, test_note_input_validation'],['Actual database/model integration','test_real_empty_database, test_real_end_to_end'],['Failure handling and offline inference','test_embedding_failure_fallback, test_database_failure, test_cached_model_without_external_network'],['Live browser tests','Three strategies, source note, list, Swagger; full create/edit/search/compare/delete lifecycle']],[2.5,4.2])
figure(EVIDENCE/'pytest_output.png','Figure 5. Browser display of the captured pytest output, 23 December run (15 tests).',6.4)
p('The API outage tests use controlled fixtures; actual integration exercises real implementations. The initial CRUD browser run exposed an edit field labeling issue; explicit labels fixed it and the repeat passed. Logs are in docs/mtr/evidence/pytest.txt, browser.txt and browser_crud.txt.')
heading('7 Preliminary evaluation')
p('The SHA-256 manifest and binary qrels cover 120 synthetic notes and 60 queries (7,200 pairs, 74 positive judgments). The MTR benchmark used only the 20 development queries, with 40 held-out queries untouched for scoring. All labels are provisional. The frozen PA2 configuration defines candidate depth 100, RRF constant 60 and exact dense search. One warmed HTTP call per strategy and query produced 60 measurements. This is a small pilot rather than the final reference workload.')

page('Preliminary evaluation (continued)')
metrics=['p5','p10','r5','r10','mrr10','median_ms','p95_ms']
table(['Strategy','P@5','P@10','R@5','R@10','MRR@10','Median ms','P95 ms'],[[name]+[f'{summary[name][key]:.3f}' if not key.endswith('_ms') else f'{summary[name][key]:.1f}' for key in metrics] for name in ('sparse','dense','hybrid')],[1.05,.65,.65,.65,.65,.85,1.1,1.1])
p(f'Hybrid achieved development MRR@10 {summary["hybrid"]["mrr10"]:.3f} and Recall@10 {summary["hybrid"]["r10"]:.3f}, compared with sparse {summary["sparse"]["mrr10"]:.3f} and {summary["sparse"]["r10"]:.3f}. Dense MRR@10 was {summary["dense"]["mrr10"]:.3f}. These observations describe only the provisional pilot. The bilingual/multilingual model comparison, final held-out evaluation, significance testing and reference performance workload remain pending. No tuning or superiority claim follows from these results.')
p('A repeat run on 24 December showed that the lexical results depend on the database locale. With the C locale all 60 rankings match the table. With C.UTF-8 the sparse MRR@10 is 0.654, hybrid MRR@10 is 0.675 and hybrid Recall@10 is 0.875, while dense results do not change. The C locale does not lowercase Cyrillic letters, so some capitalised words are not normalized. The final evaluation needs one fixed UTF-8 locale. Details are in docs/mtr/evidence/final_review_2026-12-24.md.')
p('Reproduction uses the exact manifest hash, model revision, 192-token chunks with 32-token overlap, four CPU threads, k=10, note-level ranking and a single frozen development pass. Actual per-query IDs, metrics, latency, configuration and version records are in docs/mtr/evidence/pilot_dev.json, configuration.json and software_versions.json.')
heading('8 Project planning and progress tracking')
p('The PA2 ten-week baseline remains the comparison plan. The core engineering tasks P02–P06 are complete as verified technical outputs. P01 still needs formal supervisor confirmation. P09 and P10 have pilot progress but are excluded from earned hours because HNSW and final protocol gates are pending. The remaining 224 baseline hours include consented labeling, model comparison, final evaluation and review.')
table(['Next week','Task(s)','Remaining baseline h'],[['1','P01, P07 — Confirm protocol and labels',50],['2','P08 — Development model selection',24],['3','P09, P10 — HNSW audit and final freeze',40],['4','P11 — Held-out evaluation',24],['5','P12, P13 — Performance and UX review',38],['6','P14, P15 — Reproduction and defense',48]],[1.0,4.4,1.3])

page('YouTrack progress evidence')
p('The YouTrack project was read on 24 December 2026 [9]. The board holds 41 issues: 6 Open, 2 In Progress, none To Verify and 33 Done (80%). The count mixes PA1, PA2 and MTR issues of different size, so the progress measure remains the estimate-weighted 33.33%. The tracker agrees with it: the closed issues that have an estimate total 112 hours.')
figure(EVIDENCE/'youtrack_board_2026-12-24.jpg','Figure 6. YouTrack board on 24 December 2026 with 41 cards.',5.6)
figure(EVIDENCE/'youtrack_issue_list_2026-12-24.jpg','Figure 7. States of the most recent issues on 24 December 2026.',5.6)
p('PKB-27 and PKB-28 (Adilbekuly), PKB-29 and PKB-30 (Tapishev) are Done. PKB-31 (independent annotation, Yerkanat) and PKB-38 (this report, Adilbekuly) are In Progress. The remaining PA2 work is planned in PKB-39 to PKB-43. The full transcription is in docs/mtr/evidence/youtrack_snapshot.md.')

page('Dated issue completion evidence')
p('The PKB-14 issue history provides verifiable evidence of the completion date and recorded responsibility for the earlier existing-systems comparison. The task was resolved by the recorded assignee on 21 October 2026, two calendar days before its 23 October due date. Its activity contains a link to Pull Request #1, and the local repository independently records commit e0f2f8b and merge ae9c4dc.')
figure(EVIDENCE/'youtrack_PKB-14.png','Figure 8. PKB-14 issue history showing the deadline, Open → Done transition, assignee and PR #1.',6.5)
table(['Issue evidence','Recorded value'],[['Issue / assignee','PKB-14 / maratyerkanat'],['Due date','23 October 2026'],['Resolved date','21 October 2026'],['Actual minus due','−2 calendar days (early completion)'],['Repository evidence','PR #1, e0f2f8b, ae9c4dc'],['Sprint / original estimate','No fix version / not estimated']],[2.2,4.5])
p('Closure dates are known for all 33 closed issues: 8 on 21 October, 5 on 22 October, 1 on 23 October, 1 on 18 December and 18 on 23 December. The last group was closed in one day when the board was brought up to date, so the dates do not show the pace of work. Thirteen closed issues had the due date 23 October: 11 were closed 1 or 2 days early, PKB-15 on time and PKB-8 56 days late. Issue-level data are in docs/mtr/evidence/youtrack_issues.csv.')

page('9 Velocity and burndown chart')
p('The chart uses PA2 planned effort and the verified MTR completion snapshot. No YouTrack issue belongs to a sprint and no work is logged, so sprint velocity and an actual burndown by sprint cannot be calculated.')
figure(chart,'Figure 9. Planned burndown and single verified technical progress snapshot.',6.5)
heading('10 Schedule and cost variance')
table(['Measure','Result and calculation'],[['Verified estimate-weighted completion',f'{earned}/{total} = {percentage:.2f}%'],['Remaining estimate',f'{total} − {earned} = {remaining} h'],['Conditional schedule variance (if PA2 week 5 is the checkpoint)','112 − 186 = −74 baseline person-hours; PV and EV are estimates'],['Actual sprint velocity','Unavailable; no sprints are defined in YouTrack'],['Actual issue-level schedule variance','13 issues due 23 Oct 2026: from −2 to +56 calendar days; 11 early, 1 on time, 1 late'],['Aggregate calendar variance','Unavailable; full actual dates and PA2 calendar alignment required'],['Actual cost variance','Unavailable; earned planned cost − actual cost, in KZT; actual effort/rates needed']],[2.25,4.45])
p('The official MTR week and PA2 relative schedule have not been aligned. The conditional schedule variance must be replaced with actual schedule evidence when available. No actual work hours or expenses are claimed.')

page('11 Updated risk register')
p('The initial numerical estimates are preserved from PA2. New incidents are recorded without inventing probabilities or costs. The complete register is in docs/mtr/risk_register.md.')
risks=[]
for line in (MTR/'risk_register.md').read_text(encoding='utf-8').splitlines():
    if line.startswith('| R'):
        cells=[c.strip() for c in line.strip('|').split('|')]
        risks.append([cells[0]+' '+cells[1],cells[3],cells[4]+' / '+cells[5]+' / '+cells[6],cells[7],cells[8],cells[9]])
table(['Risk','Status','P% / I / score','Est. cost','Owner','Response'],risks,[1.55,.8,.9,.85,.95,1.65],compact=True)
page('12 Individual contributions')
table(['Member','Assigned area and tracker issues','Git evidence'],[['Daniyal Adilbekuly','Database and Search API. PKB-27, 28, 36 Done; PKB-38 In Progress; PKB-39, 41, 43 Open','PA1 documents, later documentation edits, and PR #7 review updates under the Danmur account'],['Daniyal Tapishev','Embeddings and user interface. PKB-29, 30, 37 Done; PKB-40 Open','PR #2: interface prototype made by this member, commits 08b820a and 1ca8d2f. PR #7: MTR final review fixes, tests, and documentation updates (danial-31 account)'],['Marat Yerkanat','Data and evaluation. PKB-33, 35 Done; PKB-31 In Progress; PKB-32, 42 Open','PR #1, #3, #4; PA2 commits 046e775 and 773fbb2; MTR commit 7a306a4']],[1.4,2.7,2.6])
p('Daniyal Tapishev confirmed authorship of the interface prototype (four HTML pages in docs/prototype/) on 24 December 2026. The author field of its two commits is a placeholder, and the Git log on this member’s computer shows that they were made and pushed from it on 22 October 2026.')
p('The MTR backend and frontend code entered the repository in shared commits from one account (773fbb2, 7a306a4). Assignment in YouTrack does not prove authorship, so each member confirms their own part in docs/mtr/contributions.md and explains it during the oral review.')

heading('13 Remaining work')
p('Obtain supervisor confirmation of the final evaluation thresholds and consented independent labels. Compare Russian/multilingual embedding candidates using development data; freeze the selected configuration and conduct the held-out test only once. Audit HNSW neighbour recall, complete the reference workload and independent reproducibility check. Fix the database locale and repeat the development run. Add sprints and logged hours in YouTrack, and resolve the overlap between PKB-32 and PKB-42. The current MTR prototype covers the core search workflow, with no expansion of project scope.')
heading('14 AI Use Statement')
p('Generative AI tools were used strictly as assistive instruments for documentation checks, formatting, proofreading, and light debugging/test scaffolding. All core architecture, backend/frontend implementation, database schemas, and experimental evaluation were authored, verified, and owned by the team. The full log is in docs/ai-log.md.')
table(['Tool and period','Use'],[['Gemini, October to 23 December 2026','Document templates, rubric completeness checks, IEEE and Markdown formatting, English proofreading'],['AI coding assistant, 24 December 2026','Light debugging and test scaffolding assistance for two small fixes (CSS layout and token-offset slicing) during Daniyal Tapishev’s MTR final review. Report structure, checklist, YouTrack updates, and demo verification were prepared and reviewed by the team.']],[2.1,4.6])
p('The pilot metrics of 23 December were not changed by AI. All changes were verified by Daniyal Tapishev and reviewed by the team in PR #7. Every team member remains fully responsible for explaining every design decision and line of code during the defense.')
heading('15 Conclusion')
p(f'A working local prototype was demonstrated using PostgreSQL 16.16, pgvector 0.8.2 and React. The verified technical task estimate is {percentage:.2f}%, above the MTR 25% requirement. All 16 automated tests passed and both real browser scenarios succeeded. Initial development-only pilot evaluation is reproducible. YouTrack issue assignments and states of 24 December are recorded. Sprint history, final research validity and individual contributions remain to be confirmed.')
heading('16 References')
for ref in [
    '[1] PKB Semantic Search team, “PA2 Project Plan, Requirements and Design,” 2026. docs/pa2/ in the project repository.',
    '[2] Astana IT University, “MTR. Midterm Review: Prototype Demonstration,” CP 2026, 6B06102 Software Engineering.',
    '[3] PostgreSQL Global Development Group, PostgreSQL 16 Documentation, Controlling Text Search. https://www.postgresql.org/docs/16/textsearch-controls.html',
    '[4] pgvector contributors, pgvector v0.8.2 documentation. https://github.com/pgvector/pgvector/tree/v0.8.2',
    '[5] Sentence Transformers, all-MiniLM-L6-v2 model card. https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2',
    '[6] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods,” SIGIR, 2009, doi: 10.1145/1571941.1572114.',
    '[7] FastAPI, Documentation. https://fastapi.tiangolo.com/',
    '[8] React, Documentation. https://react.dev/',
    '[9] PKB team, YouTrack board and issue list, 24 Dec. 2026, and PKB-14 issue history, 23 Dec. 2026. docs/mtr/evidence/youtrack_snapshot.md.',
]: p(ref)
doc.save(OUT)
print(f'Saved {OUT}; completion {percentage:.2f}%')
