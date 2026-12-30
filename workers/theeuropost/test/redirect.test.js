import test from "node:test";
import assert from "node:assert/strict";
import { chooseEdition, applySiteHeaders } from "../src/index.js";

test("Danish IP with German Accept-Language goes to /de/", () => {
  const r = chooseEdition({
    path: "/",
    country: "DK",
    acceptLanguage: "de-DE,de;q=0.9",
    userAgent: "Mozilla/5.0",
  });
  assert.equal(r.location, "/de/");
  assert.equal(r.reason, "language");
});

test("cookie wins over language and IP", () => {
  const r = chooseEdition({
    path: "/",
    cookie: "euro_post_edition=es",
    country: "DK",
    acceptLanguage: "de-DE",
    userAgent: "Mozilla/5.0",
  });
  assert.equal(r.location, "/es/");
  assert.equal(r.reason, "cookie");
});

test("shared German goes to AT or LU when IP matches", () => {
  assert.equal(chooseEdition({ path: "/", country: "AT", acceptLanguage: "de", userAgent: "Mozilla/5.0" }).location, "/at/");
  assert.equal(chooseEdition({ path: "/", country: "LU", acceptLanguage: "de", userAgent: "Mozilla/5.0" }).location, "/lu/");
  assert.equal(chooseEdition({ path: "/", country: "DK", acceptLanguage: "de", userAgent: "Mozilla/5.0" }).location, "/de/");
});

test("English goes to Ireland", () => {
  const r = chooseEdition({ path: "/", country: "US", acceptLanguage: "en-US,en;q=0.9", userAgent: "Mozilla/5.0" });
  assert.equal(r.location, "/ie/");
});

test("sv-FI goes to FI only when IP is FI", () => {
  assert.equal(chooseEdition({ path: "/", country: "FI", acceptLanguage: "sv-FI", userAgent: "Mozilla/5.0" }).location, "/fi/");
  assert.equal(chooseEdition({ path: "/", country: "SE", acceptLanguage: "sv-FI", userAgent: "Mozilla/5.0" }).location, "/se/");
});

test("crawlers stay on the hub", () => {
  const r = chooseEdition({
    path: "/",
    country: "DE",
    acceptLanguage: "de-DE",
    userAgent: "Mozilla/5.0 (compatible; Googlebot/2.1)",
  });
  assert.equal(r.action, "hub");
  assert.equal(r.reason, "crawler");
});

test("IP is used after language misses", () => {
  const r = chooseEdition({ path: "/", country: "DK", acceptLanguage: "ja", userAgent: "Mozilla/5.0" });
  assert.equal(r.location, "/dk/");
  assert.equal(r.reason, "geo");
});

test("security headers and hashed asset cache", () => {
  const req = new Request("https://theeuropost.eu/static/style.abcd1234.css");
  const res = applySiteHeaders(new Response("body", { headers: { "Content-Type": "text/css" } }), req);
  assert.equal(res.headers.get("Strict-Transport-Security"), "max-age=31536000; includeSubDomains");
  assert.match(res.headers.get("Content-Security-Policy"), /frame-ancestors 'self'/);
  assert.match(res.headers.get("Content-Security-Policy"), /googletagmanager/);
  assert.match(res.headers.get("Content-Security-Policy"), /static\.cloudflareinsights\.com/);
  assert.equal(res.headers.get("X-Content-Type-Options"), "nosniff");
  assert.equal(res.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin");
  assert.equal(res.headers.get("Cache-Control"), "public, max-age=31536000, immutable");
});
