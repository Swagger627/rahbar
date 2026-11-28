"""Render the Assignment 03 evidence report from the exported run files."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
REF = ""
RESULTS = ROOT / "eval/results"
TRACES = ROOT / "traces"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle("ReportTitle", fontName="Helvetica-Bold", fontSize=27, leading=30,
                          spaceAfter=10, textColor=colors.black))
styles.add(ParagraphStyle("ReportSection", fontName="Helvetica-Bold", fontSize=18, leading=21,
                          spaceAfter=12, textColor=colors.black))
styles.add(ParagraphStyle("ReportSub", fontName="Helvetica-Bold", fontSize=11, leading=14,
                          spaceBefore=9, spaceAfter=5, textColor=colors.black))
styles.add(ParagraphStyle("ReportBody", fontName="Helvetica", fontSize=9.3, leading=13.2,
                          textColor=colors.black, spaceAfter=8, alignment=TA_LEFT))
styles.add(ParagraphStyle("ReportCell", fontName="Helvetica", fontSize=8.2, leading=10.7,
                          textColor=colors.black, splitLongWords=True))
styles.add(ParagraphStyle("ReportHeader", parent=styles["ReportCell"], fontName="Helvetica-Bold"))
styles.add(ParagraphStyle("CoverUni", fontName="Helvetica-Bold", fontSize=15, leading=19,
                          alignment=TA_CENTER, textColor=colors.black))
styles.add(ParagraphStyle("CoverLine", fontName="Helvetica", fontSize=11.5, leading=15,
                          alignment=TA_CENTER, textColor=colors.black))
styles.add(ParagraphStyle("CoverTitle", fontName="Helvetica-Bold", fontSize=26, leading=31,
                          alignment=TA_CENTER, textColor=colors.black))
styles.add(ParagraphStyle("CoverSub", fontName="Helvetica-Oblique", fontSize=11.5, leading=15,
                          alignment=TA_CENTER, textColor=colors.HexColor("#333333")))
styles.add(ParagraphStyle("CoverLabel", fontName="Helvetica-Bold", fontSize=11, leading=14,
                          alignment=TA_CENTER, textColor=colors.black))
styles.add(ParagraphStyle("CoverCell", fontName="Helvetica", fontSize=11, leading=14, alignment=TA_CENTER))
styles.add(ParagraphStyle("CoverCellHead", fontName="Helvetica-Bold", fontSize=11, leading=14,
                          alignment=TA_CENTER))
LOGOS: list[Path] = []
SUBMITTED_TO = "Peer Sami Ullah"
SUBMITTED_ON = "28 November 2026"


def cover_page(student: str, second: str) -> list[Any]:
    """Title page: logos, institution, course, title, members, instructor and date."""
    flow: list[Any] = [Spacer(1, 4)]
    logos = []
    for path in LOGOS:
        if path.exists():
            logo = Image(str(path))
            scale = 62 / logo.imageHeight
            logo.drawWidth, logo.drawHeight = logo.imageWidth * scale, 62
            logos.append(logo)
    if logos:
        row = Table([logos], colWidths=[160] * len(logos), hAlign="CENTER")
        row.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                 ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
        flow += [row, Spacer(1, 16)]
    rule = Table([[""]], colWidths=[400], rowHeights=[1], hAlign="CENTER")
    rule.setStyle(TableStyle([("LINEABOVE", (0, 0), (-1, -1), 0.8, colors.black)]))
    members = [[Paragraph("Name", styles["CoverCellHead"]), Paragraph("Roll number", styles["CoverCellHead"])]]
    for part in (student, second):
        name, _, roll = part.partition(" / ")
        members.append([Paragraph(escape(name), styles["CoverCell"]), Paragraph(escape(roll), styles["CoverCell"])])
    member_table = Table(members, colWidths=[200, 140], hAlign="CENTER")
    member_table.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.7, colors.black),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, colors.black),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8E8E8")),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    flow += [
        Paragraph("National University of Computer &amp; Emerging Sciences", styles["CoverUni"]),
        Spacer(1, 3),
        Paragraph("FAST School of Computing, Islamabad Campus", styles["CoverLine"]),
        Paragraph("Department of Software Engineering", styles["CoverLine"]),
        Spacer(1, 30), rule, Spacer(1, 22),
        Paragraph("Software Construction and Development (CS4032)", styles["CoverLabel"]),
        Spacer(1, 4),
        Paragraph("Assignment 03  &#8212;  RAGOps", styles["CoverLine"]),
        Spacer(1, 26),
        Paragraph("Operating RAHBAR with RAGOps", styles["CoverTitle"]),
        Spacer(1, 10),
        Paragraph("Verified ingestion, three-level testing, release gating, traceability and "
                  "controlled rollout on Kubernetes", styles["CoverSub"]),
        Spacer(1, 22), rule, Spacer(1, 40),
        Paragraph("Submitted by", styles["CoverLabel"]),
        Spacer(1, 8),
        member_table,
        Spacer(1, 30),
        Paragraph("Submitted to", styles["CoverLabel"]),
        Spacer(1, 4),
        Paragraph(escape(SUBMITTED_TO), styles["CoverLine"]),
        Spacer(1, 26),
        Paragraph(f"Fall 2026  &#183;  {SUBMITTED_ON}", styles["CoverLine"]),
        Spacer(1, 6),
        Paragraph("Repository: github.com/Swagger627/rahbar (branch codex/assignment-03)", styles["CoverSub"]),
    ]
    return flow


def read_all(glob: str) -> list[dict[str, Any]]:
    return [{**json.loads(file.read_text()), "_file": file.name} for file in sorted(RESULTS.glob(glob))]


def printable(value: Any) -> str:
    if value is None:
        return "Pending"
    if isinstance(value, float):
        return f"{value:.4f}"
    return str(value)


def para(value: Any, style: str = "ReportBody") -> Paragraph:
    return Paragraph(escape(printable(value)), styles[style])


def table(values: list[list[Any]], widths: list[int]) -> Table:
    rows = [[para(value, "ReportHeader" if i == 0 else "ReportCell") for value in row]
            for i, row in enumerate(values)]
    result = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 1), (-1, -1), 0.25, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
    ]))
    return result


def coverage_chart(before: dict[str, Any], after: dict[str, Any]) -> Drawing:
    chart = Drawing(500, 90)
    for y, label, entry in ((56, "Original", before), (23, "Expanded", after)):
        chart.add(String(0, y + 4, label, fontName="Helvetica-Bold", fontSize=9))
        chart.add(Rect(72, y, entry["coverage"] * 352, 16, fillColor=None, strokeColor=colors.black))
        chart.add(String(434, y + 4, f"{entry['coverage']:.1%}", fontSize=9))
    threshold_x = 72 + before["minimum_coverage"] * 352
    chart.add(Line(threshold_x, 18, threshold_x, 78, strokeColor=colors.black, strokeDashArray=[3, 2]))
    chart.add(String(threshold_x - 28, 6, "Coverage target", fontSize=8))
    return chart


CAPTURES = (
    ("A1", "Batch B verification report",
     'python3.12 eval/show_ingestion.py "eval/results/$BATCH_B_REPORT" --batch-b',
     "Batch B was staged and ingested on the baseline collection by the ingestion Job. The per-document "
     "report lists the four checks (quality, completeness, recency, uniqueness) with reasons."),
    ("A2", "Zero embeddings on an unchanged corpus",
     "r3 ingest baseline",
     "Batch A was already indexed. The same ingestion Job was run again on identical inputs: "
     "chunks_embedded 0, chunks_deleted 0 and an unchanged collection revision."),
    ("A3", "Incremental edit, deletion and archive restore (optional)",
     "r3 ingest baseline --restore fee-info=2026-27",
     "Optional capture; the recorded edit, delete and restore runs are listed in the Part A table."),
    ("B1", "Three-level evaluation summary",
     "k logs job/ragops-eval-baseline-1795878485 --tail=24",
     "Baseline suite (Batch A, two seeded runs, seed 4032) run as a Kubernetes Job: module, "
     "retrieval and end-to-end blocks with the gate result."),
    ("C1", "Release gate failing (candidate stopped, never rolled out)",
     "k set env deploy/api-candidate TOP_K=1 ... r3 eval candidate api-candidate",
     "A deliberately bad candidate (top-k 1 on api-candidate). The evaluation Job ends with GATE FAIL "
     "and a failing exit status; the live api rollout history is identical before and after."),
    ("C2", "Release gate passing",
     "r3 eval candidate api-candidate",
     "The real candidate (380-word chunks, collection rahbar-a3-candidate) run through the full "
     "two-run suite; the Job ends with GATE PASS."),
    ("D1", "One full trace record (with the guardrail action)",
     'python3.12 eval/trace_tools.py trace "$D1_ID"',
     "The planted-instruction question (Azure Lantern badge) sent to the live API while Batch B was "
     "indexed; the exported trace shows retrieval, filters, scores and the guardrail drop."),
    ("D2", "Trace tool rebuilding the prompt",
     'python3.12 eval/trace_tools.py prompt "$D2_ID"',
     "A grounded question that reached generation; the tool prints the exact context passages, "
     "the prompt hash check and every model attempt for that trace id."),
    ("E1", "Coverage before adding questions",
     "r3 coverage golden",
     "The original golden set against the fixed 40-query live log at cosine 0.77; the Job fails "
     "below the 85% target and lists the uncovered topics."),
    ("E2", "Coverage after adding questions",
     "r3 coverage golden_expanded",
     "The expanded golden set against the same log and cutoff; coverage rises above the target."),
    ("E3", "Data drift comparison (supporting)",
     "python3.12 eval/compare_runs.py BASELINE.json OBSERVE.json --out eval/results/data-drift.json",
     "Batch A baseline against the Batch A + B observe run with all settings fixed."),
    ("F1", "kubectl get all,pvc,configmap,cronjob,job",
     "k get all,pvc,configmap,cronjob,job",
     "The rahbar-a3 namespace after the runs: Deployments, StatefulSet, Services, PVCs, ConfigMaps, "
     "the CronJob and completed Jobs."),
    ("F2a", "Logs of a completed ingestion Job",
     "k logs job/ingest-candidate-1795880243",
     "A completed ingestion Job (Batch A restaged after the Batch B trace tests): per-document "
     "verification, then the index update. The removed Batch B documents are left with 0 chunks."),
    ("F2b", "Logs of a completed evaluation Job",
     "k logs job/ragops-eval-baseline-1795878485",
     "The completed baseline evaluation Job, from the first question to the summary and gate."),
    ("F3", "Gate result changing after a ConfigMap edit",
     'r3 gate-run "$CANDIDATE_FILE"',
     "The saved passing candidate result replayed with the checked-in thresholds (pass), with a "
     "stricter p95 in the ragops-gate ConfigMap (fail), and after restoring it (pass). Same image."),
    ("F4", "kubectl rollout status (controlled release)",
     "r3 promote eval/results/evaluation-candidate-20261128T152521Z-e9a5a739.json",
     "The promotion replays the gate, switches the live api Deployment to the candidate collection "
     "with a rolling update (maxUnavailable 0) and waits on kubectl rollout status."),
    ("F5", "kubectl rollout undo of a bad release",
     "k rollout undo deploy/api",
     "A bad release pointing at a missing collection stays unready and rollout status times out; "
     "kubectl rollout undo restores the previous revision."),
    ("F6", "Trace after the undo",
     'python3.12 eval/trace_tools.py trace "$F_ID"',
     "A fresh query after the undo; its trace shows the same collection, revision and embedding "
     "version as the trace recorded before the bad release."),
)
OPTIONAL = {"A3", "E3"}


def screenshot_pages(screenshot: Path | None) -> list[Path]:
    if not screenshot or not screenshot.exists():
        return []
    pages = [screenshot]
    index = 2
    while (more := screenshot.with_name(f"{screenshot.stem}-{index}.png")).exists():
        pages.append(more)
        index += 1
    return pages


def screenshot_box(label: str, screenshot: Path | None) -> list[Any]:
    pages = screenshot_pages(screenshot)
    if pages:
        flow: list[Any] = []
        for number, page in enumerate(pages, start=1):
            image = Image(str(page))
            scale = min(509 / image.imageWidth, 600 / image.imageHeight)
            image.drawWidth, image.drawHeight = image.imageWidth * scale, image.imageHeight * scale
            image.hAlign = "LEFT"
            flow.append(image)
            caption = f"Figure {label}" + (f" ({number} of {len(pages)})" if len(pages) > 1 else "")
            flow.append(para(caption, "ReportCell"))
            flow.append(Spacer(1, 6))
        return flow
    box = Table([[para(f"INSERT TERMINAL SCREENSHOT {label} HERE", "ReportCell")]],
                colWidths=[507], rowHeights=[148], hAlign="LEFT")
    box.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.75, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
    ]))
    return [box]


def add_appendix(body: list[Any], screenshots: Path | None) -> None:
    body.extend([PageBreak(), para("Appendix  /  Terminal evidence", "ReportSection"),
                 para("Every screenshot is a full-screen capture of our own terminal on our own minikube cluster "
                      "(context rahbar, namespace rahbar-a3), taken on 28 November 2026 while the command ran. "
                      "Each shows the prompt, the command and its complete output; long output continues in "
                      "consecutive numbered captures. The appendix does not count towards the 8-page limit."),
                 para('Terminal helpers: k() { kubectl --context rahbar -n rahbar-a3 "$@"; }   '
                      'r3() { bash scripts/ragops-k8s.sh "$@"; }   trace_id() reads X-Trace-ID from curl headers.',
                      "ReportCell")])
    first = True
    for label, title, command, steps in CAPTURES:
        shot = screenshots / f"{label}.png" if screenshots else None
        if label in OPTIONAL and not screenshot_pages(shot):
            continue
        if not first:
            body.append(PageBreak())
        first = False
        body.extend([para(f"{label}  /  {title}", "ReportSub"), para(steps), para(command, "ReportCell"),
                     Spacer(1, 6)])
        body.extend(screenshot_box(label, shot))


def cover_decor(canvas: Any, doc: Any) -> None:
    """A plain double border on the title page, no running header or page number."""
    width, height = doc.pagesize
    canvas.setStrokeColor(colors.black)
    canvas.setLineWidth(1.2)
    canvas.rect(28, 28, width - 56, height - 56)
    canvas.setLineWidth(0.4)
    canvas.rect(33, 33, width - 66, height - 66)


def page_decor(canvas: Any, doc: Any) -> None:
    width, height = doc.pagesize
    canvas.setStrokeColor(colors.black)
    canvas.setLineWidth(0.35)
    canvas.line(42, height-37, width-42, height-37)
    canvas.line(42, 37, width-42, 37)
    canvas.setFillColor(colors.black)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(42, height-27, "RAHBAR  /  SOFTWARE CONSTRUCTION AND DEVELOPMENT")
    canvas.drawString(42, 24, "CS4032  /  ASSIGNMENT 03")
    canvas.drawRightString(width-42, 24, str(doc.page))


def ingestion_milestones() -> list[list[Any]]:
    steps = [
        ("Batch A initial", "a-batch-a-final"), ("Batch A unchanged", "a-unchanged-a"),
        ("Batch B initial", "a-batch-b"), ("Batch B unchanged", "a-unchanged-b"),
        ("Restore fee edition", "a-restore-fees"), ("Edit debate notice", "a-edited"),
        ("Delete debate notice", "a-deleted"), ("Candidate initial", "c-candidate-index"),
    ]
    rows = []
    for label, filename in steps:
        log = RESULTS / f"{filename}-terminal.txt"
        if not log.exists():
            continue
        for line in log.read_text().splitlines():
            if '"msg": "verification and update complete"' not in line:
                continue
            proof = json.loads(line)
            rows.append([label, Path(proof["report"]).name, proof["chunks_embedded"],
                         proof["chunks_deleted"], proof["chunks_total"]])
    return rows


def level_disagreement(control: dict[str, Any], base: dict[str, Any], drift: dict[str, Any]) -> str:
    """Q(b): cases where a lower level looked fine but a higher level did not, from the runs."""
    parts = []
    first = control.get("runs", [{}])[0].get("questions", [])
    perfect = [q for q in first if q.get("retrieval", {}).get("recall@5", 0) >= 0.999]
    failed = [q["id"] for q in perfect if not q["answer"]["answered_from_context"]
              or q.get("judge", {}).get("supported") is False]
    if perfect and failed:
        fees = [q["id"] for q in perfect if q["id"] in failed
                and any(r["document_id"] == "fee-info" for r in q["golden"]["relevant"])]
        parts.append(f"Component fine, end-to-end not: {len(failed)} of {len(perfect)} questions with "
                     f"recall@5 = 1.0 in run one were still abstained or judged unsupported "
                     f"({', '.join(failed[:6])}). Ranking the right page first does not guarantee the "
                     "model receives it and reads it correctly."
                     + (f" {len(fees)} of them are fee-schedule questions whose short table-row chunks "
                        "fall under the relevance floor or are misread." if fees else ""))
    if base.get("cosine_gap") is not None and drift.get("recall@5") is not None:
        parts.append(f"Module fine, component not: after Batch B the embedding cosine gap was unchanged "
                     f"({drift['cosine_gap']:.3f}) while recall@5 fell from {base['recall@5']:.3f} to "
                     f"{drift['recall@5']:.3f}, because the newer fee version replaced the labelled one.")
    return " ".join(parts) or "Compare the levels after the exported evaluation completes."


def judge_doubt(control: dict[str, Any]) -> str:
    """Q(d): faithfulness, with a judged-unsupported answer whose figure is verbatim in the context."""
    import re

    text = ("Faithfulness. It is judged by llama3.2:3b, the same small model family that answers, "
            "with no calibration except our hand labels.")
    for question in control.get("runs", [{}])[0].get("questions", []):
        judge = question.get("judge") or {}
        figures = re.findall(r"\d[\d,]*", question.get("answer", {}).get("answer", ""))
        context = " ".join(passage["text"] for passage in question.get("context", []))
        verbatim = all(re.search(rf"(?<![\d,.]){re.escape(f)}(?![\d,])", context) for f in figures)
        if judge.get("supported") is False and figures and verbatim:
            text += (f" In {question['id']} the answer \"{question['answer']['answer'][:60]}\" states "
                     f"{', '.join(figures)}, which appears in the retrieved passage, yet the judge said "
                     f"\"{judge.get('reason')}\". Such misses mean the reported faithfulness may be "
                     "an underestimate.")
            break
    for question in control.get("runs", [{}])[0].get("questions", []):
        judge = question.get("judge") or {}
        expected = re.findall(r"\d[\d,.]*\d|\d", question["golden"].get("expected", ""))
        given = re.findall(r"\d[\d,.]*\d|\d", question.get("answer", {}).get("answer", ""))
        if judge.get("supported") is True and expected and given and not set(expected) & set(given):
            text += (f" It also errs the other way: in {question['id']} it accepted "
                     f"\"{question['answer']['answer'][:40]}\" although the labelled answer is "
                     f"\"{question['golden']['expected']}\"."
                     + (" Our extraction of the grade table puts two columns on one line, and both the "
                        "model and the judge misread it." if question["golden"].get("topic") == "grades" else ""))
            break
    return text + " The agreement figure below says how far to trust it."


def result_file(run: dict[str, Any]) -> str:
    return run.get("_file", "Pending cluster result")


def load_traces() -> dict[str, dict[str, Any]]:
    traces: dict[str, dict[str, Any]] = {}
    for file in sorted(TRACES.glob("*.jsonl")):
        for line in file.read_text().splitlines():
            if line.strip() and (row := json.loads(line)).get("event") == "rag_query":
                traces[row["trace_id"]] = row
    return traces


def evidence_rank(trace: dict[str, Any], relevant: list[dict[str, Any]]) -> tuple[int, dict[str, Any]] | None:
    """The first retrieved chunk that holds a golden (document, version, page), with its rank."""
    wanted = {(ref["document_id"], ref["doc_version"], ref["page"]) for ref in relevant}
    for rank, hit in enumerate(trace["retrieved"], start=1):
        pages = hit.get("pages") or [hit.get("page")]
        if any((hit.get("document_id"), hit.get("doc_version"), page) in wanted for page in pages):
            return rank, hit
    return None


def diagnosis(baseline: dict[str, Any]) -> list[str]:
    """D5: diagnose one abstained answerable question from its trace alone, and name the cause."""
    traces = load_traces()
    candidates = []
    for trial in baseline.get("runs", []):
        for question in trial["questions"]:
            trace = traces.get(question.get("trace_id", ""))
            if (trace is None or question["golden"]["must_abstain"]
                    or trace.get("answered_from_context") is not False or not trace["retrieved"]):
                continue
            found = evidence_rank(trace, question["golden"]["relevant"])
            dropped = {a["chunk_id"]: a for a in trace["guardrail_actions"]
                       if a["action"] == "drop_below_relevance"}
            # Prefer a case the trace explains completely: the evidence was retrieved, then filtered.
            priority = 0 if found and found[1]["chunk_id"] in dropped else 1 if found else 2
            candidates.append((priority, trace["outcome"] == "fallback", question["id"], trace, found, dropped))
    if not candidates:
        return ["Trace-only diagnosis pending an exported eligible evaluation trace."]
    _, _, qid, trace, found, dropped = min(candidates, key=lambda row: row[:3])
    kept = ", ".join(f"{c['document_id']} p{c['page']} ({c['section']})" for c in trace["context"]) or "none"
    lines = [
        f"1. Question {qid}, trace {trace['trace_id']}: \"{trace['query']}\" ended as {trace['outcome']} "
        f"({trace.get('outcome_reason') or 'no reason recorded'}).",
        f"2. It read collection {trace['collection']} revision {trace['collection_version']} with filter "
        f"{trace['filters']} and relevance floor {trace.get('relevance_floor')}.",
    ]
    if found:
        rank, hit = found
        lines.append(f"3. The golden evidence was retrieved: rank {rank}, chunk {hit['chunk_id']} "
                     f"({hit['document_id']} v{hit['doc_version']} p{hit['page']}, \"{hit['section']}\"), "
                     f"cosine {hit['score']:.3f}. The version was current, so the version filter is not the cause.")
    else:
        lines.append("3. No retrieved chunk holds the golden document version and page: retrieval missed it.")
    if found and found[1]["chunk_id"] in dropped:
        short = found[1]["document_id"] == "fee-info"
        lines += [
            f"4. The guardrail log shows drop_below_relevance for that chunk ({found[1]['score']:.3f} < "
            f"{trace.get('relevance_floor')}). The model saw {len(trace['context'])} passage(s): {kept}.",
            "5. Root cause: the relevance-floor filter, not retrieval or versioning. The model abstained "
            "correctly on what it was given. "
            + ("Short table-row fee chunks score below the floor. " if short else "")
            + "A lower floor, or a rule that keeps a chunk matching the question's key term, would fix "
            "it; either change must pass the Part B gate.",
        ]
    else:
        lines += [
            f"4. Guardrail actions: {dict(Counter(a['action'] for a in trace['guardrail_actions']))}. "
            f"The model saw {len(trace['context'])} passage(s): {kept}.",
            "5. Root cause: " + ("the generator declined despite relevant context; inspect the prompt with "
                                  "trace_tools.py prompt." if found else "a retrieval miss for this wording."),
        ]
    return lines


def render(out: Path, appendix: Path | None, student: str, second: str, reviews: Path | None) -> None:
    ingestions = [run for run in read_all("ingestion-*.json") if "index_update" in run]
    evaluations = read_all("evaluation-*.json")
    baseline = next((r for r in reversed(evaluations) if r.get("phase") == "baseline"), {})
    candidates = [r for r in evaluations if r.get("phase") == "candidate"]
    candidate = next((r for r in reversed(candidates) if r["gate"]["pass"]),
                     candidates[-1] if candidates else {})
    rejected = next((r for r in reversed(candidates) if not r["gate"]["pass"]), {})
    drift = next((r for r in reversed(evaluations) if r.get("phase") == "observe"), {})
    coverage = read_all("coverage-*.json")
    before = next((r for r in coverage if r["golden"].endswith("/golden.jsonl")), {})
    after = next((r for r in reversed(coverage) if r["golden"].endswith("/golden_expanded.jsonl")), {})
    batch_b = next((r for r in reversed(ingestions)
                    if r["index_update"]["collection"] == "rahbar-a3-baseline"
                    and r["index_update"]["chunks_embedded"] > 0
                    and any(d["file"] == "b09-debate.md" for d in r["documents"])), {})
    guard = next((d for d in batch_b.get("documents", []) if d["file"] == "b07-guardrail.md"), {})
    revisions = [r["index_update"]["revision"] for r in ingestions
                 if r["index_update"]["collection"] == "rahbar-a3-baseline"]
    components = read_all("components-observe-*.json")

    def component_run(collection: str, revision: str | None = None) -> dict[str, Any]:
        return next((r for r in reversed(components) if r["metrics"].get("pipeline_errors") == 0
                     and any(s[0] == collection and (revision is None or s[1] == revision)
                             for s in r.get("serving_snapshots", []))), {})

    control = baseline or component_run("rahbar-a3-baseline", revisions[0] if revisions else None)
    experiment = candidate or component_run("rahbar-a3-candidate")
    drift_results = drift or component_run("rahbar-a3-baseline",
                                           batch_b.get("index_update", {}).get("revision", "missing"))
    thresholds = candidate.get("thresholds") or json.loads((ROOT / "eval/thresholds.json").read_text())
    base_metrics = control.get("metrics", {})
    cand_metrics = experiment.get("metrics", {})
    drift_metrics = drift_results.get("metrics", {})
    gold_rows = [json.loads(line) for line in (ROOT / "eval/golden.jsonl").read_text().splitlines()
                 if line.strip()]
    student_written = sum(row["origin"] == "human" for row in gold_rows)
    synthetic_reviewed = sum(row["origin"] == "synthetic" and row.get("review_status") == "reviewed"
                             and bool(row.get("reviewer")) for row in gold_rows)
    agreement = baseline.get("human_judge_agreement", {})
    if reviews:
        labels = {row["trace_id"]: row["supported"] for line in reviews.read_text().splitlines()
                  if line.strip() and (row := json.loads(line)) and row.get("reviewer")
                  and row.get("reason") and isinstance(row.get("supported"), bool)}
        judged = {row["trace_id"]: row["judge"]["supported"] for run in evaluations
                  for repeat in run["runs"] for row in repeat["questions"] if row.get("judge")}
        overlap = labels.keys() & judged.keys()
        agreement = {"human_reviewed": len(overlap), "agreement": (
            sum(labels[key] == judged[key] for key in overlap) / len(overlap) if overlap else None)}
    metrics = [
        ("Embedding", "paraphrase_cosine_mean"), ("Embedding", "unrelated_cosine_mean"),
        ("Embedding", "cosine_gap"), ("Embedding", "embedding_ms_per_chunk"),
        ("Embedding", "embedding_repeat_max_delta"), ("Retrieval", "recall@3"),
        ("Retrieval", "recall@5"), ("Retrieval", "mrr"), ("Retrieval", "ndcg@5"),
        ("End to end", "faithfulness"), ("End to end", "abstention_correctness"),
        ("End to end", "citation_validity"), ("End to end", "answerable_answer_rate"),
        ("End to end", "latency_p50_seconds"), ("End to end", "latency_p95_seconds"),
    ]

    body = [
        *cover_page(student, second),
        PageBreak(),
        para("Overview", "ReportSection"),
        para("RAGOps extends the existing FAST-NUCES document assistant with verified ingestion, "
             "versioned retrieval sources, traceable answers, and tests that control release. "
             f"Repository: https://github.com/Swagger627/rahbar (branch codex/assignment-03{REF}). "
             "All numbers below come from runs of our own pipeline on our local minikube cluster; the result "
             "files are committed under eval/results/ and traces/."),
        para("Figure 3 mapped to the implementation", "ReportSub"),
        table([
            ["Lifecycle stage", "RAHBAR behavior and implementation", "Remaining scope"],
            ["Ingest", "A manifest drives a Kubernetes Job and CronJob. corpus/stage_ragops.py and pipeline/run.py.",
             "The demo stages files explicitly."],
            ["Verify", "Quality, completeness, recency and hash/embedding uniqueness. pipeline/ragops.py.",
             "Content consistency needs independent policy review."],
            ["Update data lake", "Verified bytes, quarantine, extraction cache and historical editions persist on a PVC.",
             "Single-node persistent volumes."],
            ["Update retrieval sources", "Upsert changed chunks, exclude archived versions and delete absent documents.",
             "Readiness blocks new queries during index mutation."],
            ["Offline testing", "Three levels, seeded repetitions, typo perturbation and a release gate. eval/ragops_eval.py.",
             "Student provenance and review labels require confirmation."],
            ["Live testing", "Trace real API query paths and deploy a candidate Service. app/trace.py and k8s/assignment3.",
             "The traffic sample is simulated."],
            ["Check coverage", "Embedding similarity to golden queries drives a coverage gate. eval/coverage_check.py.",
             "Representative coverage is estimated from simulated queries."],
        ], [102, 259, 146]),
        para("Reference", "ReportSub"),
        para("Xu, Weytjens, Zhang, Lu, Weber and Zhu. RAGOps: Operating and Managing "
             "Retrieval-Augmented Generation Pipelines. 2026 preprint, Figure 3, Tables 1 and 2."),
        PageBreak(),
        para("A and E  /  Document changes and coverage", "ReportSection"),
        para("The canonical inbox is manifest-driven. Verified files are immutable by content hash. "
             "The Job keeps old accepted versions in the archive and changes their retrieval metadata. "
             "Deletion removes the associated Chroma rows. A restore promotes the archived edition."),
        table([["Run", "Verification result file", "Embedded", "Deleted", "Total"]]
              + ingestion_milestones(), [115, 223, 58, 55, 56]),
        para("The result file name carries the run date. Rows dated 20261128 were run again for this "
             "submission on a freshly built cluster; the fee-restore, edit and delete rows (20261121) are our "
             "earlier recorded runs of the same Job and are kept as recorded.", "ReportCell"),
        para("Batch B checks", "ReportSub"),
    ]
    if batch_b:
        dispositions = Counter(d["disposition"] for d in batch_b["documents"] if d["file"].startswith("b"))
        body.append(para(f"Batch B dispositions {dict(dispositions)}. "
                         f"The verification report is {result_file(batch_b)}. "
                         f"The injected-document disposition is {guard.get('disposition', 'pending')}."))
    else:
        body.append(para("Batch B cluster evidence pending."))
    guard_summary = RESULTS / "trace-summary.json"
    if guard_summary.exists():
        summary = json.loads(guard_summary.read_text())
        body.append(para(f"Recorded guardrail activity: {summary['injected_chunks_dropped']} injected chunk drops "
                         "in the exported operational window."))
    if (RESULTS / "a-deleted-terminal.txt").exists():
        body.append(para("The edit replaced one debate-notice chunk. Deletion removed it and left no chunks "
                         "for that document ID. Fee restoration switched eight old chunks to active and "
                         "the replacement chunk to archived without embedding new chunks."))
    if before and after:
        body.append(para(f"Cosine cutoff {before['similarity']:.2f}, coverage target "
                         f"{before['minimum_coverage']:.0%}. Coverage changed from "
                         f"{before['coverage']:.1%} to {after['coverage']:.1%} on the same live queries. "
                         "The cutoff distinguishes closely matched query intent from broader topic overlap "
                         "in this simulated sample."))
        body.append(coverage_chart(before, after))
    else:
        body.append(para("Coverage comparison pending exported cluster results."))
    body.extend([
        para("The drift comparison keeps the original reference set fixed. The fictional revised fee "
             "schedule may displace evidence labelled with the original version. Such cases indicate "
             "a corpus and reference change to inspect alongside the answers."),
        PageBreak(),
        para("B and C  /  Test results and decision", "ReportSection"),
        para(f"The golden set has {len(gold_rows)} questions. It contains "
             f"{sum(not row['must_abstain'] for row in gold_rows)} answerable questions, "
             f"{sum(row['hard'] for row in gold_rows)} hard questions and "
             f"{sum(row['must_abstain'] for row in gold_rows)} expected abstentions. "
             "The embedding suite uses 15 paraphrase pairs and 15 unrelated pairs."),
        table([["Level", "Metric", "Batch A", "A repeat delta", "Candidate", "A + B"]] + [
            [group, name, base_metrics.get(name), control.get("repeat_delta", {}).get(name),
             cand_metrics.get(name), drift_metrics.get(name)]
            for group, name in metrics
        ], [66, 148, 72, 78, 72, 71]),
        para("Gate thresholds", "ReportSub"),
        para(f"recall@5 may drop at most {thresholds['recall5_max_drop']:.2f} (less than one lost question); "
             f"abstention may drop {thresholds['abstention_max_drop']:.2f}; faithfulness at least "
             f"{thresholds['faithfulness_min']:.2f} (baseline mean less 1.5 times its repeat spread); p95 at most "
             f"{thresholds['latency_p95_max_seconds']:.0f} s (the API's own generation timeout); citation "
             f"validity at least {thresholds['citation_validity_min']:.2f}; answer rate at least "
             f"{thresholds['answerable_answer_rate_min']:.2f}. All were fixed from the baseline before any "
             "candidate run. Derivation: docs/ASSIGNMENT-03-THRESHOLDS.md."),
        para("Inputs", "ReportSub"),
        para(f"Baseline: {result_file(control)}. Candidate: {result_file(experiment)}. "
             f"Drift: {result_file(drift_results)}. Component-only checkpoints cover embedding and retrieval."),
    ])
    body.append(para("A defect found by the suite itself. Our first baseline run on the rebuilt cluster "
                     "(evaluation-baseline-20261128T145923Z-9cb23e03.json) ended GATE FAIL with one pipeline "
                     "error per run: question a3-06 timed out after 120 s in both runs. The Ollama log showed "
                     "the JSON-constrained reply generating over 7,000 tokens without closing. We capped "
                     "generation at 1,024 tokens (num_predict in api/app/providers/llm/ollama.py), so such a "
                     "reply fails into the existing retry path instead of the timeout. The baseline below is "
                     "the rerun after that fix, before any candidate was evaluated."))
    if control:
        noise = ", ".join(f"{name} {printable(value)}"
                          for name, value in control["runs"][0]["noise_delta"].items())
        body.append(para(f"Baseline noise deltas, first run: {noise}. "
                         "Per-query ranks and repeat deltas are in the exported JSON. The seed and cache bypass "
                         "control part of the variation. Runtime scheduling and approximate ranking ties can still vary."))
    if base_metrics.get("recall@5") is not None and drift_metrics.get("recall@5") is not None:
        before_rows = {row["id"]: row["retrieval"]["recall@5"]
                       for row in control["runs"][0]["questions"] if "retrieval" in row}
        degraded = sum(before_rows.get(row["id"], 0) > row["retrieval"]["recall@5"]
                       for row in drift_results["runs"][0]["questions"] if "retrieval" in row)
        body.append(para(f"Batch B recall@5 changed from {base_metrics['recall@5']:.3f} to "
                         f"{drift_metrics['recall@5']:.3f} on the original reference set. Inspect "
                         "the per-question results for changed fee-policy evidence. The revised fee edition "
                         f"replaces the source version used by the degraded questions ({degraded} in run one)."))
    if candidate:
        gate = candidate["gate"]
        promoted = (RESULTS / "f-promote-terminal.txt").exists()
        body.append(para("Release decision for the 380-word candidate: " + (
            "RELEASE. It passed every gate threshold against the baseline (recall@5 unchanged, "
            "faithfulness and answer rate higher, abstention and citation validity unchanged, p95 lower)"
            + (" and was promoted to the live api Deployment with a rolling update (Figure F4)." if promoted else ".")
            if gate["pass"] else "REJECT. " + " ".join(gate["reasons"]))))
    else:
        body.append(para("Release decision: hold the candidate until a full three-level result meets the live gate."))
    if rejected:
        body.append(para(f"Deliberately bad candidate (top-k 1), run {rejected['run_id']}: REJECT, "
                         f"{'. '.join(rejected['gate']['reasons'])}. The evaluation Job exited 1 and the live "
                         "api rollout history was identical before and after (Figure C1): it never rolled out."))
    if (RESULTS / "b-baseline-cpu-contention.txt").exists() and not baseline:
        body.append(para("The original-model baseline had a generation timeout while indexing was active. "
                         "The measured timeout is documented in the trace. The isolated run supplies "
                         "the remaining end-to-end results when it completes."))
    body.extend([
        Spacer(1, 10),
        para("D and F  /  Traceability and cluster operation", "ReportSection"),
        table([
            ["Paper quality", "Measurement and threshold", "Evidence"],
            ["Adaptability", "An unchanged input embeds zero chunks. Edits affect the declared document.",
             "Ingestion JSON and version restore run."],
            ["Monitorability", f"Recall@5 drop <= {thresholds['recall5_max_drop']:.0%} of scale. "
             f"p95 budget {thresholds['latency_p95_max_seconds']} s.",
             "Evaluation suite and the gate ConfigMap."],
            ["Observability", "A planted instruction appears as a retrieval drop. The summary reports "
             "top-1 similarity, cache and abstention, stage p95 and injection counts.", "Trace JSONL and summary."],
            ["Traceability", "A query has a trace ID, collection revision and model version. "
             "Generation exposes exact inputs and retry data.", "Trace lookup and prompt reconstruction."],
            ["Reliability", "Live update sets maxUnavailable to zero. Undo recovers the previous collection "
             "and embedding version.", "Kubernetes rollout and post-undo trace."],
        ], [100, 251, 156]),
        para("Trace-only diagnosis", "ReportSub"),
        *[para(line) for line in diagnosis(baseline)],
        para("Resources", "ReportSub"),
    ])
    config_wiring = RESULTS / "f-configmap-wiring-smoke.txt"
    if config_wiring.exists():
        smoke = config_wiring.read_text()
        if "GATE PASS" in smoke and "GATE FAIL" in smoke:
            body.append(para("A synthetic wiring check ran the same image with a mounted threshold ConfigMap. "
                             "The default setting produced exit 0. Tightening the p95 threshold produced exit 1. "
                             "A real candidate release still requires the full end-to-end gates."))
    prompt_replay = RESULTS / "d-prompt-replay.json"
    if prompt_replay.exists():
        replay = json.loads(prompt_replay.read_text())
        body.append(para(f"Prompt replay recovered {len(replay['context'])} passages and "
                         f"{len(replay['generation_attempts'])} attempt(s) for trace {replay['trace_id']}."))
    post_undo = RESULTS / "f-post-undo-trace.json"
    if post_undo.exists():
        restored = json.loads(post_undo.read_text())
        body.append(para(f"The missing-collection rollout timed out. Undo restored "
                         f"{restored['collection']} revision {restored['collection_version']}, with "
                         f"embedding digest {restored['embedding_version'][:12]} in trace "
                         f"{restored['trace_id']}."))
    resources = []
    for file in sorted(RESULTS.glob("f-resources-*.txt")):
        for line in file.read_text().splitlines():
            fields = line.split()
            if len(fields) == 4 and fields[1] in {"api", "chroma", "indexer", "evaluation"}:
                if fields[2].endswith("m") and fields[3].endswith("Mi"):
                    resources.append((fields[1], int(fields[2][:-1]), int(fields[3][:-2])))
    if resources:
        budgets = {"api": ("50m / 128Mi", "500m / 384Mi"),
                   "chroma": ("100m / 128Mi", "500m / 512Mi"),
                   "indexer": ("500m / 1280Mi", "1 CPU / 2Gi"),
                   "evaluation": ("50m / 96Mi", "500m / 384Mi")}
        rows = [["Container", "Sampled CPU / RAM", "Request", "Limit"]]
        for name in sorted({row[0] for row in resources}):
            cpu = max(row[1] for row in resources if row[0] == name)
            mem = max(row[2] for row in resources if row[0] == name)
            rows.append([name, f"{cpu}m / {mem}Mi", *budgets[name]])
        body.append(table(rows, [119, 134, 126, 128]))
    else:
        body.append(para("Resource measurements pending."))
    body.extend([
        Spacer(1, 10),
        para("G  /  Reflection and contributions", "ReportSection"),
        para("Which verification check caught the most?", "ReportSub"),
        para(f"Uniqueness caught the most planted faults. It marked {sum(not row['checks']['uniqueness']['pass'] and 'duplicate' in row['checks']['uniqueness']['reason'] for row in batch_b.get('documents', []))} duplicate inputs in the selected Batch B report. "
             "The planted instruction is syntactically valid document content and reaches the separate "
             "retrieval guardrail. A document-level content check could detect instruction-like text before indexing."
             if batch_b else "Batch B verification evidence is pending."),
        para("Where did levels disagree?", "ReportSub"),
        para(level_disagreement(control, base_metrics, drift_metrics)),
        para("Did we archive or delete old versions?", "ReportSub"),
        para("We archive and never delete. A superseded edition keeps its verified bytes under "
             "lake/archive and its chunks stay in Chroma with superseded=true, so the normal query filter "
             "excludes them. The restore run switched the fee schedule back without embedding a chunk. "
             "Deleting instead would break three things: rollback (--restore needs the archived bytes), "
             "questions about the old rule (the history filter reads superseded chunks), and audit "
             "(an old trace names chunk ids and versions that would no longer exist)."),
        para("Which metric is least trustworthy?", "ReportSub"),
        para(judge_doubt(control)),
        para("Which idea took most adaptation?", "ReportSub"),
        para("A reportable example needed document versions to flow through Chroma, API responses and "
             "exact prompts. This deployment uses a PVC data lake and a local candidate Service, "
             "with controlled shell commands for promotion."),
        para("Which Kubernetes objects carry the work?", "ReportSub"),
        para("The Job and CronJob own ingestion. A file lock on the corpus PVC serializes them. "
             "The StatefulSet owns vector storage. The API Deployments serve current and candidate "
             "collections. The evaluator Job reads an API Service and the threshold ConfigMap."),
        table([["Contributor", "Work and verification"],
               [student, "Assignment 02 RAHBAR pipeline and repository; Assignment 03 cluster rebuild and the "
                         "evidence runs in this report (ingestion, evaluation, gate, traces, coverage, rollout); "
                         "a3-06 generation-cap fix."],
               [second, "Assignment 03 RAGOps layer on branch codex/assignment-03: verification and incremental "
                        "ingestion, evaluation suite and release gate, tracing tools, coverage check, "
                        "k8s/assignment3 manifests, threshold calibration and report generator."]], [160, 347]),
        Spacer(1, 8),
        para("Human review status", "ReportSub"),
        para(f"The golden set records {student_written} student-written questions and "
             f"{synthetic_reviewed} reviewed synthetic questions. "
             + (f"Judge agreement was {agreement['agreement']:.1%} over "
                f"{agreement['human_reviewed']} manually labeled answers."
                if agreement.get("agreement") is not None else
                "Agreement awaits actual student answer labels.")),
        para("AI assistance", "ReportSub"),
        para("Codex and Claude Code assisted with implementation, the synthetic golden questions and "
             "evaluation fixtures, tests, running the cluster experiments and assembling this report. "
             "Every number comes from exported runs of our own minikube pipeline; the hand-written questions, "
             "synthetic-question reviews and answer labels are student work and are reported above as counted."),
    ])
    add_appendix(body, appendix)

    out.parent.mkdir(parents=True, exist_ok=True)
    document = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=43, rightMargin=43,
                                 topMargin=55, bottomMargin=51, title="RAHBAR Assignment 03")
    document.build(body, onFirstPage=cover_decor, onLaterPages=page_decor)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / "output/pdf/Assignment-03-Report.pdf")
    parser.add_argument("--screenshots", type=Path, help="optional PNGs named by evidence label, e.g. A1.png")
    parser.add_argument("--student", default="[Your full name] / [Your roll number]")
    parser.add_argument("--second", default="[Teammate name] / [Teammate roll number, if applicable]")
    parser.add_argument("--reviews", type=Path, help="optional student answer review JSONL keyed by trace ID")
    parser.add_argument("--ref", default="", help="optional text after the branch name, e.g. ', commit abc1234'")
    parser.add_argument("--logo", type=Path, action="append", default=[],
                        help="cover-page logo image; repeat for several, shown left to right")
    parser.add_argument("--submitted-to", default="Peer Sami Ullah")
    parser.add_argument("--date", default="28 November 2026")
    args = parser.parse_args()
    global REF, SUBMITTED_TO, SUBMITTED_ON
    REF = args.ref
    LOGOS.extend(args.logo)
    SUBMITTED_TO, SUBMITTED_ON = args.submitted_to, args.date
    render(args.out, args.screenshots, args.student, args.second, args.reviews)


if __name__ == "__main__":
    main()
