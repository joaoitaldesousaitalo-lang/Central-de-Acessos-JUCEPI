"""Validação comum do catálogo e preferências recebidos pela API."""
import re
from urllib.parse import urlsplit


def text(value,limit,required=True):
    if not isinstance(value,str) or len(value)>limit or (required and not value.strip()):
        raise ValueError()
    if any(ord(c)<32 and c not in '\r\n\t' for c in value):
        raise ValueError()
    value.encode('utf-8')
    return value


def address(value):
    text(value,8000)
    parsed=urlsplit(value)
    if (parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username is not None
            or parsed.password is not None or '\\' in value or any(c.isspace() for c in value)):
        raise ValueError()
    _=parsed.port


def catalog(obj):
    groups=obj['groups']
    unique={'todos','favoritos','★ favoritos'}
    if not groups:
        raise ValueError()
    for group in groups:
        key=text(group,35).strip().lower()
        if key in unique:
            raise ValueError()
        unique.add(key)
    urls=set()
    for row in obj['rows']:
        if not isinstance(row,list) or len(row)!=5:
            raise ValueError()
        name,desc,category,url,icon=row
        text(name,65)
        text(desc,150,False)
        address(url)
        if url in urls or type(category)!=int or not 1<=category<=len(groups):
            raise ValueError()
        if not re.fullmatch(r'[Mm][MmZzLlHhVvCcSsQqTtAa0-9., +\-]{1,500}',text(icon,501)):
            raise ValueError()
        urls.add(url)


def preferences(data):
    if not isinstance(data,dict) or set(data)-{'clicks','stars','dark'} or type(data.get('dark',False))!=bool:
        raise ValueError()
    clicks=data.get('clicks',[])
    stars=data.get('stars',[])
    if not isinstance(clicks,list) or len(clicks)>100 or not isinstance(stars,list):
        raise ValueError()
    for url in stars:
        address(url)
    if len(stars)!=len(set(stars)):
        raise ValueError()
    for click in clicks:
        if not isinstance(click,dict) or set(click)!={'title','at'}:
            raise ValueError()
        text(click['title'],65)
        if type(click['at'])!=int or not 0<=click['at']<=253402300799999:
            raise ValueError()
