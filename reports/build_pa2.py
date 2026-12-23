"""Generate the PA2 Word report from the working-tree evidence."""
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from PIL import Image, ImageDraw, ImageFont
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/PA2_PKB_Semantic_Search.docx'
DOCS = ROOT / 'docs/pa2'
document = Document()
section = document.sections[0]
section.page_width, section.page_height = Inches(8.27), Inches(11.69)
section.top_margin = section.bottom_margin = Inches(.72)
section.left_margin = section.right_margin = Inches(.78)
for name in ('Normal', 'Title', 'Heading 1', 'Heading 2', 'Caption'):
    style = document.styles[name]
    style.font.name = 'Times New Roman'
    style.font.color.rgb = RGBColor(0, 0, 0)
    style.font.size = Pt({'Normal': 11, 'Title': 22, 'Heading 1': 16, 'Heading 2': 13, 'Caption': 10}[name])
    style.paragraph_format.space_after = Pt(5)
    style.paragraph_format.line_spacing = 1.05
footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
field = OxmlElement('w:fldSimple')
field.set(qn('w:instr'), 'PAGE')
footer._p.append(field)


def p(text, style=None):
    return document.add_paragraph(text, style)


def heading(text):
    document.add_heading(text, 1)


def page(title):
    document.add_page_break()
    heading(title)


def rows(filename):
    return [[cell.strip() for cell in line.strip().strip('|').split('|')]
            for line in (DOCS / filename).read_text(encoding='utf-8').splitlines()
            if line.startswith('|') and not line.startswith('|---')][1:]


def table(headers, data, widths=None):
    t = document.add_table(rows=1, cols=len(headers))
    t.style = 'Table Grid'
    t.autofit = False
    if widths:
        for col, width in zip(t.columns, widths):
            col.width = Inches(width)
    for index, values in enumerate([headers] + list(data)):
        cells = t.rows[0].cells if index == 0 else t.add_row().cells
        for i, (cell, value) in enumerate(zip(cells, values)):
            if widths:
                cell.width = Inches(widths[i])
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(2)
            paragraph.paragraph_format.space_before = Pt(2)
            run = paragraph.add_run(str(value))
            run.font.name = 'Times New Roman'
            run.font.size = Pt(9.5)
            if index == 0:
                run.bold = True
                shading = OxmlElement('w:shd')
                shading.set(qn('w:fill'), 'E2E9F1')
                cell._tc.get_or_add_tcPr().append(shading)
        if index == 0:
            t.rows[0]._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))
    return t


def figure(name, caption):
    # Render the repository SVG drawing as a Word-compatible PNG.
    source = ROOT / 'docs/diagrams' / (name + '.svg')
    target = ROOT / 'docs/diagrams' / (name + '.png')
    root = ET.parse(source).getroot()
    img = Image.new('RGB', (1700, 720), 'white')
    draw = ImageDraw.Draw(img)
    for item in root:
        tag = item.tag.split('}')[-1]
        a = item.attrib
        if tag == 'rect':
            x, y, w, h = [float(a.get(k, '0')) * 2 for k in ('x','y','width','height')]
            draw.rectangle((x,y,x+w,y+h), fill=a.get('fill','white'), outline=a.get('stroke','white'), width=2)
        elif tag == 'path':
            import re, math
            vals = [float(v)*2 for v in re.findall(r'-?\d+(?:\.\d+)?', a['d'])]
            if len(vals) == 4:
                x,y,u,v=vals
                draw.line((x,y,u,v), fill='#36465b', width=3)
                angle=math.atan2(v-y,u-x)
                draw.polygon([(u,v),(u-15*math.cos(angle-.45),v-15*math.sin(angle-.45)),(u-15*math.cos(angle+.45),v-15*math.sin(angle+.45))], fill='#36465b')
        elif tag == 'text':
            size=int(a.get('font-size','13'))*2
            font=ImageFont.truetype('C:/Windows/Fonts/times.ttf', size)
            text=item.text or ''
            draw.text((float(a['x'])*2,float(a['y'])*2), text, anchor='ms', fill='#26364a', font=font, stroke_width=2 if a.get('stroke') else 0, stroke_fill='white')
    img.save(target)
    document.add_picture(str(target), width=Inches(6.1))
    document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p(caption, 'Caption').alignment = WD_ALIGN_PARAGRAPH.CENTER


title = p('Astana IT University\nSchool of Software Engineering\nCapstone Project (CP 2026)')
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
for _ in range(3):
    p('')
title = p('PKB Semantic Search', 'Title')
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
title = p('PA2 — Project Plan, Requirements and Design', 'Heading 1')
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
p('Development of a Semantic Search Module for a Personal Knowledge Base Based on PostgreSQL/pgvector with an Investigation into Search Strategy Effectiveness').alignment = WD_ALIGN_PARAGRAPH.CENTER
for _ in range(2):
    p('')
