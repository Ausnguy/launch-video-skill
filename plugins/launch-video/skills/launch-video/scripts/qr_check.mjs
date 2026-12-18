// Decodes the QR code in a frame and checks it points where it should.
// Usage: node qr_check.mjs <frame.png | video.mp4> <expected-url> [seconds-into-video]
// Needs: npm i jsqr pngjs (once, in any folder on the module path) and ffmpeg for video input.
// A QR on a 3D screen can fail to scan when it is small, angled, bloomed or motion-blurred: check the frame you will
// actually hold on, at the size viewers see it.
import { execFileSync } from "node:child_process";
import { readFileSync, mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import jsQR from "jsqr";
import { PNG } from "pngjs";

const [src, expected, at = "-1"] = process.argv.slice(2);
let png = src;
if (!src.toLowerCase().endsWith(".png")) {
  png = join(mkdtempSync(join(tmpdir(), "qr-")), "f.png");
  const seek = Number(at) < 0 ? ["-sseof", "-0.5"] : ["-ss", at];
  execFileSync("ffmpeg", ["-v", "error", "-y", ...seek, "-i", src, "-frames:v", "1", png]);
}
const img = PNG.sync.read(readFileSync(png));
const found = jsQR(new Uint8ClampedArray(img.data), img.width, img.height);
if (!found) { console.log("FAIL: no QR code found"); process.exit(1); }
const ok = !expected || found.data === expected;
console.log(`${ok ? "OK" : "FAIL"}: decodes to ${found.data}${ok ? "" : " (expected " + expected + ")"}`);
process.exit(ok ? 0 : 1);
