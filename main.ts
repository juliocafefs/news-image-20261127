// The World in One Day — entry program for make.fun's news-image-20261127.
// The repository holds the finished front page as entry.png; this program's
// only job is to place a copy of it where the grader expects to find it.

import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const repoDir = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";

mkdirSync(outDir, { recursive: true });
try {
  copyFileSync(join(repoDir, "entry.png"), join(outDir, "entry.png"));
} catch (err) {
  console.error("Could not copy entry.png into " + outDir + ": " + err.message);
  process.exit(1);
}

console.log("entry.png copied to " + outDir);
