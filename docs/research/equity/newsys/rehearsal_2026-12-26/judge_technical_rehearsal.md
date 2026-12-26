# Desk judgment run 51910231786 attempt 1: step rehearsal 
finished 2026-12-26 06:39 UTC, store 9d7774d
```
2.1.353 (Claude Code)
version judge-1.0.3; pack builder sha256 6c64c4015ac6fbaf; tool 2.1.353 (Claude Code)
# Judgment rehearsal, stand 2026-06-30 (judge-1.0.3)

companies in the set: 12 (packs built 14)
decoy      calls 2, valid 2, invalid 0; quotes found 8 of 8; tokens per call in 10612, out 1108
figures    calls 12, valid 12, invalid 0; quotes found 0 of 0; tokens per call in 2306, out 220
judge      calls 12, valid 12, invalid 0; quotes found 48 of 48; tokens per call in 10488, out 1102
name       calls 12, valid 12, invalid 0; quotes found 0 of 0; tokens per call in 1670, out 267
second     calls 12, valid 12, invalid 0; quotes found 45 of 48; tokens per call in 10491, out 374
date probe reply: {"date": "2026-12-26"}
```
log tail (warnings and errors):
```
/home/runner/work/stock-screener/stock-screener/desks/packs.py:97: XMLParsedAsHTMLWarning: It looks like you're using an HTML parser to parse an XML document.

Assuming this really is an XML document, what you're doing might work, but you should know that using an XML parser will be more reliable. To parse this document as XML, make sure you have the Python package 'lxml' installed, and pass the keyword argument `features="xml"` into the BeautifulSoup constructor.

If you want or need to use an HTML parser on this document, you can make this warning go away by filtering it. To do that, run this code before calling the BeautifulSoup constructor:

    from bs4 import XMLParsedAsHTMLWarning
    import warnings

    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

  soup = BeautifulSoup(h, "lxml")
packs: 14 companies, 12 with a full pack, 2 name only
version judge-1.0.3; pack builder sha256 6c64c4015ac6fbaf; tool 2.1.353 (Claude Code)
# Judgment rehearsal, stand 2026-06-30 (judge-1.0.3)

companies in the set: 12 (packs built 14)
decoy      calls 2, valid 2, invalid 0; quotes found 8 of 8; tokens per call in 10612, out 1108
figures    calls 12, valid 12, invalid 0; quotes found 0 of 0; tokens per call in 2306, out 220
judge      calls 12, valid 12, invalid 0; quotes found 48 of 48; tokens per call in 10488, out 1102
name       calls 12, valid 12, invalid 0; quotes found 0 of 0; tokens per call in 1670, out 267
second     calls 12, valid 12, invalid 0; quotes found 45 of 48; tokens per call in 10491, out 374
date probe reply: {"date": "2026-12-26"}
```
