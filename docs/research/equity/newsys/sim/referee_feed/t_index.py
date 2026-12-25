# referee's check: what does the EDGAR reader make of a status-200 index answer that is valid JSON but no folder listing?
import sys, json
sys.path.insert(0, "/tmp/feed131_build/repo")
from desks import sec13f as S
class Net:
    def __init__(self, body): self.body = body
    def get(self, url): return self.body if url.endswith("index.json") else None
cases = {
 "object without directory": b'{"message": "try later"}',
 "empty object": b'{}',
 "directory without items": b'{"directory": {"name": "x"}}',
 "empty item list": b'{"directory": {"item": []}}',
 "listing with cover page only": b'{"directory": {"item": [{"name": "primary_doc.xml"}]}}',
 "listing with no xml": b'{"directory": {"item": [{"name": "a.txt"}]}}',
 "a list": b'[1, 2]',
 "html": b'<html>busy</html>',
 "null": b'null',
 "a text": b'"busy"',
}
for k, b in cases.items():
    st = S._read(Net(b), 1, "0000000001-26-000001", "2026-12-15")
    out = st if isinstance(st, str) else ("NO-TABLE RECORD (stored at once, no reason word)" if st.get("unreadable") else "filing")
    print("%-32s -> %s" % (k, out))
