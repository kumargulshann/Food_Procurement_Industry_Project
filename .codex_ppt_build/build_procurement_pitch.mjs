import fs from "node:fs/promises";
import path from "node:path";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const OUT_DIR = "E:/VF_Intern2/.codex_ppt_build/rendered";
const FINAL_PPTX = "E:/VF_Intern2/procurement_dashboard_senior_presentation.pptx";
const DEMAND_IMG = "E:/VF_Intern2/data/eda_plots/monthly_demand_trend.png";

async function writeBlob(filePath, blob) {
  await fs.writeFile(filePath, new Uint8Array(await blob.arrayBuffer()));
}

async function readImageBlob(imagePath) {
  const bytes = await fs.readFile(imagePath);
  return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
}

function addText(slide, text, x, y, w, h, opts = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = text;
  shape.text.style = {
    fontSize: opts.fontSize ?? 20,
    bold: opts.bold ?? false,
    color: opts.color ?? "#111111",
    alignment: opts.alignment ?? "left",
  };
  return shape;
}

function addPanel(slide, x, y, w, h, fill = "#F3F6F8", line = "#D7DEE5") {
  return slide.shapes.add({
    geometry: "roundRect",
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { style: "solid", fill: line, width: 1 },
    borderRadius: "rounded-xl",
  });
}

function addRule(slide, x, y, w) {
  slide.shapes.add({
    geometry: "rect",
    position: { left: x, top: y, width: w, height: 2 },
    fill: "#6DCBF4",
    line: { style: "solid", fill: "#6DCBF4", width: 0 },
  });
}

function addFooter(slide, n) {
  addText(slide, "AI-Driven Procurement Decision Intelligence", 72, 674, 520, 24, {
    fontSize: 14,
    color: "#667085",
  });
  addText(slide, String(n).padStart(2, "0"), 1168, 674, 40, 24, {
    fontSize: 14,
    bold: true,
    color: "#667085",
    alignment: "right",
  });
}

function setNotes(slide, text, sources) {
  slide.speakerNotes.textFrame.setText(`${text}\n\n[Sources]\n${sources}`);
  slide.speakerNotes.setVisible(true);
}

