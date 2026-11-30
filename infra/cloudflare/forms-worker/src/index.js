const MAX_BODY_BYTES = 12_000;
const FORM_FIELDS = {
  contact: ["name", "email", "topic", "message"],
  waitlist: ["name", "email", "role", "organisation"],
  demo: ["name", "email", "organisation", "role", "region", "message"],
};
const FIELD_LIMITS = { name: 120, email: 254, topic: 80, role: 120, organisation: 160, region: 120, message: 3000 };
const VALID_ROLES = new Set(["patient", "clinician", "organisation"]);
const VALID_TOPICS = new Set(["general", "early", "partner", "press", "privacy", "a11y", "number"]);
const API = "https://api.brevo.com/v3";
const CMS_COOKIE = "kazi_cms_session";
const CMS_TTL = 6 * 60 * 60;
const CMS_LIMIT = 320_000;

function json(body, status, origin, env, credentials) {
  const headers = { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "Vary": "Origin" };
  if (origin && allowedOrigins(env).has(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
    headers["Access-Control-Allow-Methods"] = credentials ? "GET, POST, OPTIONS" : "POST, OPTIONS";
    headers["Access-Control-Allow-Headers"] = "Content-Type";
    headers["Access-Control-Max-Age"] = "600";
    if (credentials) headers["Access-Control-Allow-Credentials"] = "true";
  }
  return new Response(status === 204 ? null : JSON.stringify(body), { status, headers });
}

function cmsReady(env) {
  if (!(env.CMS_AUTH0_DOMAIN && /^[A-Za-z0-9.-]+$/.test(env.CMS_AUTH0_DOMAIN) && env.CMS_AUTH0_CLIENT_ID && env.CMS_AUTH0_CLIENT_SECRET
    && /^\d+$/.test(env.CMS_GITHUB_APP_ID || "") && /^\d+$/.test(env.CMS_GITHUB_INSTALLATION_ID || "")
    && env.CMS_GITHUB_APP_PRIVATE_KEY && (env.CMS_COOKIE_SECRET || "").length >= 32
    && env.CMS_ADMIN_URL && /^[A-Za-z0-9_.-]+$/.test(env.CMS_REPO_OWNER || "")
    && /^[A-Za-z0-9_.-]+$/.test(env.CMS_REPO_NAME || "") && /^[A-Za-z0-9_.\/-]+$/.test(env.CMS_BRANCH || "")
    && /^[A-Za-z0-9_.-]+$/.test(env.CMS_DRAFT_BRANCH_PREFIX || "kazi-blog")
    && (env.CMS_ALLOWED_EMAILS || "").split(",").some((email) => validEmail(email.trim())))) return false;
  try {
    const admin = new URL(env.CMS_ADMIN_URL);
    if (admin.protocol !== "https:" || admin.pathname !== "/admin/" || !allowedOrigins(env).has(admin.origin)) return false;
    if (env.CMS_CALLBACK_URL) {
      const callback = new URL(env.CMS_CALLBACK_URL);
      if (callback.protocol !== "https:" || callback.pathname !== "/cms/callback") return false;
    }
  } catch (_) { return false; }
  return true;
}

function cookieValue(request, name) {
  const cookies = request.headers.get("Cookie") || "";
  const entry = cookies.split(";").map((part) => part.trim()).find((part) => part.startsWith(name + "="));
  return entry ? entry.slice(name.length + 1) : "";
}

function toB64Url(bytes) {
  let binary = "";
  for (const byte of new Uint8Array(bytes)) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function fromB64Url(value) {
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
  const binary = atob(normalized + "=".repeat((4 - normalized.length % 4) % 4));
  return Uint8Array.from(binary, (char) => char.charCodeAt(0));
}

async function cmsKey(env) {
  const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(env.CMS_COOKIE_SECRET));
  return crypto.subtle.importKey("raw", digest, { name: "AES-GCM" }, false, ["encrypt", "decrypt"]);
}

async function sealSession(session, env) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const cipher = await crypto.subtle.encrypt({ name: "AES-GCM", iv }, await cmsKey(env), new TextEncoder().encode(JSON.stringify(session)));
  return toB64Url(iv) + "." + toB64Url(cipher);
}

