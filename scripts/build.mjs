import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { marked } from 'marked'
import { icon } from '../src/icons.mjs'

const base = 'https://rattle.dappweb.ai'
const repo = 'https://github.com/dappweb/rattle-cn'
const upstream = 'https://github.com/anthropics/rattle'
const pages = [
  ['/', 'Rattle 中文社区', '从求最大值的程序开始学习可验证编程，阅读 Rattle 中文指南与 AnTT 证明，动手检查契约。由 DappWeb 发起的独立开源社区。'],
  ['/first-proof/', '读懂第一个证明', '用 Rattle 的 max 函数，沿着程序、规格和 AnTT 证明理解两个分支。'],
  ['/lab/', '动手找一个反例', '互动练习，在浏览器切换实现与契约，枚举 65,536 组输入，查看通过数与反例。'],
  ['/setup/', '搭建本地环境', '在 Linux 上构建 Rattle 和 AnTT，检查 Toy.antt 与上游示例，了解运行要求与限制。'],
  ['/contract-example/', '检查完 65,536 组输入，为什么 max 还是错的？', '通过一个永远返回 255 的函数，发现程序契约中遗漏的条件。'],
  ['/glossary/', 'Rattle 与 AnTT 术语表', '了解 u8、规格、契约、ensures、total、证明目标和枚举等概念。']
]
const resources = [
  ['community', '/contract-example/', '检查完 65,536 组输入，为什么 max 还是错的？', '互动练习详解'],
  ['upstream', upstream, 'Rattle 与 AnTT 源码', '项目概览、示例与已知局限'],
  ['upstream', upstream+'/blob/main/rattle/docs/GUIDE.md', 'Rattle 编程指南', '语言语法、契约和证明'],
  ['upstream', upstream+'/blob/main/antt/docs/primer.md', 'AnTT 入门教程', '从小例子开始读证明'],
  ['community', 'https://github.com/fkodom/rattlings', 'Rattlings', '循序渐进的第三方练习'],
  ['community', 'https://github.com/rattlelang/awesome-rattle', 'Awesome Rattle', '社区维护的资源清单']
]
const rows = resources.map(([kind,url,title,desc]) => `<a data-kind="${kind}" href="${url}"><small>${kind==='upstream'?'上游文档':'社区项目'}</small><strong>${title}</strong><span>${desc}</span>${icon(url.startsWith('/')?'right':'out')}</a>`).join('\n')
const read = path => readFileSync(path,'utf8')
const template = name => read(`src/${name}.html`).replace('{{resources}}',rows).replace(/\{\{(\w+)\}\}/g,(_,key)=>icon(key))
const logo = `<a class="brand" href="/"><img src="/mark.svg" width="35" height="35" alt="">Rattle <span>中文社区</span></a>`
const nav = [['/','首页'],['/#learn','学习指南'],['/lab/','互动练习'],['/#resources','资源导航'],['/#community','社区']]
const search = `<dialog aria-label="搜索站内内容"><div class="panel"><div class="field">${icon('search')}<input type="search" autocomplete="off" aria-label="搜索文档与练习" id="query" placeholder="搜索文档与练习…"><button id="cancel" aria-label="关闭搜索">${icon('close')}</button></div>
<div class="results">${pages.slice(1).map(([url,title,desc])=>`<a href="${url}">${title}<small>${desc}</small></a>`).join('')}<p hidden id="empty">没找到相关内容，试试「契约」或「环境」。</p></div></div></dialog>`
function layout(path, title, desc, body) {
  const current = path=== '/' || path === '/lab/' ? path : '/#learn'
  const fullTitle = title + (path==='/'?' · 可验证编程与 AnTT 入门':' · Rattle 中文社区')
  return `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>${fullTitle}</title>
<meta name="description" content="${desc}">
${path ? `<link rel="canonical" href="${base}${path}"><meta property="og:url" content="${base}${path}">` : '<meta name="robots" content="noindex">'}
<meta property="og:site_name" content="Rattle 中文社区"><meta property="og:locale" content="zh_CN">
<meta property="og:type" content="${path==='/contract-example/'?'article':'website'}"><meta property="og:title" content="${fullTitle}"><meta property="og:description" content="${desc}">
<meta property="og:image" content="${base}/share.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/mark.svg"><link rel="stylesheet" href="/style.css">
<script type="module" src="/site.js"></script>
</head>
<body><a class="skip" href="#main">跳到正文</a>
<header><div class="wrap bar">${logo}
<nav id="nav" aria-label="主导航">${nav.map(([url,label])=>`<a href="${url}"${current===url?' class="active"':''}>${label}</a>`).join('')}</nav>
<div class="tools"><button id="open-search" aria-label="搜索站内内容">${icon('search')}<span>搜索</span><kbd>⌘ K</kbd></button>
<a class="git" aria-label="GitHub 开源仓库" href="${repo}">${icon('github')}</a>
<button id="menu" aria-expanded="false" aria-controls="nav" aria-label="打开导航">${icon('menu')}</button></div>
</div></header>
<main id="main">${body}</main>
<footer><div class="wrap">${logo}<p>由 DappWeb 发起的独立开源社区，与 Anthropic 无隶属关系。</p><div><a href="${repo}">GitHub</a><a href="${repo}/issues">反馈问题</a><a href="${repo}/blob/main/LICENSE">Apache-2.0</a></div></div></footer>
${search}</body></html>`
}
function article(path) {
  const slug = path.slice(1,-1)
  const text = slug==='lab' ? template('lab') : marked.parse(read(`docs/${slug}.md`))
    .replaceAll('href="'+base+'/', 'href="/')
    .replace(/href="([\w-]+)\.md"/g,'href="/$1/"')
    .replaceAll('<table>','<div class="table"><table>').replaceAll('</table>','</table></div>')
  const next = {lab:4,'first-proof':2,setup:1,'contract-example':2,glossary:1}[slug]
  return `<article><a class="back" href="/#learn">← 返回学习路径</a>${text}
    <a class="next" href="${pages[next][0]}">${pages[next][1]} ${icon('right')}</a></article>`
}
for (const [path,title,desc] of pages) {
  mkdirSync('public'+path,{recursive:true})
  writeFileSync(`public${path}index.html`,layout(path,title,desc,path==='/'?template('home'):article(path)))
}
writeFileSync('public/404.html',layout('', '页面未找到', '请返回首页查看最新内容。','<article><h1>页面未找到</h1><a href="/">返回首页</a></article>'))
writeFileSync('public/sitemap.xml',`<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${pages.map(([path])=>`  <url><loc>${base}${path}</loc></url>`).join('\n')}
</urlset>\n`)
