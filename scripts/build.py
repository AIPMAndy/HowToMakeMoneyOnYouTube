#!/usr/bin/env python3
"""Build standalone guide pages + browser data from the reviewed JSON source of truth.
Only Python stdlib is required. No external requests or secrets.
"""
from __future__ import annotations
import html, json, os, pathlib, re
from urllib.parse import quote

ROOT = pathlib.Path(__file__).resolve().parents[1]
SITE = ROOT / 'docs'
DEFAULT_URL = 'https://aipmandy.github.io/HowToMakeMoneyOnYouTube/'
SITE_URL = os.getenv('SITE_URL', DEFAULT_URL).rstrip('/') + '/'

def load(name):
    return json.loads((ROOT/'data'/name).read_text(encoding='utf-8'))

def safe(x):
    return html.escape(str(x), quote=True)

def link(slug):
    return f'{SITE_URL}guides/{quote(slug)}/'

# Contextual links stay relative so every chapter also works in the local handbook.
TASK_LINKS = {'03-demand': ('把一个问题带进评分器', '先记下原始搜索词或公开问题、出处和记录日期。没有证据时，先把选题留在假设栏。', 'score', '给选题打分'), '04-evidence': ('核对证据类型', '区分公开页面、创作者自述、教学测算和实际到账。独立样本之间不能相互佐证。', 'worked-example', '查看评分和回款的区别'), '12-analytics': ('按同一个时间窗口复盘', '有播放数据时再填写诊断，缺失的指标留空。演示视频不可作真实基准。', 'clinic', '打开单集诊断'), '14-money': ('查看不同的收益口径', '广告收入预估、赞助合同和实际到账分别记录。只有付款记录能支持到账说法。', 'worked-example', '核对演示数据和收入依据'), '21-storyboard': ('先排好三个镜头', '拖动时间轴，核对结果展示、完整操作和结果验证各占的时长。', 'exercise', '试排一分钟分镜'), '29-economics': ('试算一次制作成本', '填入假设做敏感性比较。保留假设和实际收支两套记录。', 'economy', '打开情景测算'), '33-first-sale': ('核对订单与回款', '有咨询时先确认交付范围。订单、到账和退款都需要各自的凭据。', 'worked-example', '核对一次咨询到收款的记录')}

def related_task(slug):
    if slug not in TASK_LINKS:
        return ''
    title, note, anchor, label = TASK_LINKS[slug]
    return (f'<section class="article-panel"><h2>{safe(title)}</h2><p>{safe(note)}</p>'
            f'<a class="button-primary" href="../../index.html#{safe(anchor)}">{safe(label)} ↗</a></section>')

