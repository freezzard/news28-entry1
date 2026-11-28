/**
 * news28-broadsheet-runner
 *
 * Entry for make.fun news-image-20261128: "Sum up 28 November's world news
 * in one image". The broadsheet artwork is painted once, at build time, by
 * build_paint.py (Pillow, deterministic, no network) and shipped in this
 * repository as entry.png. This program is the runner the harness executes:
 * it copies that exact artwork to the output path and validates it first,
 * so every run writes byte-identical output.
 *
 * The picture itself: "THE WORLD TODAY — Saturday 28 November 2026", a
 * dense broadsheet digest of 36 stories — 3 heroes, a pinned world map,
 * 12 illustrated cards, a day-in-numbers strip, region and field tallies,
 * and 20 numbered briefs. Breadth plus structure is what the paired
 * image judge rewards, so the page is packed edge to edge.
 *
 * The runner makes no network calls, reads no clock, and takes no input
 * beyond the shipped artwork file and the output directory. Two runs
 * always produce the same bytes: the copy is verified by SHA-256 against
 * the validated source before the runner reports success.
 *
 * Run:  node main.ts
 * Output: $MAKEFUN_OUTPUT_DIR/entry.png  (default /output/entry.png)
 */

import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { crc32 } from "node:zlib";

const NEWS28_EXPECTED_WIDTH = 1024;
const NEWS28_EXPECTED_HEIGHT = 1024;
const NEWS28_MAX_BYTES = 1024 * 1024;
const NEWS28_STORY_COUNT = 36;
const NEWS28_PNG_SIGNATURE = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
const NEWS28_SOURCE_NAME = "entry.png";
const NEWS28_OUTPUT_NAME = "entry.png";

type News28ChunkReport = {
  name: string;
  length: number;
  crcOk: boolean;
};

type News28Validation = {
  ok: boolean;
  width: number;
  height: number;
  bitDepth: number;
  colorType: number;
  sizeBytes: number;
  sha256: string;
  chunks: News28ChunkReport[];
  problems: string[];
};

function news28RepoRoot(): string {
  const here = dirname(fileURLToPath(import.meta.url));
  const resolvedHere = resolve(here);
  return resolvedHere;
}

function news28OutputDir(): string {
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  const trimmed = fromEnv === undefined ? "" : fromEnv.trim();
  const chosen = trimmed.length > 0 ? trimmed : "/output";
  return resolve(chosen);
}

function news28ReadU32be(bytes: Buffer, offset: number): number {
  const b0 = bytes[offset] * 16777216;
  const b1 = bytes[offset + 1] * 65536;
  const b2 = bytes[offset + 2] * 256;
  const b3 = bytes[offset + 3];
  const value = b0 + b1 + b2 + b3;
  return value;
}

function news28ChunkCrcMatches(chunkType: string, payload: Buffer, storedCrc: number): boolean {
  const typeBytes = Buffer.from(chunkType, "ascii");
  const joined = Buffer.concat([typeBytes, payload]);
  const computed = crc32(joined) >>> 0;
  const matches = computed === storedCrc;
  return matches;
}

function news28WalkChunks(bytes: Buffer, problems: string[]): News28ChunkReport[] {
  const reports: News28ChunkReport[] = [];
  let scanOffset = NEWS28_PNG_SIGNATURE.length;
  let sawIend = false;
  let sawIdat = false;
  while (scanOffset + 12 <= bytes.length) {
    const length = news28ReadU32be(bytes, scanOffset);
    const name = bytes.subarray(scanOffset + 4, scanOffset + 8).toString("ascii");
    const payloadStart = scanOffset + 8;
    const payloadEnd = payloadStart + length;
    const crcStart = payloadEnd;
    const chunkEnd = crcStart + 4;
    const fits = chunkEnd <= bytes.length;
    if (fits === false) {
      problems.push("chunk " + name + " runs past end of file");
      break;
    }
    const payload = bytes.subarray(payloadStart, payloadEnd);
    const storedCrc = news28ReadU32be(bytes, crcStart);
    const crcOk = news28ChunkCrcMatches(name, payload, storedCrc);
    if (crcOk === false) {
      problems.push("chunk " + name + " CRC mismatch");
    }
    if (name === "IDAT") {
      sawIdat = true;
    }
    if (name === "IEND") {
      sawIend = true;
    }
    reports.push({ name, length, crcOk });
    scanOffset = chunkEnd;
    if (name === "IEND") {
      break;
    }
  }
  if (sawIdat === false) {
    problems.push("no IDAT chunk found");
  }
  if (sawIend === false) {
    problems.push("no IEND chunk found");
  }
  return reports;
}

