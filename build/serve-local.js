"use strict";

const http = require("node:http");
const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.resolve(process.cwd(), "dist");
const PORT = Number(process.argv[2] || 9090);
const TYPES = {
  ".css": "text/css; charset=utf-8",
  ".html": "text/html; charset=utf-8",
  ".ico": "image/x-icon",
  ".js": "text/javascript; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".svg": "image/svg+xml",
  ".txt": "text/plain; charset=utf-8",
  ".webmanifest": "application/manifest+json",
  ".woff": "font/woff",
  ".xml": "application/xml; charset=utf-8"
};

if (!Number.isInteger(PORT) || PORT < 1 || PORT > 65535) {
  throw new Error("Port must be a number from 1 to 65535.");
}

http.createServer((req, res) => {
  if (req.method !== "GET" && req.method !== "HEAD") {
    res.writeHead(405, { "Allow": "GET, HEAD", "Content-Type": "text/plain; charset=utf-8" });
    return res.end("Method not allowed");
  }

  let pathname;
  try {
    pathname = decodeURIComponent(new URL(req.url, "http://localhost").pathname);
  } catch {
    res.writeHead(400);
    return res.end("Bad request");
  }

  if (pathname === "/en" || pathname === "/fr") {
    res.writeHead(301, { Location: pathname + "/" });
    return res.end();
  }

  const file = path.resolve(ROOT, "." + pathname);
  if (file !== ROOT && !file.startsWith(ROOT + path.sep)) {
    res.writeHead(403);
    return res.end("Forbidden");
  }

  let target = file;
  try {
    if (fs.statSync(target).isDirectory()) target = path.join(target, "index.html");
  } catch {
    target = path.join(ROOT, "404.html");
  }

  fs.readFile(target, (error, data) => {
    if (error) {
      res.writeHead(404, { "Content-Type": "text/html; charset=utf-8" });
      return res.end(req.method === "HEAD" ? undefined : "<!doctype html><title>Not found</title><h1>Not found</h1>");
    }
    const status = target.endsWith("404.html") && pathname !== "/404.html" ? 404 : 200;
    res.writeHead(status, {
      "Content-Type": TYPES[path.extname(target).toLowerCase()] || "application/octet-stream",
      "X-Content-Type-Options": "nosniff",
      "Cache-Control": "no-store"
    });
    res.end(req.method === "HEAD" ? undefined : data);
  });
}).listen(PORT, "127.0.0.1", () => {
  console.log(`Local site: http://localhost:${PORT}/`);
  console.log("Press Ctrl+C to stop the server.");
});
