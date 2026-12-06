import { chmodSync, copyFileSync, existsSync, mkdirSync, readdirSync, rmSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

// Copy the drawn newspaper page into the grader's output directory.
// The image itself is drawn by draw.py; this program only delivers it,
// so both runs write exactly the same bytes.
const repoRoot = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "out";
const source = join(repoRoot, "entry.png");

if (!existsSync(source)) {
  throw new Error("entry.png is missing from the repository root");
}

mkdirSync(outDir, { recursive: true });

// Clear only the entries inside the output directory, never the
// directory itself (the grader owns it; touching it fails).
for (const entry of readdirSync(outDir)) {
  rmSync(join(outDir, entry), { recursive: true, force: true });
}

copyFileSync(join(repoRoot, "entry.png"), join(outDir, "entry.png"));
chmodSync(join(outDir, "entry.png"), 0o644);