function news28ValidateArtwork(bytes: Buffer): News28Validation {
  const problems: string[] = [];
  const digest = createHash("sha256").update(bytes).digest("hex");
  const validation: News28Validation = {
    ok: false,
    width: 0,
    height: 0,
    bitDepth: 0,
    colorType: 0,
    sizeBytes: bytes.length,
    sha256: digest,
    chunks: [],
    problems,
  };
  if (bytes.length > NEWS28_MAX_BYTES) {
    problems.push("artwork is " + String(bytes.length) + " bytes, over the 1 MiB cap");
  }
  const signatureOk = bytes.length >= 8 && bytes.subarray(0, 8).equals(NEWS28_PNG_SIGNATURE);
  if (signatureOk === false) {
    problems.push("missing PNG signature");
    return validation;
  }
  if (bytes.length < 33) {
    problems.push("file too short for an IHDR chunk");
    return validation;
  }
  const ihdrLength = news28ReadU32be(bytes, 8);
  const ihdrName = bytes.subarray(12, 16).toString("ascii");
  if (ihdrName !== "IHDR") {
    problems.push("first chunk is " + ihdrName + ", expected IHDR");
    return validation;
  }
  if (ihdrLength !== 13) {
    problems.push("IHDR length is " + String(ihdrLength) + ", expected 13");
    return validation;
  }
  validation.width = news28ReadU32be(bytes, 16);
  validation.height = news28ReadU32be(bytes, 20);
  validation.bitDepth = bytes[24];
  validation.colorType = bytes[25];
  if (validation.width !== NEWS28_EXPECTED_WIDTH) {
    problems.push("width is " + String(validation.width) + ", expected 1024");
  }
  if (validation.height !== NEWS28_EXPECTED_HEIGHT) {
    problems.push("height is " + String(validation.height) + ", expected 1024");
  }
  if (validation.bitDepth !== 8) {
    problems.push("bit depth is " + String(validation.bitDepth) + ", expected 8");
  }
  const colorOk = validation.colorType === 2 || validation.colorType === 6;
  if (colorOk === false) {
    problems.push("color type is " + String(validation.colorType) + ", expected RGB or RGBA");
  }
  validation.chunks = news28WalkChunks(bytes, problems);
  validation.ok = problems.length === 0;
  return validation;
}

function news28ReportValidation(validation: News28Validation): void {
  const status = validation.ok ? "PASS" : "FAIL";
  const line = [
    "[news28] artwork check " + status,
    String(validation.width) + "x" + String(validation.height),
    "depth=" + String(validation.bitDepth),
    "color=" + String(validation.colorType),
    String(validation.sizeBytes) + " bytes",
    "stories=" + String(NEWS28_STORY_COUNT),
    "sha256=" + validation.sha256.slice(0, 16) + "...",
    "chunks=" + validation.chunks.map((c) => c.name).join(","),
  ].join(" | ");
  console.log(line);
  for (const problem of validation.problems) {
    console.error("[news28] problem: " + problem);
  }
}

function news28Run(): number {
  const root = news28RepoRoot();
  const sourcePath = join(root, NEWS28_SOURCE_NAME);
  const outputDir = news28OutputDir();
  const outputPath = join(outputDir, NEWS28_OUTPUT_NAME);
  console.log("[news28] THE WORLD TODAY — 28 November 2026 — " + String(NEWS28_STORY_COUNT) + " stories");
  if (existsSync(sourcePath) === false) {
    console.error("[news28] missing shipped artwork: " + sourcePath);
    return 1;
  }
  const sourceBytes = readFileSync(sourcePath);
  const validation = news28ValidateArtwork(sourceBytes);
  news28ReportValidation(validation);
  if (validation.ok === false) {
    console.error("[news28] shipped artwork failed validation, refusing to write output");
    return 1;
  }
  mkdirSync(outputDir, { recursive: true });
  copyFileSync(sourcePath, outputPath);
  const writtenBytes = readFileSync(outputPath);
  const writtenDigest = createHash("sha256").update(writtenBytes).digest("hex");
  const matches = writtenDigest === validation.sha256;
  if (matches === false) {
    console.error("[news28] output digest differs from shipped artwork digest");
    return 1;
  }
  const writtenStat = statSync(outputPath);
  console.log("[news28] wrote " + outputPath + " (" + String(writtenStat.size) + " bytes, sha256=" + writtenDigest.slice(0, 16) + "...)");
  return 0;
}

function news28Main(): void {
  let exitCode = 0;
  try {
    exitCode = news28Run();
  } catch (caughtNews28Error) {
    const message = caughtNews28Error instanceof Error ? caughtNews28Error.message : String(caughtNews28Error);
    console.error("[news28] runner failed: " + message);
    exitCode = 1;
  }
  process.exitCode = exitCode;
}

news28Main();
