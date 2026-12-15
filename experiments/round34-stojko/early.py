"""Persistence of printed consonant differences; same site, not independent attestation."""
from consonants import *
u="https://web.archive.org/web/20050118143009/http://home.att.net/~oko/voynich/v-intro.htm"
def audit():
    p=DATA/"early2005.html"
    assert sha(p)=="b61eac0e2dec01e16e8c3fcd7e1445bf85a24d0df5ff83885283746d849543fb"
    raw=p.read_bytes().decode('cp1251')
    ol=re.findall(r'<ol\b[^>]*>(.*?)</ol>',raw,re.I|re.S)
    assert len(ol)==6
    early=[[' '.join(html.unescape(re.sub('<[^>]*>',' ',part)).split()) for part in re.split(r'<li\b[^>]*>',body,flags=re.I)[1:]] for body in ol[1:3]]
    assert early==read()
    return dict(url=u,sha256=sha(p),text_equal_2005_2008=True,normalized_utf8_record_hashes=[[hashlib.sha256(s.encode()).hexdigest()for s in seq]for seq in early])
if __name__=='__main__': print(json.dumps(audit(),indent=2))
