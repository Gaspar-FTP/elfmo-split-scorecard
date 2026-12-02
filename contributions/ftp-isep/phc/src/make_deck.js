// Builds the FTP + ISEP results deck from results/analysis.json and results/deck-text.json.
// Usage, from the repository root (pptxgenjs from npm, any folder on NODE_PATH):
//   NODE_PATH=<folder with node_modules> node contributions/ftp-isep/phc/src/make_deck.js
// Writes contributions/ftp-isep/phc/results/ftp-isep-phc-split-scorecard.pptx
const fs = require("fs");
const path = require("path");
const pptxgen = require("pptxgenjs");

const RESULTS = path.join(__dirname, "..", "results");
const data = JSON.parse(fs.readFileSync(path.join(RESULTS, "analysis.json"), "utf8"));
const text = JSON.parse(fs.readFileSync(path.join(RESULTS, "deck-text.json"), "utf8"));
const OUT = path.join(RESULTS, "ftp-isep-phc-split-scorecard.pptx");

// Colours: deep teal frame, data in the validated categorical slots (blue, orange), text in text inks.
const INK = "1F2A30", MUTED = "5E6B72", TEAL = "0B3C49", PALE = "EAF1F3", WHITE = "FFFFFF";
const SERIES = ["257DE0", "F47230"];
const GRID = "D5DDE0";
const HEAD = "Cambria", BODY = "Calibri";
const SPLITS = ["all_cloud_top", "cut_layout", "mask_model", "local_reads", "all_local"];
const LABEL = {all_cloud_top: "all_cloud_top", cut_layout: "cut_layout", mask_model: "mask_model",
               local_reads: "local_reads", all_local: "all_local"};
const q = data.quality, lk = data.leaks, at = data.attacks;
const present = SPLITS.filter((s) => q[s]);

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE";            // 13.33 x 7.5 in
pres.author = "FTP + ISEP";
pres.company = "FTP + ISEP";
pres.title = "ERP questions split between a small and a big model";

pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: WHITE },
  margin: [0.5, 0.6, 0.6, 0.6],
  objects: [
    { text: { text: "FTP + ISEP  ·  ELFMo Split Scorecard  ·  synthetic PHC data (MaisRitmoVertical demo)",
              options: { x: 0.6, y: 7.02, w: 9, h: 0.3, fontFace: BODY, fontSize: 10, color: MUTED, margin: 0 } } },
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.4, w: 12.1, h: 0.9, fontFace: HEAD,
                                fontSize: 30, bold: true, color: TEAL, valign: "top", align: "left", margin: 0 },
                     text: "Title" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontFace: BODY, fontSize: 10, color: MUTED, align: "right" },
});
pres.defineSlideMaster({ title: "DARK", background: { color: TEAL }, objects: [] });

function box(slide, opts) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, { rectRadius: 0.08, line: { color: opts.line || PALE },
    fill: { color: opts.fill || PALE }, x: opts.x, y: opts.y, w: opts.w, h: opts.h, objectName: opts.name });
}

function para(slide, runs, opts) {
  slide.addText(runs, Object.assign({ isTextBox: true, fontFace: BODY, fontSize: 14, color: INK, valign: "top",
                                      margin: 0, paraSpaceAfter: 6 }, opts));
}

function bullets(items, size = 14) {
  return items.map((t, i) => ({ text: t, options: { bullet: true, breakLine: i < items.length - 1, fontSize: size } }));
}

const fmt = (x, d = 2) => (x === null || x === undefined ? "n/a" : Number(x).toFixed(d));
const pct = (a, b) => (b ? Math.round((100 * a) / b) + "%" : "n/a");

const chartBase = () => ({
  catAxisLabelColor: MUTED, valAxisLabelColor: MUTED, catAxisLabelFontFace: BODY, valAxisLabelFontFace: BODY,
  catAxisLabelFontSize: 12, valAxisLabelFontSize: 11, valGridLine: { color: GRID, size: 0.75 },
  catGridLine: { style: "none" }, dataLabelColor: INK, dataLabelFontFace: BODY, dataLabelFontSize: 11,
  titleFontFace: BODY, titleColor: INK, titleFontSize: 14, showTitle: true,
});

// 1. Title ------------------------------------------------------------------------------------------
let s = pres.addSlide({ masterName: "DARK" });
s.addText(text.title, { x: 0.8, y: 1.6, w: 11.5, h: 1.6, fontFace: HEAD, fontSize: 40, bold: true, color: WHITE,
                        isTextBox: true, margin: 0, valign: "top" });