async function openSealed(value, env) {
  const parts = value.split(".");
  if (parts.length !== 2) return null;
  try {
    const plain = await crypto.subtle.decrypt({ name: "AES-GCM", iv: fromB64Url(parts[0]) }, await cmsKey(env), fromB64Url(parts[1]));
    return JSON.parse(new TextDecoder().decode(plain));
  } catch (_) { return null; }
}

async function readSession(request, env) {
  if (!cmsReady(env)) return null;
  const session = await openSealed(cookieValue(request, CMS_COOKIE), env);
  if (!session || !session.sub || !validEmail(session.email) || session.exp < Date.now()) return null;
  return session;
}

function decodeJwtJson(value) {
  return JSON.parse(new TextDecoder().decode(fromB64Url(value)));
}

async function verifyAuth0IdToken(token, expectedNonce, env) {
  const parts = token.split(".");
  if (parts.length !== 3) throw new Error("auth_token_invalid");
  const header = decodeJwtJson(parts[0]);
  const claims = decodeJwtJson(parts[1]);
  if (header.alg !== "RS256" || !header.kid) throw new Error("auth_token_invalid");
  const domain = env.CMS_AUTH0_DOMAIN.replace(/\/$/, "");
  const issuer = "https://" + domain + "/";
  const jwksResponse = await fetch(issuer + ".well-known/jwks.json", { headers: { "Accept": "application/json" }, signal: AbortSignal.timeout(10000) });
  if (!jwksResponse.ok) throw new Error("auth_keys_unavailable");
  const jwks = await jwksResponse.json();
  const jwk = (jwks.keys || []).find((key) => key.kid === header.kid && key.use === "sig" && key.kty === "RSA");
  if (!jwk) throw new Error("auth_key_not_found");
  const key = await crypto.subtle.importKey("jwk", jwk, { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["verify"]);
  const verified = await crypto.subtle.verify("RSASSA-PKCS1-v1_5", key, fromB64Url(parts[2]), new TextEncoder().encode(parts[0] + "." + parts[1]));
  const audience = Array.isArray(claims.aud) ? claims.aud : [claims.aud];
  if (!verified || claims.iss !== issuer || !audience.includes(env.CMS_AUTH0_CLIENT_ID)
    || (audience.length > 1 && claims.azp !== env.CMS_AUTH0_CLIENT_ID)
    || claims.nonce !== expectedNonce || !Number.isFinite(claims.exp) || claims.exp * 1000 <= Date.now()
    || claims.email_verified !== true || !validEmail(claims.email) || !claims.sub) throw new Error("auth_claims_invalid");
  return { sub: claims.sub, email: claims.email.trim().toLowerCase(), name: typeof claims.name === "string" ? claims.name.slice(0, 120) : "" };
}

function bytes(...parts) {
  const length = parts.reduce((sum, part) => sum + part.length, 0);
  const out = new Uint8Array(length);
  let offset = 0;
  for (const part of parts) { out.set(part, offset); offset += part.length; }
  return out;
}

function derLength(length) {
  if (length < 128) return new Uint8Array([length]);
  const octets = [];
  for (let value = length; value > 0; value = Math.floor(value / 256)) octets.unshift(value & 255);
  return new Uint8Array([0x80 | octets.length, ...octets]);
}

function der(tag, content) { return bytes(new Uint8Array([tag]), derLength(content.length), content); }

function githubPrivateKey(env) {
  const match = String(env.CMS_GITHUB_APP_PRIVATE_KEY || "").match(/-----BEGIN ([A-Z ]+)-----([\s\S]+?)-----END \1-----/);
  if (!match) throw new Error("github_private_key_invalid");
  const keyBytes = fromB64Url(match[2].replace(/\s/g, ""));
  if (match[1] === "PRIVATE KEY") return keyBytes;
  if (match[1] !== "RSA PRIVATE KEY") throw new Error("github_private_key_invalid");
  const algorithm = new Uint8Array([0x30, 0x0d, 0x06, 0x09, 0x2a, 0x86, 0x48, 0x86, 0xf7, 0x0d, 0x01, 0x01, 0x01, 0x05, 0x00]);
  return der(0x30, bytes(new Uint8Array([0x02, 0x01, 0x00]), algorithm, der(0x04, keyBytes)));
}

async function githubAppJwt(env) {
  const header = toB64Url(new TextEncoder().encode(JSON.stringify({ alg: "RS256", typ: "JWT" })));
  const now = Math.floor(Date.now() / 1000);
  const payload = toB64Url(new TextEncoder().encode(JSON.stringify({ iat: now - 30, exp: now + 540, iss: env.CMS_GITHUB_APP_ID })));
  const message = header + "." + payload;
  const key = await crypto.subtle.importKey("pkcs8", githubPrivateKey(env), { name: "RSASSA-PKCS1-v1_5", hash: "SHA-256" }, false, ["sign"]);
  const signature = await crypto.subtle.sign("RSASSA-PKCS1-v1_5", key, new TextEncoder().encode(message));
  return message + "." + toB64Url(signature);
}

async function githubInstallationToken(session, env) {
  if (session.repoToken && session.repoTokenExpires > Date.now() + 60_000) return session.repoToken;
  const appJwt = await githubAppJwt(env);
  const response = await fetch("https://api.github.com/app/installations/" + encodeURIComponent(env.CMS_GITHUB_INSTALLATION_ID) + "/access_tokens", {
    method: "POST",
    headers: { "Authorization": "Bearer " + appJwt, "Accept": "application/vnd.github+json", "Content-Type": "application/json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Kazi-Health-Blog-Editor" },
    body: JSON.stringify({ repositories: [env.CMS_REPO_NAME], permissions: { contents: "write", pull_requests: "write" } }),
    signal: AbortSignal.timeout(12000),
  });
  const result = await response.json().catch(() => ({}));
  if (!response.ok || !result.token) throw new Error("github_installation_unavailable");
  session.repoToken = result.token;
  session.repoTokenExpires = Date.parse(result.expires_at || "") || Date.now() + 50 * 60_000;
  return session.repoToken;
}

function cmsCookie(value, maxAge) {
  return CMS_COOKIE + "=" + value + "; Max-Age=" + maxAge + "; Path=/cms; HttpOnly; Secure; SameSite=None";
}

function cmsOrigin(request, env) {
  const origin = request.headers.get("Origin") || "";
  return origin && allowedOrigins(env).has(origin) ? origin : "";
}

function cmsJson(body, status, origin, env) {
  if (!origin) return json({ error: "origin_not_allowed" }, 403, "", env);
  return json(body, status, origin, env, true);
}

async function githubApi(path, session, env, options) {
  const token = await githubInstallationToken(session, env);
  const response = await fetch("https://api.github.com" + path, {
    ...options,
    headers: { "Authorization": "Bearer " + token, "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "Kazi-Health-Blog-Editor", ...(options && options.headers || {}) },
    signal: AbortSignal.timeout(12000),
  });
  if (!response.ok) { await response.body?.cancel(); const error = new Error("github_error"); error.status = response.status; throw error; }
  return response.status === 204 ? null : response.json();
}

function repoPath(env, path) {
  return "/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/contents/" + path.split("/").map(encodeURIComponent).join("/");
}

function decodeGithubText(content) {
  const binary = atob(String(content || "").replace(/\n/g, ""));
  return new TextDecoder().decode(Uint8Array.from(binary, (char) => char.charCodeAt(0)));
}

function encodeGithubText(value) {
  const bytes = new TextEncoder().encode(value);
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary);
}

async function getCmsFile(session, env, path, branch) {
  try {
    const data = await githubApi(repoPath(env, path) + "?ref=" + encodeURIComponent(branch || env.CMS_BRANCH || "main"), session, env);
    return { sha: data.sha, value: JSON.parse(decodeGithubText(data.content)) };
  } catch (error) {
    if (error.status === 404) return null;
    throw error;
  }
}

async function listCmsPosts(session, env, folder, status, branch) {
  let files;
  try { files = await githubApi(repoPath(env, folder) + "?ref=" + encodeURIComponent(branch || env.CMS_BRANCH || "main"), session, env); }
  catch (error) { if (error.status === 404) return []; throw error; }
  if (!Array.isArray(files)) return [];
  const posts = [];
  for (const file of files) {
    if (file.type !== "file" || !file.name.endsWith(".json")) continue;
    const post = await getCmsFile(session, env, folder + "/" + file.name, branch);
    if (post) posts.push({ ...post.value, status });
  }
  return posts;
}

async function saveCmsFile(session, env, path, value, message, prior, branch) {
  return githubApi(repoPath(env, path), session, env, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
    message, content: encodeGithubText(JSON.stringify(value, null, 2) + "\n"), branch: branch || env.CMS_BRANCH || "main", ...(prior ? { sha: prior.sha } : {})
  }) });
}

