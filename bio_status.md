# Time-machine run 52619625662 attempt 1: bio-count    memory
finished 2026-12-29 21:49 UTC, code fc77a97
```
2.1.353 (Claude Code)
texts: bio_doc2_v1.md 52794da5a25f, bio_doc_v1.md 6a805b0ee5ba, bio_event_v1.md 0a9ec0d74197, bio_label_v1.md dcba9da925b5, bio_name_v1.md 47f6f8f9b6f8, tm_system_v1.txt b7d205516c99
tm-1.1.0: biotech companies at 2025-09-30 (SIC 2833-2836, 8731; the panel's floors): 201
  2833 Medicinal chemicals and botanical products      3
  2834 Pharmaceutical preparations                     144
  2835 In vitro and in vivo diagnostic substances      5
  2836 Biological products                             45
  8731 Commercial physical and biological research     4
of them in the panel's newest file (2026-11-30): 179
with a company file (the desk's pack builder): 156; without: {"business section under 800 words": 45}
files still to build (run the step again): 0
events block: companies with at least one sentence 156 of 156; median sentences 18; median words 696; at the cap of 40 sentences 0
term lists sha256 c6876aad7b2205e2 (timing 16 terms, trial 12 terms)
no return was opened by this step
```
log tail:
```
/home/runner/work/stock-screener/stock-screener/desks/packs.py:97: XMLParsedAsHTMLWarning: It looks like you're using an HTML parser to parse an XML document.

Assuming this really is an XML document, what you're doing might work, but you should know that using an XML parser will be more reliable. To parse this document as XML, make sure you have the Python package 'lxml' installed, and pass the keyword argument `features="xml"` into the BeautifulSoup cons

If you want or need to use an HTML parser on this document, you can make this warning go away by filtering it. To do that, run this code before calling the BeautifulSoup constructor:

    from bs4 import XMLParsedAsHTMLWarning
    import warnings

    warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

  soup = BeautifulSoup(h, "lxml")
texts: bio_doc2_v1.md 52794da5a25f, bio_doc_v1.md 6a805b0ee5ba, bio_event_v1.md 0a9ec0d74197, bio_label_v1.md dcba9da925b5, bio_name_v1.md 47f6f8f9b6f8, tm_system_v1.txt b7d205516c99
tm-1.1.0: biotech companies at 2025-09-30 (SIC 2833-2836, 8731; the panel's floors): 201
  2833 Medicinal chemicals and botanical products      3
  2834 Pharmaceutical preparations                     144
  2835 In vitro and in vivo diagnostic substances      5
  2836 Biological products                             45
  8731 Commercial physical and biological research     4
of them in the panel's newest file (2026-11-30): 179
with a company file (the desk's pack builder): 156; without: {"business section under 800 words": 45}
files still to build (run the step again): 0
events block: companies with at least one sentence 156 of 156; median sentences 18; median words 696; at the cap of 40 sentences 0
term lists sha256 c6876aad7b2205e2 (timing 16 terms, trial 12 terms)
no return was opened by this step
```
