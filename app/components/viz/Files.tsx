import { useState } from "react";

import { pyRepr } from "./py";

/* ---------- what "r", "w" and "a" do to a file ---------- */

const START = ["Maize is cheapest after harvest.", "Prices rise in the lean season."];
const NEW_LINE = "Beans swing less than maize.";

type Mode = "r" | "w" | "a";

export function FileModes() {
  const [lines, setLines] = useState<string[]>(START);
  const [last, setLast] = useState<{ mode: Mode; output?: string } | null>(null);

  function run(mode: Mode) {
    if (mode === "r") {
      setLast({ mode, output: lines.map((l) => l + "\n").join("") || "(nothing: the file is empty)" });
    } else if (mode === "w") {
      setLines([NEW_LINE]);
      setLast({ mode });
    } else {
      setLines((ls) => [...ls, NEW_LINE]);
      setLast({ mode });
    }
  }

  const mode = last?.mode;
  const body =
    mode === "r" || !mode ? "    print(f.read())" : `    f.write("${NEW_LINE}\\n")`;

  return (
    <figure className="viz wide fm">
      <p className="viz-title">The mode decides what open() does to the file</p>
      <div className="controls" style={{ marginTop: 0 }}>
        <div className="seg" role="group" aria-label="Open the file in a mode">
          <button type="button" aria-pressed={mode === "r"} onClick={() => run("r")}>
            "r" read
          </button>
          <button type="button" aria-pressed={mode === "w"} onClick={() => run("w")}>
            "w" write
          </button>
          <button type="button" aria-pressed={mode === "a"} onClick={() => run("a")}>
            "a" append
          </button>
        </div>
        <button
          type="button"
          className="small-btn"
          onClick={() => {
            setLines(START);
            setLast(null);
          }}
        >
          Reset the file
        </button>
      </div>

      <div className="fm-grid">
        <pre className="fm-code">
          <code>
            {`with open("notes.txt", "${mode ?? "r"}") as f:\n${body}`}
          </code>
        </pre>
        <div className="fm-file">
          <p className="mono-label">notes.txt</p>
          <ol className="fm-lines" aria-live="polite">
            {lines.length === 0 && <li className="fm-empty">(empty)</li>}
            {lines.map((l, i) => (
              <li
                key={`${i}-${l}`}
                className={
                  (mode === "a" && i === lines.length - 1) || (mode === "w" && i === 0)
                    ? "is-new"
                    : ""
                }
              >
                {l}
              </li>
            ))}
          </ol>
        </div>
      </div>
      {mode === "r" && last?.output && <pre className="nb-out">{last.output}</pre>}
      <p className="viz-caption" aria-live="polite">
        {!mode && "Press a mode to run the code on the file."}
        {mode === "r" && "\"r\" (the default) only reads. The file is unchanged."}
        {mode === "w" &&
          "\"w\" empties the file the moment it's opened, then writes. The first two lines are gone for good. This is the most common way to lose work."}
        {mode === "a" && "\"a\" adds to the end and keeps everything already there. Press it again to add another line."}
      </p>
    </figure>
  );
}

/* ---------- splitting on commas vs the csv module ---------- */

const RAW = [
  "market,month,price_mwk_per_kg",
  '"Lilongwe, Area 25",2025-01,955',
  "Blantyre,2025-01,1010",
  '"Mangochi, Boma",2025-01,980',
];

// What csv.reader makes of each data line.
const PARSED = [
  ["Lilongwe, Area 25", "2025-01", "955"],
  ["Blantyre", "2025-01", "1010"],
  ["Mangochi, Boma", "2025-01", "980"],
];

export function CsvSplit() {
  const [way, setWay] = useState<"split" | "csv">("split");
  const header = RAW[0].split(",");

  return (
    <figure className="viz wide csvs">
      <p className="viz-title">A comma inside quotes is part of the value, not a separator</p>
      <pre className="csvs-raw">
        <code>{RAW.join("\n")}</code>
      </pre>
      <div className="seg" role="group" aria-label="How to read each line">
        <button type="button" aria-pressed={way === "split"} onClick={() => setWay("split")}>
          <code>line.split(",")</code>
        </button>
        <button type="button" aria-pressed={way === "csv"} onClick={() => setWay("csv")}>
          <code>csv.DictReader</code>
        </button>
      </div>
      <div className="csvs-out" aria-live="polite">
        {way === "split"
          ? RAW.slice(1).map((line) => {
              const parts = line.split(",");
              const bad = parts.length !== header.length;
              return (
                <div key={line} className={`csvs-row${bad ? " is-bad" : ""}`}>
                  <span className="csvs-cells">
                    {parts.map((p, i) => (
                      <span key={i} className="csvs-cell">
                        {pyRepr(p)}
                      </span>
                    ))}
                  </span>
                  <span className="csvs-note">
                    {parts.length} parts{bad ? `, expected ${header.length}` : ""}
                  </span>
                </div>
              );
            })
          : PARSED.map((row) => (
              <div key={row[0]} className="csvs-row">
                <code className="csvs-dict">
                  {"{"}
                  {row.map((v, i) => (
                    <span key={i}>
                      <span className="csvs-key">{pyRepr(header[i])}</span>: {pyRepr(v)}{i < row.length - 1 ? ", " : ""}
                    </span>
                  ))}
                  {"}"}
                </code>
              </div>
            ))}
      </div>
      <figcaption className="viz-caption">
        {way === "split"
          ? "Splitting on every comma breaks any value that contains one, and the quotes end up inside your data. The columns no longer line up."
          : "The csv module understands quotes, and DictReader uses the header row to give each value a name."}
      </figcaption>
    </figure>
  );
}