def guide_html(g):
    steps = '\n'.join(f'<li><label><input type="checkbox"> <span>{safe(step)}</span></label></li>' for step in g['steps'])
    schema = {'@context':'https://schema.org','@type':'HowTo', 'name':g['title'], 'description':g['overview'],
              'inLanguage':'zh-CN','step':[{'@type':'HowToStep','text':s} for s in g['steps']]}
    jsonld = json.dumps(schema,ensure_ascii=False).replace('<','\\u003c')
    example = f'''<section class="article-panel"><h2>完整示例：本章怎样落地</h2><p>{safe(g.get('worked_example','请按本章步骤完成独立演示。'))}</p><h2>最容易失败的地方</h2><p>{safe(g.get('common_failure','缺少对观众结果的验证。'))}</p><h2>验收门槛</h2><p>{safe(g.get('verification','保留完成本章的原始证据。'))}</p></section>'''
    path = f'../../assets/style.css'
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{safe(g['title'])} · YouTube 不露脸赚钱教程</title>
<meta name="description" content="{safe(g['overview'][:140])}">
<link rel="canonical" href="{safe(link(g['id']))}"><link rel="stylesheet" href="{path}"><link rel="stylesheet" href="../../assets/youtube-theme.css">
<meta property="og:type" content="article"><meta property="og:title" content="{safe(g['title'])}"><meta property="og:description" content="{safe(g['overview'][:140])}"><meta property="og:image" content="{SITE_URL}assets/practice-card.png">
<script type="application/ld+json">{jsonld}</script></head><body class="article-body">
<header class="site-header"><a class="brand" href="../../index.html"><span class="brand-mark">▶</span><strong>AI酋长Andy</strong><span class="brand-dot">/</span> YouTube 开源教程</a><a class="back" href="../../index.html#guides">返回全部指南 ↗</a></header>
<main class="article-shell"><p class="eyebrow">{safe(g['stage'])} · GUIDE {g['index']+1:02d}</p><h1>{safe(g['title'])}</h1><p class="article-lead">{safe(g['overview'])}</p>
<section class="article-panel"><h2>跟着做：逐步完成</h2><ol class="article-checks">{steps}</ol><p class="hint">这些勾选仅在当前页面有效；完整进度请在主页勾选并导出备份。</p></section>
{example}{related_task(g["id"])}
<section class="article-panel"><h2>本章交付物</h2><p>{safe(g['deliverable'])}</p><h2>关键判断</h2><p>{safe(g['insight'])}</p></section>
<section class="article-panel"><h2>下一步</h2><p>回到主站打开 90 天任务表，完成本章后记录证据，而不是只做阅读打卡。</p><a class="button-primary" href="../../index.html#plan">继续执行 90 天计划 ↗</a></section>
<section class="article-panel article-contact"><h2>联系 AI酋长Andy</h2><p>个人微信：<strong>AIPMAndy</strong>（在微信搜索添加，备注「YouTube 教程」）</p><p>个人官网：<a href="https://metaver.vip/" target="_blank" rel="noopener noreferrer">metaver.vip ↗</a></p></section><footer class="article-foot">免费开源 · AI酋长Andy · <a href="https://github.com/AIPMAndy">GitHub</a> · <a href="https://www.a6no1.cn/">公司官网</a> · <a href="https://metaver.vip/">个人官网</a> · 个人微信 AIPMAndy</footer></main></body></html>'''

def build():
    guides=load('guides.json'); cases=load('cases.json'); ideas=load('ideas.json'); plan=load('plan90.json'); sources=load('sources.json')
    payload={'guides':guides,'cases':cases,'ideas':ideas,'plan':plan,'sources':sources,'generated_at':load('meta.json')['content_updated_at'],'site_url':SITE_URL}
    js='/* Auto-generated from data/*.json; edit data, then run python scripts/build.py. */\nwindow.YT_DATA = '+json.dumps(payload,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')+';\n'
    (SITE/'assets'/'data.js').write_text(js,encoding='utf-8')
    for g in guides:
        d=SITE/'guides'/g['id']; d.mkdir(parents=True,exist_ok=True)
        (d/'index.html').write_text(guide_html(g),encoding='utf-8')
    stamp = load('meta.json')['content_updated_at']
    urls=[(SITE_URL,'2026-12-29','weekly')]+[(link(g['id']),'2026-12-29' if g['id'] in TASK_LINKS else stamp,'monthly') for g in guides]
    x=['<?xml version="1.0" encoding="UTF-8"?>','<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    x.extend(f'<url><loc>{safe(url)}</loc><lastmod>{stamp}</lastmod><changefreq>{freq}</changefreq></url>' for url,stamp,freq in urls)
    x.append('</urlset>')
    (SITE/'sitemap.xml').write_text('\n'.join(x)+'\n',encoding='utf-8')
    (SITE/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {SITE_URL}sitemap.xml\n',encoding='utf-8')
    index = [
        '# YouTube 不露脸创作手册',
        '',
        '> 从选题、核实资料到录屏、剪辑和复盘，按章节练习制作原创视频。收入测算只演示不同条件下的结果，不承诺收益。',
        '',
        *('## 只读练习 · For agents\n\n- [可引用的简答](https://aipmandy.github.io/HowToMakeMoneyOnYouTube/#worked-example)：YouTube 选题拿到 89 分，就能证明有人愿意付钱吗？\n- [双语示例与依据](https://aipmandy.github.io/HowToMakeMoneyOnYouTube/practice-example.md) · [静态 JSON](https://aipmandy.github.io/HowToMakeMoneyOnYouTube/practice-example.json) · [网页练习](https://aipmandy.github.io/HowToMakeMoneyOnYouTube/#score)\n- 不能。89 分是手册中五项主观评分的加权结果，只用于安排试拍顺序。观众问题要有出处，付费要另查订单和实际到账。\n- 读取 inputs，对照 expected_output。遇到缺失或矛盾信息时参考 on_error，再查看 next_step 和 sources。示例无需登录或提交，未验证真实需求或回款。\n- Does a YouTube topic score of 89 prove anyone will pay? Read the static example and its sources. No API, login or submission is needed. Do not infer sales from the example.'.replace(DEFAULT_URL, SITE_URL)).splitlines(),
        '',
        '## 实操资源',
        '',
        f'- [手册首页]({SITE_URL}): 分镜练习、选题评分和 90 天计划。',
        f'- [离线版 PDF]({SITE_URL}pdf/youtube-faceless-guide.pdf): 下载后可按目录阅读。',
        '- [项目源码](https://github.com/AIPMAndy/HowToMakeMoneyOnYouTube): 教程数据与生成脚本。',
        '- [作者主页](https://metaver.vip/): AI酋长Andy。',
        '',
        '## 分章教程',
        '',
    ]
    index.extend(f'- [{g["title"]}]({link(g["id"])})' for g in guides)
    (SITE/'llms.txt').write_text('\n'.join(index) + '\n', encoding='utf-8')
    print(f'Generated {len(guides)} searchable guides, {len(plan)} plan days, {len(urls)} URLs')

if __name__=='__main__': build()