p('Team SE-2407\nDaniyal Adilbekuly — Database and Search API\nDaniyal Tapishev — Embeddings and Frontend\nMarat Yerkanat — Data Engineering and Evaluation').alignment = WD_ALIGN_PARAGRAPH.CENTER
p('Supervisor: Айтмұханбетова Эльвира Айтмұханбетқызы\nAstana, December 2026').alignment = WD_ALIGN_PARAGRAPH.CENTER
p('Repository: https://github.com/Dan5365/pkb-semantic-search\nWorking branch: feature/pa2. Submission tag pending review.').alignment = WD_ALIGN_PARAGRAPH.CENTER

page('1 Requirements specification and backlog')
p('The module searches Russian personal notes locally through sparse, dense and hybrid retrieval. The revised Pre-defense 1 report provides the nine functional and nine non-functional requirements. The PA2 SRS preserves their scope and adds acceptance tests and priorities. Must items precede Should items in the linked backlog.')
requirements=rows('srs.md')
table(['ID / priority','Requirement','Acceptance evidence'], [[r[0]+' '+r[2],r[1],r[3]+' ('+r[5]+')'] for r in requirements[:9]], [.95,1.65,4.1])
p('Full SRS, traceability and backlog: docs/pa2/srs.md, requirements_traceability_matrix.md and product_backlog.md. Acceptance status is recorded individually. Full note CRUD and React remain planned.')

page('2 Non-functional requirements and standards')
table(['ID / priority','Requirement','Acceptance evidence'], [[r[0]+' '+r[2],r[1],r[3]+' ('+r[5]+')'] for r in requirements[9:]], [.95,1.65,4.1])
document.add_heading('Standards applicability', 2)
table(['Source','Mapping and evidence','Limitations'], [
    ['ISO/IEC/IEEE 29148:2018 [1]','FR/NFR IDs, priorities, acceptance criteria and traceability','Selected guidance; no certification'],
    ['ISO/IEC/IEEE 42010:2022 [2]','Stakeholder concerns, six views and ADRs','Selected architecture guidance'],
    ['Kazakhstan Law No. 94-V [3]','NFR-04/09, local inference, restricted private data and synthetic fixtures','Supervisor confirms real-data obligations before collection']
], [1.6,3.2,1.9])
p('The standards check is an applicability assessment. See docs/pa2/standards_check.md for sources, architectural elements and verification limitations.')

page('3 Architecture and decisions')
p('A local FastAPI service accesses PostgreSQL 16 with pgvector and a CPU embedding model. An evaluator runs the offline CLI. The React interface and note-editing workflows remain part of the final design. Context and component views trace FR-03–09 and the privacy and reproducibility requirements.')
figure('pa2_context','Figure 1. System context')
figure('pa2_components','Figure 2. Component view')
p('All six editable PlantUML views and SVG exports are in docs/diagrams. The use case view identifies search and comparison actions. The deployment view places model inference on the local host and PostgreSQL in a container. The sequence and ER views trace the search request and note/chunk relationship.')

page('4 Architectural decisions and proof of concept')
table(['ADR','Decision and alternatives','Trade-offs'], [
['001','PostgreSQL + pgvector rather than separate FAISS or vector DB','Shared transactions; database tuning required'],
['002','Three complementary strategies rather than a single retriever','Fair paired study; added computation'],
['003','Pretrained local Sentence Transformers rather than cloud or fine-tuning','Privacy and CPU cost; Russian quality still empirical'],
['004','RRF c=60 and HNSW deployment audit rather than calibrated fusion or IVFFlat','Rank-only merge; ANN quality must be measured']
],[.65,3.6,2.45])
document.add_heading('Proof of concept',2)
p('services/schema.sql creates notes, chunk vectors, a corpus manifest, GIN and HNSW indexes. services/search.py indexes synthetic notes and executes Russian FTS with ts_rank_cd and exact pgvector cosine ranking. Note-level deduplication precedes fusion. The API serves /health, /search and /search/compare using one transaction per comparison. compose.yaml defines the database. The README gives the run sequence.')
figure('pa2_er','Figure 3. Data relationships (detailed ER source in repository)')
p('Initial verification: nine unit/API tests passed. The API dispatch tests use isolated test fixtures. Actual database/model integration is pending because Docker and PostgreSQL are unavailable on this workstation. No experimental ranking or latency measurements are asserted.')

