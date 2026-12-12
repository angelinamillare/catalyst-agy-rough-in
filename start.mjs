import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = path.dirname(fileURLToPath(import.meta.url));
const IS_WIN = process.platform === "win32";

// Create empty .env from template if missing (gitignored)
const envFile = path.join(ROOT, ".env");
const envExample = path.join(ROOT, ".env.example");
if (!fs.existsSync(envFile) && fs.existsSync(envExample)) {
  fs.copyFileSync(envExample, envFile);
}

// Load .env into child process environment
const extraEnv = { ...process.env };
if (fs.existsSync(envFile)) {
  for (const raw of fs.readFileSync(envFile, "utf8").split(/\r?\n/)) {
    const line = raw.trim();
    if (!line || line.startsWith("#") || !line.includes("=")) continue;
    const idx = line.indexOf("=");
    const k = line.slice(0, idx).trim();
    const v = line.slice(idx + 1).trim().replace(/^["']|["']$/g, "");
    if (k && v && !extraEnv[k]) extraEnv[k] = v;
  }
}

// Detect pnpm or fall back to npx pnpm@10
const hasPnpm = spawnSync(IS_WIN ? "pnpm.cmd" : "pnpm", ["--version"], {
  stdio: "ignore",
  shell: IS_WIN,
}).status === 0;

function runPnpm(args, env = extraEnv) {
  const cmd = hasPnpm ? (IS_WIN ? "pnpm.cmd" : "pnpm") : (IS_WIN ? "npx.cmd" : "npx");
  const fullArgs = hasPnpm ? args : ["--yes", "pnpm@10", ...args];
  return spawn(cmd, fullArgs, { cwd: ROOT, env, stdio: "inherit", shell: IS_WIN });
}

// Install once if node_modules missing
if (
  !fs.existsSync(path.join(ROOT, "node_modules")) ||
  !fs.existsSync(path.join(ROOT, "artifacts", "catalyst-summit", "node_modules"))
) {
  console.log("Installing Catalyst Summit dependencies...");
  const cmd = hasPnpm ? (IS_WIN ? "pnpm.cmd" : "pnpm") : (IS_WIN ? "npx.cmd" : "npx");
  const fullArgs = hasPnpm
    ? ["install", "--no-frozen-lockfile"]
    : ["--yes", "pnpm@10", "install", "--no-frozen-lockfile"];
  const res = spawnSync(cmd, fullArgs, {
    cwd: ROOT,
    env: { ...extraEnv, CI: "true" },
    stdio: "inherit",
    shell: IS_WIN,
  });
  if (res.status !== 0) process.exit(res.status ?? 1);
}

console.log("Starting Express API (port 8080) + Python Antigravity agent (port 8090)...");
const api = runPnpm(["--filter", "@workspace/api-server", "run", "dev"], {
  ...extraEnv,
  PORT: "8080",
});

console.log("Starting Vite frontend (port 22658)...");
const web = runPnpm(["--filter", "@workspace/catalyst-summit", "run", "dev"], {
  ...extraEnv,
  PORT: "22658",
  BASE_PATH: "/",
});

console.log("Catalyst Summit 2027 is starting at http://localhost:22658");

const shutdown = () => {
  api.kill();
  web.kill();
  process.exit(0);
};
process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
