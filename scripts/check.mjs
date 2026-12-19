import assert from 'node:assert/strict'
import { readFileSync, statSync } from 'node:fs'
import { resolve, sep } from 'node:path'
import { fileURLToPath } from 'node:url'
import { check } from '../public/core.mjs'

const root = fileURLToPath(new URL('../public', import.meta.url))
const domain = 'rattle.dappweb.ai'
const origin = `https://${domain}`
const routes = ['/', '/lab/', '/first-proof/', '/setup/', '/glossary/', '/contract-example/']
const read = file => readFileSync(file, 'utf8')

// Returning x fails exactly when x < y. Returning 255 fails exact when both inputs are below 255.
for (const [impl, spec, failed, first] of [
  ['max', 'lower', 0, null],
  ['max', 'exact', 0, null],
  ['first', 'lower', 256 * 255 / 2, [0, 1, 0]],
  ['first', 'exact', 256 * 255 / 2, [0, 1, 0]],
  ['cap', 'lower', 0, null],
  ['cap', 'exact', 255 ** 2, [0, 0, 255]],
]) {
  assert.deepEqual(check(impl, spec), { failed, first }, `check(${impl}, ${spec})`)
}

// Read the generated static tags only, skipping HTML comments and inline script/style bodies.
const cache = new Map()
function tags(file) {
  if (cache.has(file)) return cache.get(file)
  const html = read(file).replace(/<!--[\s\S]*?-->/g, '')
    .replace(/(<(script|style)\b[^>]*>)[\s\S]*?<\/\2\s*>/gi, '$1')
  const result = []
  for (const [, tag, raw] of html.matchAll(/<([a-z][\w:-]*)\b((?:"[^"]*"|'[^']*'|[^'">])*)>/gi)) {
    const attrs = Object.create(null)
    for (const [, key, double, single, bare] of raw.matchAll(/\s+([\w:-]+)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/g)) {
      attrs[key.toLowerCase()] = (double ?? single ?? bare).replaceAll('&amp;', '&')
    }
    result.push({ tag: tag.toLowerCase(), attrs })
  }
  cache.set(file, result)
  return result
}

function localFile(url, source) {
  let file = resolve(root, '.' + decodeURIComponent(url.pathname))
  assert.ok(file === root || file.startsWith(root + sep), `Outside public/ in ${source}`)
  if (statSync(file, { throwIfNoEntry: false })?.isDirectory()) file = resolve(file, 'index.html')
  assert.ok(statSync(file, { throwIfNoEntry: false })?.isFile(), `Missing ${url.pathname} in ${source}`)
  return file
}

const canonical = []
for (const route of [...routes, '/404.html']) {
  const page = new URL(route, origin)
  const elements = tags(localFile(page, route))
  const links = []
  let noindex = false
  for (const { tag, attrs } of elements) {
    if (tag === 'link' && /(?:^|\s)canonical(?:\s|$)/i.test(attrs.rel)) links.push(attrs.href)
    if (tag === 'meta' && attrs.name?.toLowerCase() === 'robots' && /\bnoindex\b/i.test(attrs.content)) noindex = true
    for (const ref of [attrs.href, attrs.src]) {
      if (ref === undefined) continue
      const url = new URL(ref, page)
      if (url.origin !== origin) continue
      const target = localFile(url, route)
      if (url.hash && target.endsWith('.html')) {
        const id = decodeURIComponent(url.hash.slice(1))
        assert.ok(tags(target).some(el => el.attrs.id === id), `Missing anchor ${ref} in ${route}`)
      }
    }
  }
  if (route === '/404.html') {
    assert.ok(noindex, '404.html needs robots noindex')
  } else {
    assert.ok(!noindex, `Unexpected noindex in ${route}`)
    assert.deepEqual(links, [page.href], `Wrong canonical in ${route}`)
    canonical.push(...links)
  }
}

const xml = read(resolve(root, 'sitemap.xml'))
const locations = [...xml.matchAll(/<loc>\s*([^<]+?)\s*<\/loc>/g)].map(match => match[1])
assert.deepEqual(locations.sort(), canonical.sort(), 'Sitemap must list each canonical URL once')
const robots = read(resolve(root, 'robots.txt'))
const maps = [...robots.matchAll(/^\s*sitemap:\s*(\S+)/gim)].map(match => match[1])
assert.ok(maps.includes(`${origin}/sitemap.xml`), 'robots.txt needs the sitemap URL')

const config = JSON.parse(read(new URL('../wrangler.jsonc', import.meta.url)))
assert.deepEqual(config.routes, [{ pattern: domain, custom_domain: true }])
assert.ok(!('route' in config), 'Unexpected alternate deployment route')
for (const env of Object.values(config.env ?? {})) {
  assert.ok(!('route' in env || 'routes' in env), 'Unexpected environment deployment route')
}
assert.equal(config.workers_dev, false)
assert.equal(config.preview_urls, false)
console.log('Passed 6 lab cases, 7 HTML pages, local links, sitemap, robots and custom domain checks.')
