"""python -m gm_site [--preview] [--out DIR]

Builds macro_book_site/ from gm/site_data/series.csv and gm/site_data/strategies.json, encrypted with the password in
the environment variable MACRO_BOOK_PASSWORD. Without it nothing is written ("MACRO_BOOK_PASSWORD not set - nothing
published", exit 0), unless --preview is given: then the data is written UNENCRYPTED for a local look only."""
import os
import sys

from gm_site import build as B
from gm_site import paper as P
from gm_site import views as VW


def main(argv):
    preview = "--preview" in argv
    out = B.OUT
    if "--out" in argv:
        out = os.path.abspath(argv[argv.index("--out") + 1])
    pw = os.environ.get("MACRO_BOOK_PASSWORD", "")
    if not os.path.exists(B.SERIES):
        print("gm/site_data/series.csv not found (run the PC job gm_site_export_v1, then "
              "tools/bbgq/site_series_from_report.py) - nothing published")
        return 0
    try:
        B.build(pw, out_dir=out, preview=preview)
    except B.RefuseUnencrypted:
        print("MACRO_BOOK_PASSWORD not set - nothing published")
        return 0
    except B.SeriesError as e:
        print("REFUSED: %s - nothing published" % e)
        return 1
    except P.PaperError as e:
        print("REFUSED (the paper's text does not match the data): %s - nothing published" % e)
        return 1
    except VW.ViewsError as e:
        print("REFUSED (the views page's text does not match the data): %s - nothing published" % e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
