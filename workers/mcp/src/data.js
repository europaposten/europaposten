const memoryCache = new Map();

export function envBases(env = {}) {
  return {
    site: (env.SITE_BASE || "https://theeuropost.eu").replace(/\/$/, ""),
    dk: (env.DK_BASE || "https://europaposten.dk").replace(/\/$/, ""),
    dataApi: (env.DATA_API || "https://api.europaposten.dk").replace(/\/$/, ""),
    dataAlias: (env.DATA_API_ALIAS || "https://api.theeuropost.eu").replace(/\/$/, ""),
    ttl: Number(env.CACHE_TTL_SECONDS || 300),
  };
}

function cacheKey(url) {
  return `https://mcp-cache.theeuropost.eu/${encodeURIComponent(url)}`;
}

export async function fetchCached(url, { env = {}, fetchImpl = fetch, as = "json" } = {}) {
  const { ttl } = envBases(env);
  const now = Date.now();
  const hit = memoryCache.get(url);
  if (hit && hit.expires > now) return hit.value;

  if (typeof caches !== "undefined" && caches.default) {
    const cached = await caches.default.match(cacheKey(url));
    if (cached) {
      const value = as === "text" ? await cached.text() : await cached.json();
      memoryCache.set(url, { value, expires: now + ttl * 1000 });
      return value;
    }
  }

  const response = await fetchImpl(url, {
    headers: { Accept: as === "text" ? "text/plain, text/markdown, */*" : "application/json" },
  });
  if (!response.ok) {
    const err = new Error(`Fetch failed ${response.status} for ${url}`);
    err.status = response.status;
    throw err;
  }
  const value = as === "text" ? await response.text() : await response.json();
  memoryCache.set(url, { value, expires: now + ttl * 1000 });

  if (typeof caches !== "undefined" && caches.default) {
    const body = as === "text" ? value : JSON.stringify(value);
    const stored = new Response(body, {
      headers: {
        "Content-Type": as === "text" ? "text/plain; charset=utf-8" : "application/json; charset=utf-8",
        "Cache-Control": `public, max-age=${ttl}`,
      },
    });
    await caches.default.put(cacheKey(url), stored);
  }
  return value;
}

export function clearMemoryCache() {
  memoryCache.clear();
}

export async function loadCombinedIndex(env, fetchImpl) {
  const { site } = envBases(env);
  return fetchCached(`${site}/api/articles.json`, { env, fetchImpl });
}

export async function loadEditionIndex(cc, env, fetchImpl) {
  const { site } = envBases(env);
  return fetchCached(`${site}/${cc}/articles.json`, { env, fetchImpl });
}

export async function loadEditions(env, fetchImpl) {
  const { site } = envBases(env);
  try {
    return await fetchCached(`${site}/api/editions.json`, { env, fetchImpl });
  } catch {
    return null;
  }
}

export async function loadArticle(cc, slug, env, fetchImpl) {
  const { site, dk } = envBases(env);
  const urls = [`${site}/api/article/${cc}/${encodeURIComponent(slug)}.json`];
  if (cc === "dk") {
    urls.push(`${dk}/api/article/${encodeURIComponent(slug)}.json`);
    urls.push(`${dk}/api/article/dk/${encodeURIComponent(slug)}.json`);
  }
  let lastError = null;
  for (const url of urls) {
    try {
      return await fetchCached(url, { env, fetchImpl });
    } catch (err) {
      lastError = err;
    }
  }
  throw lastError || new Error("Article not found");
}

export async function loadLlms(cc, env, fetchImpl) {
  const { site, dk } = envBases(env);
  if (!cc) return fetchCached(`${site}/llms.txt`, { env, fetchImpl, as: "text" });
  if (cc === "dk") {
    try {
      return await fetchCached(`${dk}/llms.txt`, { env, fetchImpl, as: "text" });
    } catch {
      return fetchCached(`${site}/dk/llms.txt`, { env, fetchImpl, as: "text" });
    }
  }
  return fetchCached(`${site}/${cc}/llms.txt`, { env, fetchImpl, as: "text" });
}

export async function fetchDataApi(path, env, fetchImpl) {
  const { dataApi, dataAlias } = envBases(env);
  const urls = [`${dataApi}${path}`, `${dataAlias}${path}`];
  let lastError = null;
  for (const url of urls) {
    try {
      const response = await fetchImpl(url, { headers: { Accept: "application/json, text/plain, */*" } });
      if (!response.ok) {
        lastError = new Error(`Data API ${response.status} for ${url}`);
        lastError.status = response.status;
        continue;
      }
      const type = response.headers.get("content-type") || "";
      if (type.includes("json")) return { url, data: await response.json() };
      return { url, data: await response.text() };
    } catch (err) {
      lastError = err;
    }
  }
  throw lastError || new Error("Data API request failed");
}