page('5 UX and verification plan')
p('The three existing HTML prototypes cover search, strategy selection and comparison. The revised screens distinguish ts_rank_cd, cosine similarity and RRF values. Annotation is performed offline. Full frontend implementation and keyboard/error-state tests remain pending. See docs/prototype and docs/api_examples.md.')
table(['API example','Expected shape'], [
['POST /search\n{"query":"индексы", "strategy":"hybrid", "k":5}','Ranked unique notes, score_type, returned_count, effective_strategy, corpus_version'],
['POST /search/compare\n{"query":"индексы", "k":5}','One corpus_version and sparse/dense/hybrid lists'],
['GET /health','Database, embedding and index state, degraded or unavailable when appropriate']
],[3.2,3.5])
document.add_heading('Evaluation protocol',2)
p('Research question: which strategy ranks relevant Russian notes higher, and under which query conditions? H1 compares hybrid MRR@10 with both controls (absolute improvement ≥0.03, Holm-corrected paired p<0.05). H2 assesses multilingual dense Recall@10 against the English control. H3 describes paraphrase/exact-term differences. Test data stays frozen until model and configuration selection on development data.')
p('Pilot: 120 synthetic notes, 60 queries, 7200 qrels, 20 development / 40 test, 74 provisional positives; SHA-256 verified. These generated labels require independent human review before confirmatory evaluation. The baseline uses Russian FTS and ts_rank_cd. Dense uses exact cosine, with HNSW assessed separately. Record Precision@5/10, Recall@5/10, MRR@10, median and P95 latency. Fixed RRF c=60. Paired permutation and bootstrap procedures use 10,000 draws, seed 20261024, family unit.')
p('Proposed reference: 16 GB RAM, SSD, CPU, four inference threads, one client; 5,000 chunks and 100 queries, 20 warm-up calls and 500 timed calls per strategy. P95 targets: search ≤2 s, compare ≤5 s, encoding ≤0.75 s. Freeze versions, revisions, seeds, hashes and index configuration before evaluation. See docs/pa2/verification_plan.md.')

page('6 Weekly project plan and effort estimate')
p('The proposed ten-week schedule is relative to design review and must be aligned with the official Moodle calendar. Effort is estimated in person-hours. Shared tasks are distributed equally among team members.')
tasks=rows('project_plan.md')
table(['Week / ID','Task and owner','Hours','Dependencies / acceptance'], [[r[8]+' / '+r[0],r[1]+'\n'+r[3],r[4],r[5]+' → '+r[7]] for r in tasks], [.85,2.5,.55,2.8])
p('Total: '+str(sum(int(r[4]) for r in tasks))+' person-hours (Adilbekuly 108 h, Tapishev 108 h, Yerkanat 120 h). Milestones: M1 requirements freeze, M2 working retrieval, M3 UX and labels, M4 development freeze, M5 evaluation, M6 final report and defense. Detailed task deliverables and priorities are in docs/pa2/project_plan.md. IDs are proposed work items.')

page('7 Risk register and project management')
p('The probability, impact and recovery costs below are planning estimates. Risk score = probability × impact. All risks have proposed owners and response plans.')
risks=rows('risk_register.md')
table(['Risk / owner','P / I / score','Cost','Response'], [[r[0]+' '+r[1]+'\n'+r[7],r[3]+'% / '+r[4]+' / '+r[5],r[6],r[8]+'; '+r[9]] for r in risks], [2.05,1.05,.85,2.75])
document.add_heading('Responsibilities and contribution evidence',2)
p('Adilbekuly: database, FTS, fusion and API. Tapishev: local embeddings, model comparison and UI. Yerkanat: corpus, labels, metrics and experiments. Historical PKB-31 commits 0ed21bb and 9d39300 by erooohaaa and merged PR #4 are visible in Git. Prior shared/default identities are acknowledged. Current PA2 draft requires individual review and attributable contributions. YouTrack PKB board access and new supervisor feedback remain unverified.')

page('8 References and repository evidence')
p('[1] ISO/IEC/IEEE 29148:2018, Systems and software engineering — Requirements engineering. https://www.iso.org/standard/72089.html')
p('[2] ISO/IEC/IEEE 42010:2022, Software, systems and enterprise — Architecture description. https://www.iso.org/standard/74393.html')
p('[3] Republic of Kazakhstan, Law No. 94-V, On Personal Data and their Protection, May 21, 2013. https://old.adilet.zan.kz/eng/docs/Z1300000094')
p('[4] PostgreSQL Global Development Group, PostgreSQL 16 Documentation, Controlling Text Search. https://www.postgresql.org/docs/16/textsearch-controls.html')
p('[5] pgvector contributors, pgvector documentation. https://github.com/pgvector/pgvector')
p('[6] G. V. Cormack, C. L. A. Clarke, and S. Büttcher, “Reciprocal rank fusion outperforms Condorcet and individual rank learning methods,” SIGIR 2009. doi: 10.1145/1571941.1572114.')
p('[7] Sentence Transformers, all-MiniLM-L6-v2 model card. https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2')
document.add_heading('Submission evidence', 2)
p('Repository baseline: 4640bbc, matching origin/main at audit. PR #4: https://github.com/Dan5365/pkb-semantic-search/pull/4. Detailed artefacts: docs/pa2/, docs/adr/, docs/diagrams/, services/, search_metrics/, tests/ and docs/prototype/. Test and validation output: docs/pa2/evidence/. Tag pa2 and publication require team review and approval. The contribution matrix is based on existing evidence; no new individual work or supervisor approval is asserted.')
document.add_heading('AI usage statement', 2)
p('ChatGPT assisted with repository analysis, software and documentation drafts, test execution, source checks, diagram preparation and Word report generation. The team must review, reproduce and understand the work before submission. No independent human judgments, research measurements, commits, supervisor feedback or contribution records were fabricated.')
document.save(OUT)
print(OUT)
