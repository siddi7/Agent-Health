const { Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell,
        WidthType, ShadingType, BorderStyle, AlignmentType, convertInchesToTwip } = require("docx");
const fs = require("fs");

const NAVY = "1B2A4A";
const TEAL = "0E7C7B";
const RED = "C0392B";
const AMBER = "B8860B";
const GREEN = "1E7B3E";
const GREY = "595959";
const LIGHT = "F2F5F5";

const doc = new Document({
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 }, // US Letter
        margin: { top: 460, bottom: 460, left: 720, right: 720 },
      },
    },
    children: [
      new Paragraph({
        children: [new TextRun({ text: "Project Health Reporting Agent", bold: true, size: 32, color: NAVY })],
        spacing: { after: 20 },
      }),
      new Paragraph({
        children: [new TextRun({ text: "RAG Methodology — One-Page Reference", size: 21, color: TEAL, bold: true })],
        spacing: { after: 20 },
      }),
      new Paragraph({
        children: [new TextRun({ text: "Prepared for the Zycus AI Engineer Intern technical assignment · Sravan Kumar Reddy", size: 15, color: GREY, italics: true })],
        border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: "CCCCCC", space: 3 } },
        spacing: { after: 90 },
      }),

      new Paragraph({
        children: [new TextRun({ text: "Design principle", bold: true, size: 19, color: NAVY })],
        spacing: { before: 20, after: 30 },
      }),
      new Paragraph({
        children: [new TextRun({
          text: "RAG status comes from a deterministic, weighted scoring engine over five signals — not an LLM's judgment call. An LLM is used only downstream, to translate the already-fixed status and evidence into a fluent executive paragraph. This keeps the number leadership escalates on reproducible and auditable, while still reading naturally.",
          size: 17, color: "222222",
        })],
        spacing: { after: 80 },
      }),

      new Paragraph({
        children: [new TextRun({ text: "The Five Pillars", bold: true, size: 19, color: NAVY })],
        spacing: { before: 20, after: 40 },
      }),

      pillarTable(),

      new Paragraph({ spacing: { after: 80 }, children: [] }),

      new Paragraph({
        children: [new TextRun({ text: "Composite Score → RAG Mapping", bold: true, size: 19, color: NAVY })],
        spacing: { before: 20, after: 40 },
      }),
      ragTable(),

      new Paragraph({ spacing: { after: 60 }, children: [] }),
      new Paragraph({
        children: [
          new TextRun({ text: "Override triggers: ", bold: true, size: 17, color: NAVY }),
          new TextRun({
            text: "any single pillar can force Red regardless of the composite average — e.g. a critical-path task at zero/negative float, or a third or more of open work already past its baseline finish date. This stops four healthy pillars from diluting one severe structural risk.",
            size: 17, color: "222222",
          }),
        ],
        spacing: { after: 80 },
      }),

      new Paragraph({
        children: [new TextRun({ text: "Handling Missing & Messy Data", bold: true, size: 19, color: NAVY })],
        spacing: { before: 20, after: 40 },
      }),
      new Paragraph({
        children: [new TextRun({
          text: "Every pillar reports a confidence (0–1) alongside its score. Where source data is thin or absent (e.g. no cost columns in either sample export, or a sheet with no native RAG column at all), the pillar blends toward a neutral default in proportion to (1 − confidence) instead of crashing to zero or silently guessing. Report-level data-completeness is surfaced too, with a caveat below 70% to confirm with the PM before escalating.",
          size: 17, color: "222222",
        })],
        spacing: { after: 80 },
      }),

      new Paragraph({
        children: [new TextRun({ text: "Explicit Assumptions", bold: true, size: 19, color: NAVY })],
        spacing: { before: 20, after: 40 },
      }),
      ...bulletList([
        "Budget/cost data is absent from both sample plans. The Budget pillar defaults to a neutral 100/100 at 0% confidence (documented, not hidden) and activates automatically once a Planned/Actual Cost column appears in an export.",
        "Schedule slippage is read against the PM's own re-baselined Start/Finish and Variance fields, not original contract dates — a re-baseline is measured against the new commitment, as a PMO would.",
        "Sentiment is read via a conservative escalation-language lexicon (\u201Cpending\u201D, \u201Cblocked\u201D, \u201Cescalate\u201D, etc.) over free-text comments — simple and auditable for the score; an optional LLM pass in narrative.py adds nuance to the write-up only.",
        "WBS depth is read from whichever of Level or Ancestors is populated, since the two sample files use different columns for the same concept.",
      ]),
    ],
  }],
});