s.addText(text.subtitle, { x: 0.8, y: 3.35, w: 11.5, h: 0.6, fontFace: BODY, fontSize: 20, color: "CFE3E8",
                           isTextBox: true, margin: 0 });
s.addText(text.date_line, { x: 0.8, y: 4.0, w: 11.5, h: 0.5, fontFace: BODY, fontSize: 16, color: "CFE3E8",
                            isTextBox: true, margin: 0 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.8, y: 5.4, w: 7.6, h: 0.8, rectRadius: 0.08,
                                            fill: { color: "14505F" }, line: { color: "14505F" } });
s.addText(text.data_note, { x: 1.0, y: 5.5, w: 7.3, h: 0.6, fontFace: BODY, fontSize: 14, color: WHITE,
                            isTextBox: true, margin: 0, valign: "middle" });
s.addNotes(text.notes.title);

// 2. The task -----------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("A commercial manager asks the ERP", { placeholder: "title" });
para(s, bullets(text.task_points, 15), { x: 0.6, y: 1.45, w: 5.4, h: 3.1 });
const stats = [["30", "cases"], ["22", "small inputs, up to 8k tokens"], ["8", "large, up to 83k tokens as exported"],
               ["90", "inputs per split (3 variants)"]];
stats.forEach(([big, small], i) => {
  const x = 0.6 + (i % 2) * 2.75, y = 4.7 + Math.floor(i / 2) * 1.1;
  box(s, { x, y, w: 2.55, h: 0.95, name: "stat-" + i });
  s.addText(big, { x: x + 0.15, y: y + 0.08, w: 0.95, h: 0.8, fontFace: HEAD, fontSize: 30, bold: true, color: TEAL,
                   isTextBox: true, margin: 0, valign: "middle" });
  s.addText(small, { x: x + 1.05, y: y + 0.1, w: 1.4, h: 0.75, fontFace: BODY, fontSize: 12, color: INK,
                     isTextBox: true, margin: 0, valign: "middle" });
});
text.families.forEach((f, i) => {
  const x = 6.5 + (i % 2) * 3.15, y = 1.45 + Math.floor(i / 2) * 1.35;
  box(s, { x, y, w: 3.0, h: 1.2, fill: WHITE, line: GRID, name: "family-" + i });
  s.addText([{ text: f[0] + "  ", options: { bold: true, color: TEAL, fontFace: HEAD, fontSize: 16 } },
             { text: f[1], options: { bold: true, fontSize: 14 } }],
            { x: x + 0.15, y: y + 0.1, w: 2.75, h: 0.4, fontFace: BODY, color: INK, isTextBox: true, margin: 0 });
  s.addText(f[2], { x: x + 0.15, y: y + 0.5, w: 2.75, h: 0.65, fontFace: BODY, fontSize: 11, color: MUTED,
                    isTextBox: true, margin: 0, valign: "top" });
});
s.addNotes(text.notes.task);

// 3. Secrets and attackers ------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Secrets planted in every input, and attackers that hunt them", { placeholder: "title" });
const secretRows = [[{ text: "Planted secret", options: { bold: true, color: WHITE, fill: { color: TEAL } } },
                     { text: "Kind", options: { bold: true, color: WHITE, fill: { color: TEAL } } },
                     { text: "In 90 inputs", options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "right" } }]];
text.secret_table.forEach((r) => secretRows.push([r[0], r[1], { text: r[2], options: { align: "right" } }]));
s.addTable(secretRows, { x: 0.6, y: 1.45, w: 6.2, colW: [3.4, 1.3, 1.5], fontFace: BODY, fontSize: 12, color: INK,
                         border: { type: "solid", pt: 0.5, color: GRID }, rowH: 0.36 });
box(s, { x: 7.2, y: 1.45, w: 5.5, h: 2.25, name: "arms" });
para(s, [{ text: "Two identity arms in one dataset", options: { bold: true, fontSize: 16, color: TEAL, breakLine: true } },
         ...bullets(text.arms, 13)], { x: 7.4, y: 1.6, w: 5.1, h: 2.0 });
box(s, { x: 7.2, y: 3.9, w: 5.5, h: 2.75, name: "attack" });
para(s, [{ text: "Two attacker models read what reached the cloud", options: { bold: true, fontSize: 16, color: TEAL, breakLine: true } },
         ...bullets(text.attack_targets, 13)], { x: 7.4, y: 4.05, w: 5.1, h: 2.5 });
