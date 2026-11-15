#!/usr/bin/env python3
"""Build the printable, linked PDF from exactly the reviewed repository JSON.
No invented audience, revenue, client, policy-check or case data is introduced.
"""
from __future__ import annotations
import hashlib
import html
import json
from pathlib import Path
import shutil
from weasyprint import HTML, CSS
import fitz

ROOT=Path(__file__).resolve().parents[1]
URL="https://aipmandy.github.io/HowToMakeMoneyOnYouTube/"
def load(filename):
    return json.loads((ROOT/"data"/filename).read_text(encoding="utf-8"))
def e(value):
    return html.escape(str(value),quote=True)
def link(url,label):
    return f'<a href="{e(url)}">{e(label)}</a>'
def block(title,content,kind="section"):
    return f'<section class="{kind}"><h2>{e(title)}</h2>{content}</section>'
def p(value):
    return f"<p>{e(value)}</p>"
def ul(items):
    return "<ul>"+"".join(f"<li>{e(x)}</li>" for x in items)+"</ul>"
def main():
    guides=load("guides.json")
    days=load("plan90.json")
    cases=load("cases.json")
    sources=load("sources.json")
    meta=load("meta.json")
    assert len(guides)>=36 and len(days)==90 and len(sources)>=19
    fragments=[]
    fragments.append('<section class="cover"><p class="eyebrow">OPEN SOURCE · YOUTUBE CREATOR FIELD GUIDE</p>'
        '<h1>YouTube<br>不露脸赚钱<br><small>保姆级实战手册</small></h1>'
        '<p class="deck">36 章可执行教程 · 90 天原始任务清单 · 可追溯资料和案例边界</p>'
        '<p class="lead">从问题、脚本和原创素材，到发布、复盘与服务转化。'
        '所有收入数字都必须以真实台账证明；本指南不承诺涨粉或赚钱。</p>'
        '<div class="cover-contact"><strong>AI 酋长 Andy</strong><br>'
        '个人微信：AIPMAndy<br>'
        +link("https://metaver.vip/","metaver.vip · 个人官网")+'<br>'
        +link("https://www.a6no1.cn/","a6no1.cn · 星觉科技")+'<br>'
        +link("https://metaver.vip/services","咨询和陪跑服务")+'</div>'
        f'<p class="footnote">原始资料标记更新：{e(meta["content_updated_at"])} · PDF 从 GitHub 版本生成，不代表全部第三方规定已于今天重新核验</p></section>')
    fragments.append('<section class="toc"><h2>阅读导航</h2><p>目录与章节标题可在 PDF 中点击跳转；学习进度与真实成果请自行留存。</p>'
       +'<ol class="toc-list">'+''.join(f'<li><a href="#chapter-{e(g["id"])}">{e(g["title"])}</a></li>' for g in guides)
       +'</ol></section>')
    for g in guides:
        slug=g["id"]
        chunks=[f'<p class="chapter-index">{e(g["stage"])} · GUIDE {int(g["index"])+1:02d}</p>',
                p(g["overview"]),'<h3>跟着做</h3>',
                '<ol class="steps">'+''.join(f'<li>{e(x)}</li>' for x in g["steps"])+'</ol>',
                '<h3>可验收成果</h3>',p(g["deliverable"]),
                '<h3>示范说明 · 教学模拟</h3>',p(g.get("worked_example","无示例")),
                '<h3>常见失败</h3>',p(g.get("common_failure","未记录")),
                '<h3>验证方法 / 边界</h3>',p(g["verification"]),
                '<p class="source-ref">网页与源码：'+link(URL+"guides/"+slug+"/",URL+"guides/"+slug+"/")+'</p>']
        fragments.append(f'<section class="chapter" id="chapter-{e(slug)}"><h2>{e(g["title"])}</h2>'+''.join(chunks)+'</section>')
    plan_parts=['<p>以下为行动建议，不代表已完成的工作或已取得的 YouTube 数据。'
       '完成标准要求保存可复验的作品、截图或记录。</p>']
    for phase in ["启动","放大","变现验证"]:
        plan_parts.append(f'<h3>{e(phase)}</h3><div class="days">')
        for x in [d for d in days if d["phase"]==phase]:
            plan_parts.append(f'<article class="day"><strong>Day {int(x["day"]):02d} · {e(x["task"])}</strong>'
                f'<p>验收：{e(x["done_criteria"])}</p></article>')
        plan_parts.append('</div>')
    fragments.append(block("90 天行动计划",''.join(plan_parts),"plan"))
    case_html=['<p>下列为第三方公开资料或创作者自述；未审计的成果不作为本项目业绩。</p>']
    for c in cases:
        case_html.append(f'<article class="case"><h3>{e(c["name"])}</h3><p>{e(c["observed"])}</p>'
          f'<p>可复用方式：{e(c["reusable"])}</p><p>限制：{e(c["limits"])}</p>'
          f'<p>信息性质：{e(c["claim_type"])} · 来源核查日期：{e(c["checked_at"])}</p>'
          +'<p>源资料：'+link(c["primary_source"],c["primary_source"])+'</p></article>')
    fragments.append(block("公开案例与证据分级",''.join(case_html),"cases"))
    source_html=['<p>以下日期为原始材料的历史核查日期，并非本次在线核验日期。'
       '平台资格、版权、合成内容披露和变现门槛请在发布前重读官方原文。</p>']
    source_html+= [f'<p class="source-item">{link(x["url"],x["title"])}<br>'
      f'<small>类型：{e(x["category"])} · 原核查：{e(x["checked_at"])}</small></p>' for x in sources]
    fragments.append(block("来源索引 · 原文链接",''.join(source_html),"sources"))
    fragments.append('<section class="outro"><h2>用作品代替故事，用记录代替猜测。</h2>'
      +p("教程和模板免费开放。发布内容前，请自己核实事实、授权、平台规则与目标地区资格。")
      +'<p>微信：AIPMAndy · '+link("https://metaver.vip/","个人官网")+' · '
      +link("https://www.a6no1.cn/","公司官网")+' · '+link("https://metaver.vip/services","咨询/陪跑")+'</p>'
      +'<p>'+link("https://github.com/AIPMAndy/HowToMakeMoneyOnYouTube","查看开源项目与最新版本")+'</p></section>')
    style=r"""
@page {size:A4; margin:17mm 17mm 20mm; @bottom-left {content:"AI 酋长 Andy  /  AIPMAndy";color:#798188;font-size:8pt;} @bottom-right {content:counter(page);color:#798188;font-size:8pt;}}
* {box-sizing:border-box;}
html {font-family:"Noto Sans CJK SC","Noto Sans CJK",sans-serif;font-size:10pt;color:#19212b;line-height:1.7;}
body {margin:0;} a {color:#14518b;text-decoration:none;} p {margin:7px 0 10px;}
h1,h2,h3 {font-weight:750;line-height:1.3;break-after:avoid;} h1{font-size:32pt;letter-spacing:-.5px;}
h2{font-size:20pt;margin:0 0 13px;} h3{font-size:11.5pt;margin:17px 0 5px;color:#253f4e;}
.eyebrow,.chapter-index{color:#526e80;text-transform:uppercase;letter-spacing:.14em;font-size:9pt;font-weight:700;}
.cover {page-break-after:always;padding-top:21mm;} .cover h1 {font-size:42pt;margin:25mm 0 12mm;}
.cover h1 small{font-size:20pt;color:#446170;} .deck{font-size:13pt;font-weight:650;line-height:1.7;}
.cover .lead{max-width:145mm;line-height:2;color:#51606b;}
.cover-contact{margin-top:35mm;padding:9mm 10mm;background:#f1f5f6;border-left:3pt solid #165d83;line-height:2.1;}
.footnote{margin-top:10mm;color:#71808b;font-size:8.5pt;}
.toc {break-after:page;} .toc-list{columns:2;column-gap:10mm;padding-left:18px;line-height:1.7;}
.toc-list li{break-inside:avoid;margin:0 0 4px;font-size:9pt;}
.chapter{break-before:page;} .chapter h2{padding-bottom:12px;border-bottom:1px solid #d9e3e8;}
.steps{padding-left:24px;} li{margin:7px 0;} .source-ref{font-size:8pt;color:#64717b;overflow-wrap:anywhere;}
.plan,.cases,.sources,.outro {break-before:page;} .day,.case,.source-item{break-inside:avoid;border-bottom:1px solid #e0e5e9;padding:7px 0 10px;}
.day p,.source-item{font-size:9pt;} .case p{font-size:9.5pt;}
.source-item a{overflow-wrap:anywhere;} small{color:#71808b;} .outro{padding-top:45mm;}
"""
    doc='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>YouTube 不露脸赚钱保姆级攻略 · AI 酋长 Andy</title></head><body>'+''.join(fragments)+'</body></html>'
    dest=ROOT/"pdf"/"youtube-faceless-guide.pdf"
    dest.parent.mkdir(parents=True,exist_ok=True)
    HTML(string=doc,base_url=str(ROOT)).write_pdf(dest,stylesheets=[CSS(string=style)])
    site_pdf=ROOT/"docs"/"pdf"/dest.name
    site_pdf.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(dest,site_pdf)
    source_files=["guides.json","plan90.json","cases.json","sources.json","meta.json"]
    source_sha=hashlib.sha256(b"".join((ROOT/"data"/name).read_bytes() for name in source_files)).hexdigest()
    with fitz.open(dest) as check:
        version={"source_updated_at":meta["content_updated_at"],"source_sha256":source_sha,"pages":check.page_count,
                 "chapters":len(guides),"plan_days":len(days),"sha256":hashlib.sha256(dest.read_bytes()).hexdigest(),
                 "generator":"scripts/build_pdf.py","qa":"scripts/check_pdf.py"}
    (ROOT/"pdf"/"edition.json").write_text(json.dumps(version,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("PDF GENERATED",dest,version)
if __name__=="__main__":
    main()