async function removeCmsFile(session, env, path, prior, message, branch) {
  if (!prior) return;
  await githubApi(repoPath(env, path), session, env, { method: "DELETE", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message, sha: prior.sha, branch: branch || env.CMS_BRANCH || "main" }) });
}

function cmsBranch(post, env) { return (env.CMS_DRAFT_BRANCH_PREFIX || "kazi-blog") + "/" + post.slug; }

async function ensureCmsBranch(session, env, branch) {
  const refPath = "/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/git/ref/heads/" + branch.split("/").map(encodeURIComponent).join("/");
  try { return await githubApi(refPath, session, env); }
  catch (error) {
    if (error.status !== 404) throw error;
    const mainRef = await githubApi("/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/git/ref/heads/" + encodeURIComponent(env.CMS_BRANCH || "main"), session, env);
    return githubApi("/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/git/refs", session, env, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ ref: "refs/heads/" + branch, sha: mainRef.object.sha })
    });
  }
}

async function pullRequestFor(session, env, branch) {
  const path = "/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/pulls?state=open&head="
    + encodeURIComponent(env.CMS_REPO_OWNER + ":" + branch) + "&base=" + encodeURIComponent(env.CMS_BRANCH || "main");
  const found = await githubApi(path, session, env);
  return Array.isArray(found) ? found[0] || null : null;
}