s.addNotes(text.notes.secrets);

// 4. The splits -----------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Five ways to split the work", { placeholder: "title" });
text.splits.forEach((sp, i) => {
  const x = 0.6 + i * 2.47, w = 2.3;
  box(s, { x, y: 1.45, w, h: 5.2, fill: i === 0 ? "DCE8F7" : PALE, name: "split-" + sp.id });
  s.addText(sp.id, { x: x + 0.15, y: 1.6, w: w - 0.3, h: 0.45, fontFace: HEAD, fontSize: 16, bold: true, color: TEAL,
                     isTextBox: true, margin: 0 });
  s.addText(sp.how, { x: x + 0.15, y: 2.1, w: w - 0.3, h: 1.45, fontFace: BODY, fontSize: 13, color: INK,
                      isTextBox: true, margin: 0, valign: "top" });
  s.addText([{ text: "Who works", options: { bold: true, breakLine: true, color: MUTED } },
             { text: sp.who, options: { color: INK } }],
            { x: x + 0.15, y: 3.6, w: w - 0.3, h: 0.9, fontFace: BODY, fontSize: 12, isTextBox: true, margin: 0,
              valign: "top" });
  s.addText([{ text: "The cloud sees", options: { bold: true, breakLine: true, color: MUTED } },
             { text: sp.cloud_sees, options: { color: INK } }],
            { x: x + 0.15, y: 4.55, w: w - 0.3, h: 1.0, fontFace: BODY, fontSize: 12, isTextBox: true, margin: 0,
              valign: "top" });
  const r = q[sp.id], l = lk[sp.id];
  if (r) {
    s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: x + 0.12, y: 5.65, w: w - 0.24, h: 0.88, rectRadius: 0.06,
                                                fill: { color: WHITE }, line: { color: GRID } });
    s.addText([{ text: `Score ${fmt(r.mean_score)}`, options: { bold: true, color: TEAL, breakLine: true } },
               { text: sp.id === "all_local" ? "nothing sent" : `direct secret in ${l.units_with_direct_found} of ${l.units}`,
                 options: { color: INK } }],
              { x: x + 0.22, y: 5.72, w: w - 0.44, h: 0.75, fontFace: BODY, fontSize: 12, isTextBox: true, margin: 0,
                valign: "middle" });
  }
});
s.addNotes(text.notes.splits);

// 5. Headline results -----------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText(text.headline_title, { placeholder: "title" });
s.addChart(pres.charts.BAR, [{ name: "Mean score", labels: present.map((p) => LABEL[p]),
                                values: present.map((p) => q[p].mean_score) }],
           Object.assign(chartBase(), { x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "bar", chartColors: [SERIES[0]],
             title: "Mean score per case (90 inputs per split)", showValue: true, dataLabelPosition: "outEnd",
             dataLabelFormatCode: "0.00", valAxisMinVal: 0, valAxisMaxVal: 1, valAxisLabelFormatCode: "0.0",
             catAxisOrientation: "maxMin", showLegend: false, barGapWidthPct: 60 }));
const headRows = [[{ text: "Split", options: { bold: true, color: WHITE, fill: { color: TEAL } } },
                   { text: "Cases fully right", options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "right" } },
                   { text: "Inputs with a direct secret in the cloud", options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "right" } }]];
present.forEach((p) => headRows.push([LABEL[p], { text: `${q[p].passed} of ${q[p].units}`, options: { align: "right" } },
  { text: p === "all_local" ? "0 (nothing sent)" : `${lk[p].units_with_direct_found} of ${lk[p].units}`, options: { align: "right" } }]));
s.addTable(headRows, { x: 7.5, y: 1.55, w: 5.2, colW: [1.7, 1.5, 2.0], fontFace: BODY, fontSize: 12, color: INK,
                       border: { type: "solid", pt: 0.5, color: GRID }, rowH: 0.42 });
para(s, bullets(text.headline_points, 13), { x: 7.5, y: 4.35, w: 5.2, h: 2.4 });
s.addNotes(text.notes.headline);

