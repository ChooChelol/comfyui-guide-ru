"""Read all lessons as rendered Markdown, verify targets/tables/code, not just string matches."""
from course import *
from markdown_it import MarkdownIt
import html,collections,urllib.parse,io,sys,csv
from lxml import html as dom
from check_course import read_book

def run():
    z=read_book();md=MarkdownIt('commonmark',{'html':True}).enable('table');counts=collections.Counter();problems=[];refs=set();unsafe=set();allids={}
    paths=sorted((OUT/'lessons').glob('*.md'))+sorted(ROOT.glob('*.md'))+sorted(CHECK.glob('*.md'))+sorted((ROOT/'tools').rglob('*.md'))
    for path in paths:
        name=path.relative_to(ROOT).as_posix();raw=path.read_text('utf-8');tree=dom.fragment_fromstring(md.render(raw),create_parent='main');counts['documents']+=1
        if path.parent==OUT/'lessons':
            id=path.stem;r=z['rows'][id];counts['lessons']+=1
            if len(tree.xpath('./h1'))!=1 or not tree.xpath('./h1')[0].text_content().startswith(id+' · '):problems.append((name,'h1'))
            headings=tree.xpath('./h2');steps=[t for t in headings if re.match('^[0-9]+\\. ',t.text_content())];counts['steps']+=len(steps)
            if len(steps)!=len(r['steps']):problems.append((name,'steps',len(steps)))
            if len(tree.xpath('.//details'))!=1+len(r.get('graphs',[])):problems.append((name,'details'))
            seen=[k.text_content().removesuffix('\n') for k in tree.xpath('.//pre/code')];want=[s[1] for s in r['examples']]
            if seen!=want:problems.append((name,'copy',len(seen),len(want)))
            if id=='02.03':
                pts=tree.xpath('./table')[-1].xpath('tbody/tr')
                assert len(pts)==len(z['cfg']) and [int(n.xpath('td')[1].text_content()) for n in pts]==[i['near_white']for i in z['cfg']]
            counts['examples']+=len(seen);counts['tables']+=len(r['tables'])
            if len(tree.xpath('.//table'))!=len(r['tables'])+len(r.get('graphs',[]))+(id=='02.03'):problems.append((name,'table',len(tree.xpath('.//table'))))
            for table,rows in zip(tree.xpath('./table'),r['tables']):
                if len(table.xpath('./tbody/tr'))!=len(rows)-1 or len(table.xpath('thead/tr/th'))!=len(rows[0]):problems.append((name,'table size'))
        tags={i.tag for i in tree.iter() if isinstance(i.tag,str)}
        for t in tags-{'main','h1','h2','h3','h4','h5','hr','p','a','em','strong','ul','ol','code','pre','blockquote','li','img','br','details','summary','td','th','thead','tbody','table','tr','s','span','sup'}:unsafe.add((name,t))
        allids[path]=set(tree.xpath('//@id'))
        for href in tree.xpath('//a/@href|//img/@src'):
            data=urllib.parse.urlsplit(href)
            if data.scheme in ('http','https'):
                refs.add(href);continue
            if data.scheme or data.netloc:problems.append((name,'suspicious',href[:76]));continue
            f=(path.parent/urllib.parse.unquote(data.path)).resolve() if data.path else path
            if not f.is_file() or not f.is_relative_to(ROOT):problems.append((name,'broken',href[:116]))
            if f==path and data.fragment and data.fragment not in allids[path]:problems.append((name,'anchor',data.fragment))
            counts['local_links']+=1
    for sheet in [ROOT/'WORKFLOWS.csv',CHECK/'alignment.csv']:
        rows=list(csv.reader(io.StringIO(sheet.read_text('utf-8-sig')),delimiter=';'));assert len({len(r) for r in rows})==1
        for i,row in enumerate(rows[1:]):
            for j,cell in enumerate(row):
                if cell.strip() and cell.lstrip()[0] in '=+-@':problems.append((sheet.name,i,j,'csv first sign'))
    counts.update({'external_destinations':len(refs),'suspect_tags':len(unsafe),'failures':len(problems)});print(encode(counts));print('issues',str(problems[:16])[:620],str(sorted(unsafe))[:450]);assert not unsafe and not problems and counts['lessons']==235 and counts['steps']==z['tally']['steps']
if __name__=='__main__':run()