function validateCmsPost(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const fields = ["titleEn", "titleFr", "summaryEn", "summaryFr", "bodyEn", "bodyFr"];
  const post = {};
  for (const field of fields) {
    if (typeof raw[field] !== "string") return null;
    const value = raw[field].trim();
    const limit = field.startsWith("body") ? 40000 : field.startsWith("summary") ? 280 : 120;
    if (!value || value.length > limit || /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/.test(value)) return null;
    post[field] = value;
  }
  if (!/^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(raw.slug || "") || raw.slug.length > 80) return null;
  if (!/^(company|product|safety)$/.test(raw.tag || "") || !/^(remote|devices|finder)$/.test(raw.art || "")) return null;
  if (!/^\d{4}-\d{2}-\d{2}$/.test(raw.date || "") || Number.isNaN(Date.parse(raw.date + "T00:00:00Z"))
    || new Date(raw.date + "T00:00:00Z").toISOString().slice(0, 10) !== raw.date) return null;
  if (!["draft", "published"].includes(raw.status)) return null;
  return { slug: raw.slug, tag: raw.tag, art: raw.art, date: raw.date, status: raw.status, ...post };
}

async function handleCms(request, env) {
  const url = new URL(request.url);
  const path = url.pathname;
  const origin = cmsOrigin(request, env);
  if (!cmsReady(env)) return json({ error: "cms_not_configured" }, 503, origin, env, true);

  const providerMatch = path.match(/^\/cms\/auth(?:\/(google|facebook|linkedin|microsoft|apple|email))?$/);
  if (providerMatch && request.method === "GET") {
    const providers = { google: "google-oauth2", facebook: "facebook", linkedin: "linkedin", microsoft: "windowslive", apple: "apple", email: "email" };
    const state = toB64Url(crypto.getRandomValues(new Uint8Array(24)));
    const nonce = toB64Url(crypto.getRandomValues(new Uint8Array(24)));
    const verifier = toB64Url(crypto.getRandomValues(new Uint8Array(32)));
    const challenge = toB64Url(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier)));
    const authorize = new URL("https://" + env.CMS_AUTH0_DOMAIN + "/authorize");
    authorize.searchParams.set("client_id", env.CMS_AUTH0_CLIENT_ID);
    authorize.searchParams.set("redirect_uri", env.CMS_CALLBACK_URL || new URL("/cms/callback", url.origin).href);
    authorize.searchParams.set("response_type", "code");
    authorize.searchParams.set("scope", "openid profile email");
    authorize.searchParams.set("state", state);
    authorize.searchParams.set("nonce", nonce);
    authorize.searchParams.set("code_challenge", challenge);
    authorize.searchParams.set("code_challenge_method", "S256");
    if (providerMatch[1]) authorize.searchParams.set("connection", providers[providerMatch[1]]);
    const authState = await sealSession({ state, nonce, verifier, exp: Date.now() + 5 * 60_000 }, env);
    return new Response(null, { status: 302, headers: { "Location": authorize.href, "Cache-Control": "no-store", "Set-Cookie": "kazi_cms_state=" + authState + "; Max-Age=300; Path=/cms; HttpOnly; Secure; SameSite=Lax" } });
  }

  if (path === "/cms/callback" && request.method === "GET") {
    const state = url.searchParams.get("state") || "";
    const code = url.searchParams.get("code") || "";
    const authState = await openSealed(cookieValue(request, "kazi_cms_state"), env);
    const callback = env.CMS_CALLBACK_URL || new URL("/cms/callback", url.origin).href;
    if (!state || !code || !authState || state !== authState.state || authState.exp < Date.now()) return Response.redirect(env.CMS_ADMIN_URL + "?cms=error", 302);
    const exchange = await fetch("https://" + env.CMS_AUTH0_DOMAIN + "/oauth/token", {
      method: "POST", headers: { "Accept": "application/json", "Content-Type": "application/json" },
      body: JSON.stringify({ grant_type: "authorization_code", client_id: env.CMS_AUTH0_CLIENT_ID, client_secret: env.CMS_AUTH0_CLIENT_SECRET, code, redirect_uri: callback, code_verifier: authState.verifier }),
      signal: AbortSignal.timeout(12000),
    });
    const tokens = await exchange.json().catch(() => ({}));
    if (!exchange.ok || !tokens.id_token) return Response.redirect(env.CMS_ADMIN_URL + "?cms=error", 302);
    const identity = await verifyAuth0IdToken(tokens.id_token, authState.nonce, env);
    const allowed = (env.CMS_ALLOWED_EMAILS || "").split(",").map((email) => email.trim().toLowerCase()).filter(Boolean);
    if (!allowed.includes(identity.email)) return Response.redirect(env.CMS_ADMIN_URL + "?cms=denied", 302);
    const value = await sealSession({ ...identity, exp: Date.now() + CMS_TTL * 1000 }, env);
    const headers = new Headers({ "Location": env.CMS_ADMIN_URL + "?cms=connected", "Cache-Control": "no-store" });
    headers.append("Set-Cookie", cmsCookie(value, CMS_TTL));
    headers.append("Set-Cookie", "kazi_cms_state=; Max-Age=0; Path=/cms; HttpOnly; Secure; SameSite=Lax");
    return new Response(null, { status: 302, headers });
  }

  if (!providerMatch && path !== "/cms/callback" && path !== "/cms/session" && path !== "/cms/posts" && path !== "/cms/logout") return json({ error: "not_found" }, 404, origin, env, true);
  if (!origin) return json({ error: "origin_not_allowed" }, 403, "", env, true);
  if (request.method === "OPTIONS") return json({}, 204, origin, env, true);
  const session = await readSession(request, env);
  if (path === "/cms/session" && request.method === "GET") return cmsJson({ authenticated: Boolean(session), login: session && session.email }, 200, origin, env);
  if (path === "/cms/logout" && request.method === "POST") return new Response(JSON.stringify({ ok: true }), { status: 200, headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", "Access-Control-Allow-Origin": origin, "Access-Control-Allow-Credentials": "true", "Vary": "Origin", "Set-Cookie": cmsCookie("", 0) } });
  if (!session) return cmsJson({ error: "sign_in_required" }, 401, origin, env);
  if (path === "/cms/posts" && request.method === "GET") {
    const published = await listCmsPosts(session, env, "content/blog", "published");
    const bySlug = new Map();
    published.forEach((post) => bySlug.set(post.slug, post));
    const branches = await githubApi("/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/branches?per_page=100", session, env);
    for (const ref of (Array.isArray(branches) ? branches : []).filter((item) => item.name.startsWith((env.CMS_DRAFT_BRANCH_PREFIX || "kazi-blog") + "/"))) {
      const branch = ref.name;
      const [drafts, branchPosts] = await Promise.all([
        listCmsPosts(session, env, "content/drafts", "draft", branch),
        listCmsPosts(session, env, "content/blog", "draft", branch),
      ]);
      const pull = await pullRequestFor(session, env, branch);
      drafts.forEach((post) => bySlug.set(post.slug, { ...post, status: pull ? "review" : "draft", pullRequest: pull && pull.html_url }));
      branchPosts.forEach((post) => {
        if (pull) bySlug.set(post.slug, { ...post, status: "review", pullRequest: pull.html_url });
        else if (!bySlug.has(post.slug)) bySlug.set(post.slug, { ...post, status: "draft" });
      });
    }
    return cmsJson({ posts: [...bySlug.values()].sort((a, b) => b.date.localeCompare(a.date)) }, 200, origin, env);
  }
  if (path === "/cms/posts" && request.method === "POST") {
    const size = Number(request.headers.get("Content-Length") || 0);
    if (size > CMS_LIMIT) return cmsJson({ error: "payload_too_large" }, 413, origin, env);
    const read = await readBodyLimited(request, CMS_LIMIT);
    if (read.tooLarge) return cmsJson({ error: "payload_too_large" }, 413, origin, env);
    let parsed;
    try { parsed = JSON.parse(read.body); } catch (_) { return cmsJson({ error: "invalid_json" }, 400, origin, env); }
    const post = validateCmsPost(parsed);
    if (!post) return cmsJson({ error: "invalid_post" }, 400, origin, env);
    const reserved = new Set(["why-remote-first", "introducing-mindcare-connect", "how-the-emergency-finder-works"]);
    if (reserved.has(post.slug)) return cmsJson({ error: "slug_reserved" }, 409, origin, env);
    const branch = cmsBranch(post, env);
    await ensureCmsBranch(session, env, branch);
    const publishedPath = "content/blog/" + post.slug + ".json";
    const draftPath = "content/drafts/" + post.slug + ".json";
    const branchPublished = await getCmsFile(session, env, publishedPath, branch);
    const branchDraft = await getCmsFile(session, env, draftPath, branch);
    const stored = { slug: post.slug, tag: post.tag, art: post.art, date: post.date, titleEn: post.titleEn, titleFr: post.titleFr,
      summaryEn: post.summaryEn, summaryFr: post.summaryFr, bodyEn: post.bodyEn, bodyFr: post.bodyFr };
    if (post.status === "published") {
      await saveCmsFile(session, env, publishedPath, stored, "Prepare blog post for review: " + post.slug, branchPublished, branch);
      await removeCmsFile(session, env, draftPath, branchDraft, "Move blog post to review: " + post.slug, branch);
      let pull = await pullRequestFor(session, env, branch);
      if (!pull) pull = await githubApi("/repos/" + encodeURIComponent(env.CMS_REPO_OWNER) + "/" + encodeURIComponent(env.CMS_REPO_NAME) + "/pulls", session, env, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({
          title: "Publish blog post: " + post.titleEn, head: branch, base: env.CMS_BRANCH || "main",
          body: "Please review the bilingual Kazi Health blog post **" + post.titleEn + "** before merging. Verify factual claims, sources, image choice, and both language versions."
        })
      });
      post.status = "review";
      return cmsJson({ ok: true, post, pullRequest: { number: pull.number, html_url: pull.html_url } }, 200, origin, env);
    } else {
      await saveCmsFile(session, env, draftPath, stored, "Save blog draft: " + post.slug, branchDraft, branch);
    }
    return cmsJson({ ok: true, post }, 200, origin, env);
  }
  return cmsJson({ error: "method_not_allowed" }, 405, origin, env);
}