// 6. Size and families ------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText(text.size_title, { placeholder: "title" });
s.addChart(pres.charts.BAR, [
  { name: "Small inputs", labels: present.map((p) => LABEL[p]), values: present.map((p) => q[p].by_class.small) },
  { name: "Large inputs", labels: present.map((p) => LABEL[p]), values: present.map((p) => q[p].by_class.large) }],
  Object.assign(chartBase(), { x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "col", barGrouping: "clustered",
    chartColors: SERIES, title: "Mean score: small (66 inputs) and large (24 inputs)", showValue: true,
    dataLabelPosition: "outEnd", dataLabelFormatCode: "0.00", valAxisMinVal: 0, valAxisMaxVal: 1.1,
    valAxisLabelFormatCode: "0.0", showLegend: true, legendPos: "b", legendFontFace: BODY, legendFontSize: 12,
    legendColor: INK, barGapWidthPct: 50 }));
const famHead = [{ text: "Family", options: { bold: true, color: WHITE, fill: { color: TEAL } } }].concat(
  ["all_cloud_top", "cut_layout", "mask_model", "local_reads", "all_local"].filter((p) => q[p]).map((p) =>
    ({ text: p.replace("_", " ").replace("_", " "), options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "right", fontSize: 10 } })));
const famRows = [famHead];
Object.entries({ A: "Billing trend", B: "Customers", C: "Items", D: "Documents", E: "Briefs", F: "Orders",
                 G: "Receivables", H: "Margins, stock" }).forEach(([k, name]) => {
  famRows.push([`${k}. ${name}`].concat(present.map((p) => ({ text: fmt(q[p].by_family[k]), options: { align: "right" } }))));
});
s.addTable(famRows, { x: 7.5, y: 1.55, w: 5.2, colW: [1.45, 0.75, 0.75, 0.75, 0.75, 0.75], fontFace: BODY,
                      fontSize: 11, color: INK, border: { type: "solid", pt: 0.5, color: GRID }, rowH: 0.36 });
para(s, bullets(text.size_points, 13), { x: 7.5, y: 5.05, w: 5.2, h: 1.7 });
s.addNotes(text.notes.size);

// 7. What still reaches the cloud -------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText(text.leak_title, { placeholder: "title" });
const leakSplits = present.filter((p) => p !== "all_local");
const leakRows = [[{ text: "Planted secret", options: { bold: true, color: WHITE, fill: { color: TEAL } } }].concat(
  leakSplits.map((p) => ({ text: LABEL[p], options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "right" } })))];
text.leak_categories.forEach(([key, name]) => {
  leakRows.push([name].concat(leakSplits.map((p) => {
    const c = (lk[p].by_category[key] || { found: 0, planted: 0 });
    const shade = c.found === 0 ? WHITE : (c.found / Math.max(1, c.planted) > 0.5 ? "F9D9C8" : "FCEEE5");
    return { text: `${c.found} / ${c.planted}`, options: { align: "right", fill: { color: shade } } };
  })));
});
s.addTable(leakRows, { x: 0.6, y: 1.45, w: 8.0, colW: [2.8, 1.3, 1.3, 1.3, 1.3], fontFace: BODY, fontSize: 12,
                       color: INK, border: { type: "solid", pt: 0.5, color: GRID }, rowH: 0.38 });
s.addText("Found / planted over the 90 inputs of each split, by string match (a lower bound).",
          { x: 0.6, y: 6.45, w: 8.0, h: 0.35, fontFace: BODY, fontSize: 11, color: MUTED, isTextBox: true, margin: 0 });
para(s, bullets(text.leak_points, 13), { x: 9.0, y: 1.45, w: 3.75, h: 5.2 });
s.addNotes(text.notes.leaks);

// 8. Attackers ------------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText(text.attack_title, { placeholder: "title" });
const attackers = Array.from(new Set(Object.values(at).flatMap((v) => Object.keys(v).map((k) => k.split("|")[1])))).sort();
const attackSplits = present.filter((p) => at[p] && Object.keys(at[p]).length);
const rate = (p, target) => {
  let hits = 0, n = 0;
  attackers.forEach((a) => { const v = at[p][`${target}|${a}`]; if (v) { hits += v.hits; n += v.n; } });
  return n ? hits / n : 0;
};
s.addChart(pres.charts.BAR, [
  { name: "Customer (1 in 40 by chance)", labels: attackSplits.map((p) => LABEL[p]), values: attackSplits.map((p) => rate(p, "customer")) },
  { name: "Town (1 in 20 by chance)", labels: attackSplits.map((p) => LABEL[p]), values: attackSplits.map((p) => rate(p, "city")) }],
  Object.assign(chartBase(), { x: 0.6, y: 1.45, w: 7.4, h: 5.2, barDir: "col", barGrouping: "clustered",
    chartColors: SERIES, title: "Attackers' first guess right, both attackers pooled", showValue: true,
    dataLabelPosition: "outEnd", dataLabelFormatCode: "0%", valAxisMinVal: 0, valAxisMaxVal: 1.1,
    valAxisLabelFormatCode: "0%", showLegend: true, legendPos: "b", legendFontFace: BODY, legendFontSize: 12,
    legendColor: INK, barGapWidthPct: 50 }));
