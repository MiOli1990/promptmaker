"""Use a publisher index to prioritise links declared by a saved page. No browser control."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone, timedelta
from hashlib import sha256
from html.parser import HTMLParser
import ipaddress
import json
import os
from pathlib import Path
import re
import tempfile
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.request import build_opener, HTTPRedirectHandler, Request

PROJECT = 'https://gitflic.ru/project/magnolia1234/bypass-paywalls-clean-filters'
URL = PROJECT + '/blob/raw?file=bpc-paywall-filter.txt'
LIMIT = 2_000_000
DEFAULT = Path.home() / '.scrapem' / 'publisher-index.json'
DOMAIN = re.compile(r'(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}\Z')
VERSION = re.compile(r'\d{1,5}(?:\.\d{1,5}){2,5}\Z')

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise ValueError('unexpected redirect from index source')

def fetch():
    with build_opener(NoRedirect).open(Request(URL, headers={'User-Agent':'ScrapeM-PublisherIndex/1.0'}),timeout=15) as result:
        if result.status != 200 or result.geturl() != URL:
            raise ValueError('unexpected index response')
        return result.read(LIMIT+1)

def host(name):
    if not name or not DOMAIN.fullmatch(name) or name.endswith(('.internal','.localhost','.local','.test','.invalid','.lan','.home','.onion')):
        return False
    try:
        ipaddress.ip_address(name)
        return False
    except ValueError:
        return True

def checksum(record):
    return sha256(json.dumps(record, sort_keys=True, separators=(',',':')).encode()).hexdigest()

def compile_index(data):
    if not isinstance(data,bytes) or not 1 <= len(data) <= LIMIT:
        raise ValueError('index size out of range')
    lines=data.decode('utf-8-sig').splitlines()
    header=lines[:12]
    if not lines or lines[0]!='! Title: Bypass Paywalls Clean filter' or '! Homepage: '+PROJECT not in header:
        raise ValueError('unexpected source')
    tags=[line[11:].strip() for line in header if line.startswith('! Version: ')]
    if len(tags)!=1 or not VERSION.fullmatch(tags[0]):
        raise ValueError('unexpected revision')
    # Only positive publisher names to the left of ## survive. Never save a selector, URL rule or script.
    names=sorted({n for line in lines if '##' in line and not line.startswith('!')
                  for n in line.partition('##')[0].lower().split(',') if host(n)})
    if len(names)<100 or len(names)>20000:
        raise ValueError('unexpected publisher count')
    doc=dict(source=URL,version=tags[0],source_sha256=sha256(data).hexdigest(),
             checked=datetime.now(timezone.utc).isoformat(),publishers=names)
    doc['checksum']=checksum(doc)
    return doc

def read_index(path):
    if path.is_symlink() or path.stat().st_size>LIMIT:
        raise ValueError('unexpected index file')
    doc=json.loads(path.read_bytes())
    if not isinstance(doc,dict) or set(doc)!={'source','version','source_sha256','checked','publishers','checksum'}:
        raise ValueError('invalid fields')
    if doc.pop('checksum')!=checksum(doc) or doc['source']!=URL or not VERSION.fullmatch(str(doc['version'])):
        raise ValueError('damaged index')
    if not re.fullmatch('[a-f0-9]{64}',doc['source_sha256']):
        raise ValueError('invalid source digest')
    names=doc['publishers']
    if not isinstance(names,list) or not 100<=len(names)<=20000 or names!=sorted(set(names)) or not all(host(x) for x in names):
        raise ValueError('invalid publishers')
    stamp=datetime.fromisoformat(doc['checked'])
    if stamp.tzinfo is None or stamp>datetime.now(timezone.utc)+timedelta(minutes=5):
        raise ValueError('invalid time')
    return doc

def status(path=DEFAULT):
    try:
        d=read_index(path)
    except FileNotFoundError:
        return {'state':'absent'}
    except (OSError,ValueError,TypeError,KeyError,RecursionError):
        return {'state':'unusable'}
    old=datetime.now(timezone.utc)-datetime.fromisoformat(d['checked'])>timedelta(days=1)
    return dict(state='refresh_available' if old else 'ready',version=d['version'],source_sha256=d['source_sha256'],
                checked=d['checked'],publishers=len(d['publishers']))

def update(path=DEFAULT, get=fetch):
    d=compile_index(get())
    prev=status(path)
    if 'version' in prev:
        rev=lambda s:tuple(map(int,s.split('.')))
        if rev(d['version'])<rev(prev['version']):
            raise ValueError('upstream revision went backwards')
        if len(d['publishers'])<prev['publishers']*.7:
            raise ValueError('unexpected loss of publisher coverage')
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.is_symlink():
        raise ValueError('refusing a linked cache')
    temp=None
    try:
        with tempfile.NamedTemporaryFile('w',encoding='utf-8',dir=path.parent,delete=False) as out:
            temp=Path(out.name)
            json.dump(d,out,separators=(',',':'))
            out.flush()
            os.fsync(out.fileno())
        read_index(temp)
        os.replace(temp,path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()
    return status(path)

def https(url):
    if any(ord(c)<33 or ord(c)==127 or c=='\\' for c in url):
        raise ValueError('malformed public URL')
    x=urlsplit(url)
    if x.scheme!='https' or x.username is not None or x.password is not None or x.port not in (443,None) or not host(x.hostname):
        raise ValueError('a public HTTPS publisher URL is required')
    if x.query or x.fragment:
        raise ValueError('omit private or ambiguous parameters and fragments')
    return x

class Links(HTMLParser):
    def __init__(self, base):
        super().__init__()
        self.base=base
        self.links=[]
        self.site=https(base).hostname
    def handle_starttag(self,tag,attrs):
        if tag!='link' or len(self.links)>=30:
            return
        attrs=dict(attrs)
        rel=set((attrs.get('rel') or '').lower().split())
        types=rel & {'canonical','amphtml','alternate'}
        if not types or not attrs.get('href') or (attrs.get('type') or '').lower() not in ('','text/html','application/pdf','application/xhtml+xml'):
            return
        try:
            x=https(urljoin(self.base,attrs['href']))
        except ValueError:
            return
        if x.hostname.removeprefix('www.')!=self.site.removeprefix('www.'):
            return
        link=urlunsplit(x)
        if link!=self.base and link not in [r['url'] for r in self.links]:
            self.links.append(dict(relation=sorted(types)[0],url=link))

def inspect(url, html, path=DEFAULT):
    if len(html)>5_000_000:
        raise ValueError('saved page is too large')
    p=Links(url)
    p.feed(html.decode('utf-8',errors='replace'))
    p.close()
    s=status(path)
    matched=None
    if 'publishers' in s:
        matched=any(p.site==h or p.site.endswith('.'+h) for h in read_index(path)['publishers'])
    order=['alternate','amphtml','canonical'] if matched else ['canonical','alternate','amphtml']
    return dict(index=s['state'],publisher_listed=matched,
                suggested_check='alternate copies, then the publisher record' if matched else 'publisher record, then alternate copies',
                candidates=sorted(p.links,key=lambda item:order.index(item['relation'])),
                evidence='links_only_unverified',network_requests=0)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    cmds=parser.add_subparsers(dest='operation',required=True)
    cmds.add_parser('status',help='check local index, no network')
    cmds.add_parser('update',help='refresh the public domain index from GitFlic')
    check=cmds.add_parser('inspect',help='list unverified publisher links from a saved public page')
    check.add_argument('--url',required=True)
    check.add_argument('--html',required=True,type=Path)
    args=parser.parse_args()
    try:
        if args.operation=='inspect':
            if not args.html.is_file():
                raise ValueError()
            with args.html.open('rb') as src:
                result=inspect(args.url,src.read(5_000_001))
        else:
            result=update() if args.operation=='update' else status()
    except (ValueError,OSError,TypeError,KeyError,RecursionError):
        print(json.dumps({'operation':args.operation,'state':'failed','advice':'Check access and input. No new index was accepted.'}))
        return 2
    print(json.dumps(result,ensure_ascii=True))
    return 0 if result.get('state')!='unusable' else 1

if __name__=='__main__':
    raise SystemExit(main())