async function main() {
  await fs.mkdir(OUT_DIR, { recursive: true });

  const presentation = Presentation.create({
    slideSize: { width: 1280, height: 720 },
  });

  // Slide 1
  {
    const slide = presentation.slides.add();
    slide.background.fill = "#FFFFFF";
    addText(slide, "AI-Driven Procurement", 72, 92, 900, 70, {
      fontSize: 58,
      bold: true,
    });
    addText(slide, "Decision Intelligence & What-If Simulator", 72, 164, 980, 54, {
      fontSize: 36,
      bold: true,
      color: "#1D4ED8",
    });
    addRule(slide, 72, 242, 260);
    addText(
      slide,
      "A manager-facing dashboard that recommends supplier allocation, timing, and safety stock by balancing cost, stockout risk, wastage, and supplier reliability.",
      72,
      292,
      780,
      118,
      { fontSize: 25, color: "#344054" },
    );
    addPanel(slide, 890, 98, 270, 410, "#EFF8FF", "#B2DDFF");
    addText(slide, "Example decision", 920, 132, 220, 32, {
      fontSize: 24,
      bold: true,
      color: "#175CD3",
    });
    addText(slide, "Need 10,000 units\nCurrent inventory 4,000\nHorizon 17 days", 920, 190, 210, 130, {
      fontSize: 22,
      color: "#1D2939",
    });
    addText(slide, "Recommended split:\n6,300 from SUP001\n4,200 from SUP004", 920, 350, 220, 120, {
      fontSize: 22,
      bold: true,
      color: "#101828",
    });
    addFooter(slide, 1);
    setNotes(
      slide,
      "Opening: This project is about improving procurement decisions for food materials. I will explain the problem, the backend approach, and how the dashboard converts simulation output into a practical recommendation.",
      "- Local project files: E:/VF_Intern2/src/recommendation/recommender.py; E:/VF_Intern2/dashboard/pages/02_whatif_simulator.py",
    );
  }

  // Slide 2
  {
    const slide = presentation.slides.add();
    slide.background.fill = "#FFFFFF";
    addText(slide, "Procurement risk is bigger than purchase price", 72, 58, 1030, 52, {
      fontSize: 40,
      bold: true,
    });
    addText(slide, "A low price can still create hidden business cost if demand spikes, delivery slips, quality is rejected, or stock expires.", 72, 126, 980, 58, {
      fontSize: 23,
      color: "#475467",
    });
    const items = [
      ["Demand uncertainty", "Plant demand changes daily and may spike."],
      ["Supplier reliability", "Late delivery or high rejection reduces usable supply."],
      ["Inventory and shelf life", "Too little stock causes shortage; too much can expire."],
      ["Decision complexity", "Managers compare cost, timing, split orders, and risk."],
    ];
    items.forEach((item, idx) => {
      const x = 86 + (idx % 2) * 560;
      const y = 230 + Math.floor(idx / 2) * 172;
      addText(slide, item[0], x, y, 430, 32, { fontSize: 26, bold: true, color: "#111827" });
      addText(slide, item[1], x, y + 44, 430, 58, { fontSize: 20, color: "#475467" });
      addRule(slide, x, y + 116, 150);
    });
    addFooter(slide, 2);
    setNotes(
      slide,
      "Problem statement: The key point is that procurement is a multi-variable decision. Example: a supplier can be cheaper per unit, but if delivery is late or 5 percent is rejected, the plant may face a stockout.",
      "- Local project document: E:/VF_Intern2/how_to_use_and_backengg.md\n- Local data entities: E:/VF_Intern2/data/raw/*.csv",
    );
  }

  // Slide 3
  {
    const slide = presentation.slides.add();
    slide.background.fill = "#FFFFFF";
    addText(slide, "Backend approach: convert uncertainty into comparable scenarios", 72, 58, 1080, 52, {
      fontSize: 38,
      bold: true,
    });
    const img = await readImageBlob(DEMAND_IMG);
    slide.images.add({
      blob: img,
      contentType: "image/png",
      alt: "Monthly demand trend from synthetic procurement data",
      fit: "contain",
      position: { left: 724, top: 150, width: 460, height: 315 },
      geometry: "roundRect",
      borderRadius: "rounded-xl",
    });
    const steps = [
      "1. Load synthetic data: SKUs, suppliers, plants, POs, prices, inventory, delivery, quality.",
      "2. Estimate uncertainty: demand forecast, supplier risk, price forecast, wastage risk.",
      "3. Generate decisions: single supplier, supplier splits, timing, and safety stock.",
      "4. Simulate outcomes and rank strategies using objective weights.",
    ];
    addText(slide, steps.join("\n\n"), 86, 150, 570, 365, {
      fontSize: 21,
      color: "#344054",
    });
    addText(slide, "Synthetic data still has patterns: seasonality, spikes, delays, rejection, and price movement.", 724, 494, 430, 66, {
      fontSize: 19,
      color: "#475467",
    });
    addFooter(slide, 3);
    setNotes(
      slide,
      "Approach: I built this as a pipeline, not just as one ML model. Data is loaded, models estimate uncertainty, candidate strategies are generated, and each strategy is evaluated under many simulated futures.",
      "- E:/VF_Intern2/src/recommendation/recommender.py\n- E:/VF_Intern2/src/models/demand_forecast.py\n- E:/VF_Intern2/src/models/supplier_risk.py\n- E:/VF_Intern2/src/models/price_forecast.py\n- E:/VF_Intern2/src/models/wastage_model.py\n- Image source: E:/VF_Intern2/data/eda_plots/monthly_demand_trend.png",
    );
  }

  // Slide 4
  {
    const slide = presentation.slides.add();
    slide.background.fill = "#FFFFFF";
    addText(slide, "Monte Carlo simulation tests each decision before the PO is placed", 72, 58, 1080, 52, {
      fontSize: 37,
      bold: true,
    });
    addText(slide, "For every candidate strategy, the backend runs thousands of possible futures.", 72, 120, 900, 34, {
      fontSize: 24,
      color: "#475467",
    });
    const cats = ["Cost", "Stockout", "Wastage", "Supplier risk"];
    slide.charts.add("bar", {
      position: { left: 105, top: 215, width: 470, height: 300 },
      categories: cats,
      series: [{ name: "Default weight", values: [40, 25, 20, 15], fill: "accent1" }],
      hasLegend: false,
      dataLabels: { showValue: true, position: "outEnd" },
      yAxis: {
        majorGridlines: { style: "solid", fill: "#E4E7EC", width: 1 },
      },
    });
    addPanel(slide, 668, 202, 440, 334, "#F8FAFC", "#D0D5DD");
    addText(slide, "What gets simulated", 704, 232, 360, 34, {
      fontSize: 26,
      bold: true,
    });
    addText(
      slide,
      "Daily demand\nSupplier lead time and delay\nAccepted quantity after quality rejection\nPrice variation\nInventory movement\nStockout and wastage\nTotal expected cost",
      704,
      292,
      360,
      190,
      { fontSize: 21, color: "#344054" },
    );
    addFooter(slide, 4);
    setNotes(
      slide,
      "Backend explanation: The optimizer does not assume one fixed future. It simulates demand, supplier delay, rejection, price, stockout, wastage, and cost, then ranks all candidate decisions using the selected weights.",
      "- E:/VF_Intern2/src/simulation/scenario_engine.py\n- E:/VF_Intern2/src/simulation/monte_carlo.py\n- E:/VF_Intern2/src/optimization/procurement_optimizer.py",
    );
  }

  // Slide 5
  {
    const slide = presentation.slides.add();
    slide.background.fill = "#FFFFFF";
    addText(slide, "Dashboard result: recommendation plus reasons and alternatives", 72, 58, 1080, 52, {
      fontSize: 38,
      bold: true,
    });
    addPanel(slide, 86, 145, 490, 405, "#EFF8FF", "#B2DDFF");
    addText(slide, "Example input", 122, 178, 300, 34, { fontSize: 26, bold: true, color: "#175CD3" });
    addText(
      slide,
      "SKU: SKU001\nPlant: PLT005\nRequired quantity: 10,000\nCurrent inventory: 4,000\nProcurement horizon: 17 days\nWeights: balanced",
      122,
      240,
      380,
      180,
      { fontSize: 22, color: "#1D2939" },
    );
    addText(slide, "Recommended action", 668, 152, 380, 34, { fontSize: 28, bold: true });
    addText(
      slide,
      "Order 10,500 units with 5% safety stock\n\n6,300 units from SUP001\n4,200 units from SUP004\n\nExpected cost: INR 38.62 lakh\nStockout risk: 5.5%\nExpected wastage: 0.0%",
      668,
      218,
      455,
      248,
      { fontSize: 23, color: "#344054" },
    );
    addText(slide, "What the manager sees: the best action, metrics, diagnostics, and alternative strategies.", 668, 500, 440, 52, {
      fontSize: 20,
      color: "#475467",
    });
    addFooter(slide, 5);
    setNotes(
      slide,
      "Result explanation: In this example the system does not simply buy 10,000 from one supplier. It recommends 10,500 units because safety stock protects against delivery and quality uncertainty, and it splits between suppliers to balance cost and reliability.",
      "- Example generated from local command using E:/VF_Intern2/src/recommendation/recommender.py\n- Dashboard page: E:/VF_Intern2/dashboard/pages/02_whatif_simulator.py",
    );
  }

  // Slide 6
  {
    const slide = presentation.slides.add();
    slide.background.fill = "#FFFFFF";
    addText(slide, "Business impact: procurement becomes measurable before execution", 72, 58, 1080, 52, {
      fontSize: 38,
      bold: true,
    });
    addText(slide, "The company can compare policies before placing an order instead of discovering risk after delivery.", 72, 124, 1000, 34, {
      fontSize: 24,
      color: "#475467",
    });
    const benefits = [
      ["Reduce stockouts", "Identify supplier and timing risk before material shortage."],
      ["Control wastage", "Avoid excess ordering for short shelf-life SKUs."],
      ["Improve supplier decisions", "Evaluate price, delivery, rejection, and risk together."],
      ["Prove value", "Compare AI policy against cheapest, equal-split, and historical baselines."],
    ];
    benefits.forEach((b, idx) => {
      const x = 92 + (idx % 2) * 548;
      const y = 220 + Math.floor(idx / 2) * 158;
      addText(slide, b[0], x, y, 420, 32, { fontSize: 26, bold: true });
      addText(slide, b[1], x, y + 44, 410, 62, { fontSize: 20, color: "#475467" });
    });
    addRule(slide, 92, 580, 240);
    addText(slide, "Final takeaway: the dashboard turns procurement from manual judgement into a cost-risk-wastage trade-off decision.", 92, 602, 950, 40, {
      fontSize: 23,
      bold: true,
      color: "#175CD3",
    });
    addFooter(slide, 6);
    setNotes(
      slide,
      "Close: The main value is not only model accuracy. It is decision quality. The dashboard helps managers see cost, risk, wastage, and alternatives before placing a purchase order.",
      "- E:/VF_Intern2/src/evaluation/baseline_comparison.py\n- E:/VF_Intern2/how_to_use_and_backengg.md",
    );
  }

  for (const [index, slide] of presentation.slides.items.entries()) {
    const stem = `slide-${String(index + 1).padStart(2, "0")}`;
    await writeBlob(path.join(OUT_DIR, `${stem}.png`), await presentation.export({ slide, format: "png", scale: 1 }));
    await fs.writeFile(path.join(OUT_DIR, `${stem}.layout.json`), await (await slide.export({ format: "layout" })).text());
  }
  await writeBlob(path.join(OUT_DIR, "deck-montage.webp"), await presentation.export({ format: "webp", montage: true, scale: 1 }));

  const pptx = await PresentationFile.exportPptx(presentation);
  await pptx.save(FINAL_PPTX);
}

main().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});

