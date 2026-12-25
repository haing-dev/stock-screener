# referee's check: a status-200 page in place of the cover page or of the table file
import sys
sys.path.insert(0, "/tmp/feed131_build/repo")
from desks import sec13f as S
IDX = b'{"directory": {"item": [{"name": "primary_doc.xml"}, {"name": "infotable.xml"}]}}'
PAGE = b"<html><body>Request Rate Threshold Exceeded</body></html>"
BAD = b"<html><body>busy<br></body></html>"
class Net:
    def __init__(self, cover, table): self.c, self.t = cover, table
    def get(self, url):
        return IDX if url.endswith("index.json") else self.c if url.endswith("primary_doc.xml") else self.t
def show(k, st):
    print("%-58s -> %s" % (k, st if isinstance(st, str) else ("NO-TABLE RECORD, stored at once" if st.get("unreadable") else "filing: %r" % (st["subs"],))))
show("cover = well-formed page, table = well-formed page", S._read(Net(PAGE, PAGE), 1, "0000000001-26-000001", "2026-12-15"))
show("cover = page that is not XML, table = anything", S._read(Net(BAD, PAGE), 1, "0000000001-26-000001", "2026-12-15"))
show("cover = well-formed page, table = page that is not XML", S._read(Net(PAGE, BAD), 1, "0000000001-26-000001", "2026-12-15"))