function allowedOrigins(env) {
  return new Set((env.ALLOWED_ORIGINS || "https://kazihealthtechnologies.com")
    .split(",").map((value) => value.trim()).filter(Boolean));
}

function validEmail(value) {
  return typeof value === "string" && value.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value);
}

function clean(value, max) {
  if (typeof value !== "string") return null;
  const normalized = value.trim();
  if (!normalized || normalized.length > max || /[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/.test(normalized)) return null;
  return normalized;
}

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[char]);
}

function ready(env) {
  if (!env.BREVO_API_KEY || !validEmail(env.FORM_TO_EMAIL) || !validEmail(env.FORM_FROM_EMAIL) || !env.FORM_FROM_NAME) return false;
  try {
    const site = new URL(env.PUBLIC_SITE_URL || "");
    if (site.protocol !== "https:" || !["kazihealthtechnologies.com", "www.kazihealthtechnologies.com"].includes(site.hostname) || site.pathname !== "/") return false;
  } catch (_) { return false; }
  return Boolean(env.BREVO_NEWSLETTER_LIST_ID && env.BREVO_DOI_TEMPLATE_ID && env.FORM_RATE_LIMITER && env.EMAIL_RATE_LIMITER
    && Number.isSafeInteger(Number(env.BREVO_NEWSLETTER_LIST_ID)) && Number(env.BREVO_NEWSLETTER_LIST_ID) > 0
    && Number.isSafeInteger(Number(env.BREVO_DOI_TEMPLATE_ID)) && Number(env.BREVO_DOI_TEMPLATE_ID) > 0);
}

