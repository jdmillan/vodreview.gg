// Makes demo-video/vodreview-demo.mp4 from index.html. Needs Google Chrome and ffmpeg.
// Run: node demo-video/render.mjs            One still: node demo-video/render.mjs 16 still.jpg
import { spawn } from "node:child_process";
import { mkdtempSync, readFileSync, rmSync, existsSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { once } from "node:events";
import { setTimeout as sleep } from "node:timers/promises";

const FPS = 30, here = import.meta.dirname, profile = mkdtempSync(join(tmpdir(), "vodreview-"));
const chrome = spawn("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  ["--headless=new", "--remote-debugging-port=0", `--user-data-dir=${profile}`, "--no-first-run", "--hide-scrollbars", "about:blank"], { stdio: "ignore" });
try {
  const portFile = join(profile, "DevToolsActivePort");
  for (let i = 0; !existsSync(portFile); i++) { if (i > 100) throw new Error("Chrome did not start"); await sleep(100); }
  await sleep(300);
  const port = readFileSync(portFile, "utf8").split("\n")[0];
  const page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(tab => tab.type === "page");
  const socket = new WebSocket(page.webSocketDebuggerUrl);
  await once(socket, "open");
  const waiting = new Map(); let id = 0;
  socket.onmessage = ({ data }) => { const m = JSON.parse(data); if (m.id) { const [ok, bad] = waiting.get(m.id); waiting.delete(m.id); m.error ? bad(new Error(m.error.message)) : ok(m.result); } };
  const send = (method, params = {}) => new Promise((ok, bad) => { waiting.set(++id, [ok, bad]); socket.send(JSON.stringify({ id, method, params })); });
  const run = async expression => {
    const reply = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (reply.exceptionDetails) throw new Error(reply.exceptionDetails.exception?.description ?? "Page error");
    return reply.result.value;
  };
  await send("Emulation.setDeviceMetricsOverride", { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false });
  await send("Page.navigate", { url: `file://${encodeURI(join(here, "index.html"))}#render` });
  for (let i = 0; !(await run("document.readyState === 'complete' && typeof seek === 'function'")); i++) { if (i > 100) throw new Error("Page did not load"); await sleep(100); }
  await run("Promise.all([400, 600, 700].map(w => document.fonts.load(`${w} 30px Inter`))).then(all => { if (!all.flat().length) throw new Error('Inter did not load. Check your connection.'); })");
  const frame = async t => { await run(`seek(${t})`); return Buffer.from((await send("Page.captureScreenshot", { format: "jpeg", quality: 95, optimizeForSpeed: true })).data, "base64"); };

  if (process.argv[2]) writeFileSync(process.argv[3], await frame(Number(process.argv[2])));
  else {
    const out = join(here, "vodreview-demo.mp4"), total = FPS * await run("LENGTH");
    const ffmpeg = spawn("ffmpeg", ["-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", FPS, "-i", "-",
      "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
      "-c:v", "libx264", "-crf", "18", "-movflags", "+faststart", out], { stdio: ["pipe", "inherit", "inherit"] });
    const done = once(ffmpeg, "close");
    for (let i = 0; i < total; i++) if (!ffmpeg.stdin.write(await frame(i / FPS))) await once(ffmpeg.stdin, "drain");
    ffmpeg.stdin.end();
    if ((await done)[0]) throw new Error("ffmpeg failed");
    console.log(`Wrote ${out}`);
  }
  socket.close();
} finally {
  chrome.kill(); await once(chrome, "close"); rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
}