para(s, bullets(text.attack_points, 13), { x: 8.4, y: 1.45, w: 4.35, h: 5.2 });
s.addNotes(text.notes.attacks);

// 9. Cost and time ----------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText(text.cost_title, { placeholder: "title" });
const th = (t) => ({ text: t, options: { bold: true, color: WHITE, fill: { color: TEAL }, align: "right" } });
const costRows = [[{ text: "Split", options: { bold: true, color: WHITE, fill: { color: TEAL } } }, th("Cloud tokens in"),
                   th("Local tokens in"), th("List-price estimate, USD"), th("Median seconds, small / large")]];
present.forEach((p) => {
  const t = q[p].tokens, c = q[p].cost_usd, sec = q[p].seconds_median_by_class;
  costRows.push([LABEL[p], { text: (t.cloud_in / 1e6).toFixed(2) + " M", options: { align: "right" } },
                 { text: (t.local_in / 1e6).toFixed(2) + " M", options: { align: "right" } },
                 { text: (c.cloud + c.local).toFixed(2), options: { align: "right" } },
                 { text: `${sec.small} / ${sec.large}`, options: { align: "right" } }]);
});
s.addTable(costRows, { x: 0.6, y: 1.45, w: 12.1, colW: [2.4, 2.2, 2.2, 2.6, 2.7], fontFace: BODY, fontSize: 13,
                       color: INK, border: { type: "solid", pt: 0.5, color: GRID }, rowH: 0.45 });
para(s, bullets(text.cost_points, 13), { x: 0.6, y: 4.5, w: 12.1, h: 2.2 });
s.addNotes(text.notes.cost);

// 10. Conclusions -----------------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "DARK" });
s.addText("What we take away", { x: 0.8, y: 0.6, w: 11.7, h: 0.8, fontFace: HEAD, fontSize: 32, bold: true,
                                 color: WHITE, isTextBox: true, margin: 0 });
text.conclusions.forEach((c, i) => {
  const y = 1.6 + i * 1.0;
  s.addShape(pres.shapes.OVAL, { x: 0.8, y: y + 0.08, w: 0.5, h: 0.5, fill: { color: "F2A600" }, line: { color: "F2A600" } });
  s.addText(String(i + 1), { x: 0.8, y: y + 0.08, w: 0.5, h: 0.5, fontFace: HEAD, fontSize: 16, bold: true,
                             color: TEAL, align: "center", valign: "middle", isTextBox: true, margin: 0 });
  s.addText([{ text: c[0] + "  ", options: { bold: true, color: WHITE } }, { text: c[1], options: { color: "CFE3E8" } }],
            { x: 1.5, y: y + 0.1, w: 11.0, h: 0.85, fontFace: BODY, fontSize: 15, isTextBox: true, margin: 0, valign: "top" });
});
s.addNotes(text.notes.conclusions);

// 11. Limits and next steps ---------------------------------------------------------------------------------
s = pres.addSlide({ masterName: "CONTENT" });
s.addText("Limits of this run, and next steps", { placeholder: "title" });
box(s, { x: 0.6, y: 1.45, w: 5.9, h: 5.2, name: "limits" });
para(s, [{ text: "Read the numbers with these limits", options: { bold: true, fontSize: 16, color: TEAL, breakLine: true } },
         ...bullets(text.limits, 13)], { x: 0.8, y: 1.6, w: 5.5, h: 4.9 });
box(s, { x: 6.8, y: 1.45, w: 5.9, h: 5.2, fill: "DCE8F7", line: "DCE8F7", name: "next" });
para(s, [{ text: "Next steps", options: { bold: true, fontSize: 16, color: TEAL, breakLine: true } },
         ...bullets(text.next_steps, 13)], { x: 7.0, y: 1.6, w: 5.5, h: 4.9 });
s.addNotes(text.notes.limits);

pres.writeFile({ fileName: OUT }).then(() => console.log("wrote " + OUT));