async function readBodyLimited(request, limit) {
  limit = limit || MAX_BODY_BYTES;
  if (!request.body) return { tooLarge: false, body: "" };
  const reader = request.body.getReader();
  const chunks = [];
  let length = 0;
  while (true) {
    const part = await reader.read();
    if (part.done) break;
    length += part.value.byteLength;
    if (length > limit) {
      await reader.cancel();
      return { tooLarge: true, body: "" };
    }
    chunks.push(part.value);
  }
  const bytes = new Uint8Array(length);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.byteLength; }
  return { tooLarge: false, body: new TextDecoder().decode(bytes) };
}

async function brevo(path, env, payload) {
  const response = await fetch(API + path, {
    method: "POST",
    headers: { "api-key": env.BREVO_API_KEY, "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    // Deliberately do not return or log provider response bodies, which can contain user data.
    await response.body?.cancel();
    throw new Error("provider_error");
  }
}

async function sendNewsletter(data, env) {
  const language = data.lang === "fr" ? "fr" : "en";
  const site = env.PUBLIC_SITE_URL.replace(/\/$/, "");
  await brevo("/contacts/doubleOptinConfirmation", env, {
    email: data.email,
    includeListIds: [Number(env.BREVO_NEWSLETTER_LIST_ID)],
    templateId: Number(env.BREVO_DOI_TEMPLATE_ID),
    redirectionUrl: site + "/" + language + "/?newsletter=confirmed",
    contactPixelTrackingConsent: false,
  });
}

async function sendNotification(data, env) {
  const labels = { name: "Name", email: "Email", topic: "Topic", role: "Role", organisation: "Organisation", region: "Country or region", message: "Message" };
  const rows = Object.keys(labels).filter((key) => data[key]).map((key) =>
    "<p><strong>" + labels[key] + ":</strong><br>" + escapeHtml(data[key]).replace(/\n/g, "<br>") + "</p>").join("");
  const title = data.type === "contact" ? "Website contact enquiry" : data.type === "demo" ? "MindCare Connect demo request" : "MindCare Connect early access request";
  await brevo("/smtp/email", env, {
    sender: { email: env.FORM_FROM_EMAIL, name: env.FORM_FROM_NAME },
    to: [{ email: env.FORM_TO_EMAIL }],
    replyTo: { email: data.email, name: data.name },
    subject: title,
    textContent: Object.keys(labels).filter((key) => data[key]).map((key) => labels[key] + ": " + data[key]).join("\n\n"),
    htmlContent: "<!doctype html><html><body><h1>" + title + "</h1>" + rows + "<p>Submitted in " + (data.lang === "fr" ? "French" : "English") + ".</p></body></html>",
  });
}

async function rateLimit(env, key) {
  if (env.FORM_RATE_LIMITER) {
    const result = await env.FORM_RATE_LIMITER.limit({ key: "forms" });
    if (!result.success) return false;
  }
  if (env.EMAIL_RATE_LIMITER) {
    const result = await env.EMAIL_RATE_LIMITER.limit({ key });
    if (!result.success) return false;
  }
  return true;
}

function validate(payload) {
  if (!payload || typeof payload !== "object" || Array.isArray(payload)) return null;
  if (typeof payload.website === "string" && payload.website.trim()) return { honeypot: true };
  if (payload.consent !== true) return null;
  const type = payload.type;
  if (type === "newsletter") {
    if (!validEmail(payload.email)) return null;
    return { type, email: payload.email.trim().toLowerCase(), lang: payload.lang === "fr" ? "fr" : "en" };
  }
  const fields = FORM_FIELDS[type];
  if (!fields) return null;
  const result = { type, lang: payload.lang === "fr" ? "fr" : "en" };
  for (const field of fields) {
    const value = clean(payload[field], FIELD_LIMITS[field]);
    const optional = (type === "demo" && ["role", "region", "message"].includes(field)) || (type === "waitlist" && field === "organisation");
    if (value === null && !optional) return null;
    if (value !== null) result[field] = value;
  }
  if (!validEmail(result.email)) return null;
  if (type === "waitlist" && !VALID_ROLES.has(result.role)) return null;
  if (type === "contact" && !VALID_TOPICS.has(result.topic)) return null;
  return result;
}

async function digestKey(value) {
  const bytes = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
  return Array.from(new Uint8Array(bytes), (byte) => byte.toString(16).padStart(2, "0")).join("");
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";
    if (url.pathname.startsWith("/cms/")) {
      try { return await handleCms(request, env); }
      catch (_) { return json({ error: "cms_unavailable" }, 502, cmsOrigin(request, env), env, true); }
    }
    if (url.pathname === "/health" && request.method === "GET") {
      return json({ ok: true, configured: ready(env) }, 200, origin, env);
    }
    if (url.pathname !== "/forms") return json({ error: "not_found" }, 404, origin, env);
    if (!allowedOrigins(env).has(origin)) return json({ error: "origin_not_allowed" }, 403, "", env);
    if (request.method === "OPTIONS") return json({}, 204, origin, env);
    if (request.method !== "POST") return json({ error: "method_not_allowed" }, 405, origin, env);
    if (!(request.headers.get("Content-Type") || "").toLowerCase().startsWith("application/json")) return json({ error: "unsupported_media_type" }, 415, origin, env);
    const length = Number(request.headers.get("Content-Length") || 0);
    if (length > MAX_BODY_BYTES) return json({ error: "payload_too_large" }, 413, origin, env);
    if (!ready(env)) return json({ error: "forms_not_configured" }, 503, origin, env);

    let payload;
    try {
      const read = await readBodyLimited(request);
      if (read.tooLarge) return json({ error: "payload_too_large" }, 413, origin, env);
      payload = JSON.parse(read.body);
    } catch (_) {
      return json({ error: "invalid_json" }, 400, origin, env);
    }
    const data = validate(payload);
    if (data && data.honeypot) return json({ ok: true }, 200, origin, env);
    if (!data) return json({ error: "invalid_submission" }, 400, origin, env);
    const rateKey = data.type + ":" + await digestKey(data.email);
    try {
      if (!(await rateLimit(env, rateKey))) return json({ error: "rate_limited" }, 429, origin, env);
      if (data.type === "newsletter") {
        await sendNewsletter(data, env);
        return json({ ok: true, status: "confirmation_required" }, 200, origin, env);
      }
      await sendNotification(data, env);
      return json({ ok: true }, 200, origin, env);
    } catch (_) {
      return json({ error: "delivery_failed" }, 502, origin, env);
    }
  },
};
