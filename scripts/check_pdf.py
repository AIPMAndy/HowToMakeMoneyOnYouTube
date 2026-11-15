#!/usr/bin/env python3
"""Render every PDF page, verify searchable text, margins, destinations and links."""
import hashlib,json,re
from pathlib import Path
import fitz
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
pdf=ROOT/"pdf"/"youtube-faceless-guide.pdf"
qa=ROOT/"artifacts"/"pdf-qa"
qa.mkdir(parents=True,exist_ok=True)
guides=json.loads((ROOT/"data"/"guides.json").read_text(encoding="utf-8"))
raw=pdf.read_bytes()
with fitz.open(pdf) as doc:
    text="".join(page.get_text() for page in doc)
    normalized=re.sub(r"\s+","",text)
    missing=[g["title"] for g in guides if re.sub(r"\s+","",g["title"]) not in normalized]
    assert not missing,f"Chapters missing in selectable text: {missing}"
    for marker in ["AIPMAndy","metaver.vip","a6no1.cn","90 天行动计划","来源索引"]:
        assert re.sub(r"\s+","",marker) in normalized,marker
    assert doc.page_count>=40,doc.page_count
    links=sum(len(page.get_links()) for page in doc)
    assert links>=36,links
    toc=doc.get_toc()
    assert len(toc)>=36,len(toc)
    thumbnails=[]
    empty=[]
    out_of_bounds=[]
    for n,page in enumerate(doc):
        content=page.get_text().strip()
        if not content:empty.append(n+1)
        for block in page.get_text("blocks"):
            if len(block)>=5 and isinstance(block[4],str) and block[4].strip():
                x0,y0,x1,y1=block[:4]
                if x0<-2 or y0<-2 or x1>page.rect.width+2 or y1>page.rect.height+2:
                    out_of_bounds.append({"page":n+1,"bbox":[round(v,1) for v in block[:4]]})
        pix=page.get_pixmap(matrix=fitz.Matrix(.36,.36),alpha=False)
        thumbnails.append(Image.frombytes("RGB",[pix.width,pix.height],pix.samples))
    assert not empty,f"Blank pages: {empty}"
    assert not out_of_bounds,f"Text outside page: {out_of_bounds[:10]}"
    cols=6
    rows=(len(thumbnails)+cols-1)//cols
    cellw=max(x.width for x in thumbnails)+18
    cellh=max(x.height for x in thumbnails)+30
    sheet=Image.new("RGB",(cols*cellw,rows*cellh),"#ebeff2")
    draw=ImageDraw.Draw(sheet)
    for n,img in enumerate(thumbnails):
        x=(n%cols)*cellw+9
        y=(n//cols)*cellh+16
        sheet.paste(img,(x,y))
        draw.text((x,y-14),str(n+1),fill="#222222")
    sheet.save(qa/"all-pages.png",optimize=True)
    edition=json.loads((ROOT/"pdf"/"edition.json").read_text(encoding="utf-8"))
    assert edition["sha256"]==hashlib.sha256(raw).hexdigest()
    source_files=["guides.json","plan90.json","cases.json","sources.json","meta.json"]
    current_source_sha=hashlib.sha256(b"".join((ROOT/"data"/name).read_bytes() for name in source_files)).hexdigest()
    assert edition.get("source_sha256")==current_source_sha,"Stale PDF: source JSON changed; rebuild before deployment"
    site_pdf=ROOT/"docs"/"pdf"/pdf.name
    assert site_pdf.read_bytes()==raw
    report={"pages":doc.page_count,"chapter_count":len(guides),"bookmark_count":len(toc),
            "link_count":links,"text_characters":len(text),"blank_pages":empty,
            "out_of_bounds":out_of_bounds,"sha256":edition["sha256"],
            "automated_rendered_pages":len(thumbnails),"human_high_zoom_signed":False,
            "real_ios_android_signed":False}
    (qa/"report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("PASS PDF FULL PAGE QA",report)