function bulletList(items) {
  return items.map(text => new Paragraph({
    bullet: { level: 0 },
    children: [new TextRun({ text, size: 17, color: "222222" })],
    spacing: { after: 40 },
  }));
}

function headerCell(text, width, color) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: { type: ShadingType.CLEAR, fill: color },
    margins: { top: 40, bottom: 40, left: 90, right: 90 },
    children: [new Paragraph({ children: [new TextRun({ text, bold: true, size: 16, color: "FFFFFF" })] })],
  });
}
function bodyCell(text, width, opts = {}) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    margins: { top: 40, bottom: 40, left: 90, right: 90 },
    shading: opts.fill ? { type: ShadingType.CLEAR, fill: opts.fill } : undefined,
    children: [new Paragraph({ children: [new TextRun({ text, size: 16, bold: !!opts.bold, color: opts.color || "222222" })] })],
  });
}

function pillarTable() {
  const widths = [1700, 900, 3600, 3200];
  const rows = [
    new TableRow({ children: [
      headerCell("Pillar", widths[0], NAVY),
      headerCell("Weight", widths[1], NAVY),
      headerCell("What it measures", widths[2], NAVY),
      headerCell("Primary source fields", widths[3], NAVY),
    ]}),
    row(["Schedule Performance", "35%", "Actual % complete vs. time-elapsed expectation (a schedule-performance-index proxy), plus net day variance and critical-path float depletion.", "% Complete, Baseline Start/Finish, Variance, Total Float, Critical?"], widths),
    row(["Milestone Health", "20%", "Share of tasks/phases whose baseline finish date has already passed while still incomplete.", "Baseline Finish, Status, Phase/Milestone, Level"], widths),
    row(["Blocker / Risk Density", "20%", "Proportion of active work that is On Hold or explicitly flagged At Risk.", "On Hold?, At Risk?, Status"], widths),
    row(["Stakeholder Sentiment", "15%", "Escalation/stall language detected in free-text status commentary.", "Status Comment, Comments"], widths),
    row(["Budget Burn", "10%", "Planned vs. actual cost (Cost Performance Index). Held neutral — see Assumptions — until cost data is available.", "Planned Cost, Actual Cost (not present in sample data)"], widths),
  ];
  return new Table({ width: { size: 9400, type: WidthType.DXA }, columnWidths: widths, rows });
}

function row(cells, widths) {
  return new TableRow({ children: cells.map((c, i) => bodyCell(c, widths[i])) });
}

function ragTable() {
  const widths = [1400, 3000, 5000];
  const rows = [
    new TableRow({ children: [
      headerCell("Status", widths[0], NAVY),
      headerCell("Composite score", widths[1], NAVY),
      headerCell("Meaning", widths[2], NAVY),
    ]}),
    new TableRow({ children: [
      bodyCell("Green", widths[0], { bold: true, color: "FFFFFF", fill: GREEN }),
      bodyCell("\u2265 80 / 100, no override triggers", widths[1]),
      bodyCell("On track. Routine PM ownership, no leadership action needed.", widths[2]),
    ]}),
    new TableRow({ children: [
      bodyCell("Amber", widths[0], { bold: true, color: "FFFFFF", fill: AMBER }),
      bodyCell("60–79 / 100", widths[1]),
      bodyCell("At risk but recoverable. Needs PM attention this week; leadership visibility recommended.", widths[2]),
    ]}),
    new TableRow({ children: [
      bodyCell("Red", widths[0], { bold: true, color: "FFFFFF", fill: RED }),
      bodyCell("< 60 / 100, OR any hard override triggered", widths[1]),
      bodyCell("Requires leadership intervention this week — one or more structural risks, regardless of how healthy other pillars look.", widths[2]),
    ]}),
  ];
  return new Table({ width: { size: 9400, type: WidthType.DXA }, columnWidths: widths, rows });
}

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync("RAG_Methodology.docx", buf);
  console.log("Wrote RAG_Methodology.docx");
});
