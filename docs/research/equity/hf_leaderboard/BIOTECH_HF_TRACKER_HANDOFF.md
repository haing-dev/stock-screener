# Biotech hedge fund tracker: handoff and coding guide (2026-12-02)

For a new chat that will rebuild the hedge fund leaderboard (`eq_hf`, built 2026-11-19) for top-performing
**biotech** funds only. Everything needed is in this file; the repo paths are given so you can read the originals.

---

## 0. Read first (new chat)
1. Attach and clone `haing-dev/stock-screener` (branch `main`); read `CLAUDE.md` and
   `tools/wrdsq/GUIDE_FOR_NEW_CHATS.md`.
2. Read the originals: `tools/equity/wrds/eq_hf.py` (also Appendix A), `tests/eq_hf_smoke.py` (Appendix B),
   `docs/research/equity/HF_LEADERBOARD_REGISTRATION.md`, `docs/research/equity/hf_leaderboard/LEADERBOARD_2026-11-19.md`.
3. Hard rules (never break):
   - **WRDS: no data rows back into the chat.** Jobs print only metadata and results (per-fund statistics, counts,
     rankings). No `.head()`, no per-stock or per-month series. Never ask for or handle the WRDS password.
   - Secrets (SEC user agent, API keys) live only in GitHub secrets and the user's `local_settings.json`. Never ask
     the user to paste a key.
   - No computer use on the user's PC (revoked 2026-11-21). The device bridge (file read/write) is fine. The
     built-in browser is fine for public web pages.
   - The user does not code: no terminal steps for her unless unavoidable (then one PowerShell line).
   - Files for the user go to a dedicated subfolder of `G:\My Drive\Screener project`.
   - Every result report ends with a short summary in plain terms. Be concise.

---

## 1. What exists (the generalist tool)
| Piece | Path | Role |
|---|---|---|
| WRDS module | `tools/equity/wrds/eq_hf.py` (eq_hf 1.1.0, code sha256 `0f78ced5...`) | `pull()` = SQL per quarter-end on WRDS; `report()` = ranked table + validation |
| Jobs | `tools/wrdsq/jobs/eq_hf_pull_v1.json`, `eq_hf_v2.json` (Appendix C) | pull (resumable), report in 3 parts |
| Smoke test | `tests/eq_hf_smoke.py` | invented data + website chaining check; prints `EQ_HF SMOKE PASSED` |
| Registration | `docs/research/equity/HF_LEADERBOARD_REGISTRATION.md` | method, universe, validation bar, written BEFORE the run |
| Seal entry | `tools/equity/seal_exempt.json` entry `hf_leaderboard` | allows the job to read US 2021-25 13F/CRSP (Appendix C) |
| Seal log | `docs/research/equity/SEAL_LOG.md` (2026-11-19 lines) | one line per opening/run |
| Results | `docs/research/equity/hf_leaderboard/` | `eq_hf_*_report.txt`, `LEADERBOARD_2026-11-19.md`, `top50_hf_5y_2021-2025.csv`, `hedgefollow_quarters.csv`, `hedgefollow_q3_2026_activity.txt`, `hf_leaderboard.html` (published page) |
| Project doc | `claude/hf_leaderboard_2026-11-19.md` | same table for other chats |

Result of the first run (for scale): 10,864 13F filers; 3,722 with a 13F at all 21 quarter-ends; 1,638 of those
>= $1bn (US 1,417, Europe 106, other 115). Pull 3,153 s (21 quarter SQLs, 126-187 s each); report a few minutes.
Biotech names already visible there: Commodore #14 (23.1%/yr), Armistice #46 (18.1%/yr), Fairmount rank 306,
Caligan "not in the universe" (fails a filter: value or history).

---

## 2. The method, exactly (copy it unchanged)
It reproduces hedgefollow.com's fund performance numbers on WRDS.

1. **Holdings.** `tfn.s34` (Thomson 13F), first versions only (`fdate = rdate`), quarter-ends 2020-12 .. 2025-12
   (21). Value of a holding = 13F shares x CRSP month-end price at the quarter-end. Holdings matched to CRSP by
   8-digit CUSIP valid at the quarter-end (`crsp.stocknames_v2`); unmatched holdings drop out (the matched share is
   printed).
2. **Top 20.** Each quarter-end, the filer's 20 largest CRSP-matched holdings by value (ETFs included, options are
   not in s34).
3. **Weights = START version (what the website uses).** Weights at the end of quarter q-1; return earned over
   quarter q. (The website was first assumed to use end-of-quarter weights; the validation proved START: Atreides
   8/9 and Duquesne 7/9 quarters match exactly. Rank on START.)
4. **Return of a holding** = CRSP monthly PRICE return `mthretx` compounded over the 3 months (no dividends; the
   website shows price returns). In a delisting month `mthret` (with the delisting return) via
   `coalesce(mthretx, mthret)`. Each monthly factor floored at 1e-9 inside `ln()`.
5. **Fund quarter return:** MW (manager-weighted) = sum(value x return) / sum(value) over the top 20 with a return;
   EW = simple mean of the 20 returns.
6. **Chaining:** 5y = product of 20 quarters (Q1 2021-Q4 2025) minus 1; 3y = last 12 quarters (Q1 2023-Q4 2025).
   Annualised = (1 + cum)^(1/years) - 1. Check: Gendell's 12 published MW quarters chain to +476.52% = 79.31%/yr,
   exactly the website (in the smoke test).
7. **Universe:** 13F at all 21 quarter-ends with >= 5 CRSP holdings each; 13F value >= $1bn at 2025-12; country in
   `tfn.s34names` = US or UK/Europe (`EUROPE` set in the code). Ranked on 5y START MW annualised.
8. **By hand after WRDS:** from the top 100, remove filers that are not hedge funds or family offices (banks,
   insurers, pensions, endowments, broker-dealers, wealth managers, index/ETF sponsors), listing each removal. Check
   country tags by name: WRDS tags some foreign funds US (FengHe = Singapore, Keywise = Hong Kong, L1 Capital =
   Australia were removed).
9. **Window:** CRSP monthly ends 2025-12 and the WRDS 13F at 2026-03, so returns run 2021-2025 while the website's
   3y runs to the latest 13F quarter.
10. **Not from WRDS:** latest-quarter holdings and activity (top 5 holdings, new / added / trimmed / sold out) are
   read from the public HedgeFollow fund pages (section 5). Nothing stock-level comes from WRDS.
11. **Validation bar:** for named funds, our START MW and EW quarter returns vs the website's, Q4 2023-Q4 2025
   (9 quarters). Pass = median absolute difference < 1 percentage point; gaps explained case by case. Result of the
   first run: 46 of 54 figures within 0.1 pt (Gendell, Atreides, Duquesne); the 8 gaps were single quarters.

Limits to state in every output: the 13F is filed up to 45 days after the quarter, so the return is not investable;
no shorts, cash, options or intra-quarter trading; descriptive only, never evidence for a strategy.

---

## 3. Infrastructure (already running; do not rebuild)
- **PC runner:** Windows scheduled task, every 10 min (`tools/wrdsq/runner/wrds_watch.ps1`). Stock-screener jobs use
  `C:\Users\admin\Documents\Screenerdata\runner\` with `jobs\`, `lib\`, `results\`. Runner health:
  `C:\Users\admin\Documents\WRDS results\runner_status.txt` (`idle, last check <time>` within ~15 min = alive) and
  `runner_log.txt`. The runner copies `lib\*.py` to WRDS Cloud `~/wrdsq/lib`, runs the job with
  `~/wrdsq/wrdsq.py`, writes `results\<job>.txt` (and `<job>.progress.txt`).
- **Python step helpers on WRDS:** `sql(q)` -> DataFrame, `save(name, df)` (stored as `DATA/<name>.csv.gz`),
  `load(name)`, `out(...)` (report line), `DATA` (data folder), `db`. Output is cut at **60,000 characters per
  step**: split long reports into parts.
- **Deploy pattern (device bridge):**
  1. Write the module in the repo; run its smoke test.
  2. Copy it to `/mnt/user-data/outputs/`, `SendUserFile` (display `attach`) -> `file_uuid`.
  3. `device_commit_files` to `C:\Users\admin\Documents\Screenerdata\runner\lib\eq_bhf.py` (force if replacing).
  4. **Read it back** (`device_stage_files`) and compare byte for byte with the repo copy (a stale copy once ran).
  5. Only then commit the job JSON to `...\runner\jobs\<job>.json` the same way.
  6. `send_later` a check after ~20 min (pull ~60 min); read `results\<job>.txt`.
  7. Commit module, jobs, reports to the repo.
- **Seal (required: these 13F/CRSP years are sealed for the equity pod shop).** Before the first run:
  1. Registration doc (section 6.9 template), committed.
  2. `tools/equity/seal_exempt.json`: new entry (Appendix C shows the eq_hf entry to copy) with the module's
     `code_sha256` = `python3 -c "import sys; sys.path.insert(0,'tools/equity'); import seal_check; print(seal_check.code_hash(open('tools/equity/wrds/eq_bhf.py').read()))"`.
  3. `docs/research/equity/SEAL_LOG.md`: one line (date, job, code hash, data read, purpose).
  4. `python3 tools/equity/seal_check.py tools/wrdsq/jobs/eq_bhf_pull_v1.json tools/wrdsq/jobs/eq_bhf_v1.json` must
     print PASS for each.
  Seal-check rules that bite: every python step is exactly `import eq_bhf\neq_bhf.<function>(<registered args>)`;
  the job name matches the registered pattern; **the module may not import another lib module** (copy helpers from
  eq_hf, don't `import eq_hf`); no lib file named like a stdlib module. Any code change = new hash, update the entry
  (keep `code_history`), log it.

---

## 4. Code walkthrough of eq_hf.py (Appendix A has the full text)
- **Constants:** `QENDS` (21 quarter-ends 2020-12..2025-12), `LAST13F = "2026-03-31"`, `SPY_PERMNO = 84398`,
  `EUROPE`, `US`, `MIN_VAL = 1e9`, `MIN_POS = 5`, `TOP = 20`, `VALID` (name patterns for validation).
- **`_qret(months)`:** SQL for each permno's compounded return over a list of yyyymm months.
- **`Q_SQL`** (one per quarter-end `d`), CTEs:
  `h` 13F holdings per filer and CUSIP (first versions) -> `tot` count and 13F value per filer -> `n` CRSP
  CUSIP-permno names with valid dates -> `k` holdings matched to one permno valid at `d` -> `p` CRSP price at the
  quarter-end month -> `kv` value per filer and permno -> `cnt` matched count and value -> `r`/`t` rank, keep top 20
  -> `e` return over the quarter ending at `d`, `x` return over the NEXT quarter -> output per filer:
  `nall, vall, ncrsp, vcrsp, n20, v20, mw_end, ew_end, n_end, mw_next, ew_next, n_next`.
  `mw_next`/`ew_next` at quarter-end q are the START returns for quarter q+1.
- **`pull(sql, save, out, data, budget)`:** resumable. Each data set is skipped if `DATA/<name>.csv.gz` exists;
  saved as `<name>_part` then renamed (no half files); stops starting new SQLs after `budget` seconds and prints
  `N data sets left`; re-run the pull job under a new name (`_v1b`, `_v1c`) until it prints `ALL PULLS COMPLETE`.
  Data sets: `eq_hf_names` (s34names), `eq_hf_spy`, `eq_hf_spyname`, `eq_hf_last` (13F value at 2026-03),
  `eq_hf_q_YYYYMM` x 21.
- **`report(load, out, part, parts)`:** `_table` (latest name per filer, stacked quarters), `_stats` (requires all
  21 quarter-ends and >= 5 CRSP holdings; START = `mw_next` of the previous quarter-end; end-weight version kept as
  reference), universe and rank. Part 1: universe counts, left-out regions, SPY, matched share, validation block
  (HF MW/EW, ST MW/EW for 9 quarters per `VALID` name). Parts 2-3: ranks 1-125 and 126-250 with columns
  `rank hfR mgrno name ctry val25 val26 n25 top20 | 5y MW cum ann | 5y EW | 3y MW | 3y EW | Q4'25 MW | 5y endW MW ann`.

---

## 5. After WRDS (by hand, in the chat)
1. **Clean the list:** remove non-hedge funds by name with a reason column; check foreign funds tagged US.
2. **Latest activity from HedgeFollow** (public pages; use the built-in browser `get_page_text`, or WebFetch if it
   renders). Fund page URL = `https://hedgefollow.com/funds/<slug>`, slug = the fund or manager name with `+` for
   spaces (e.g. `Jeffrey+Gendell`, `Peconic+Partners`; confirm with the site's search). One line per fund in
   `hedgefollow_<quarter>_activity.txt`, format used before:
   `slug || manager || $AUM holdings last-quarter-return + 3y cum ann/yr top20-weight || TOP t1 w% chg ... (5) || N/A/T/S new/added/trimmed/sold counts || NEW (5) || ADD (5) || TRIM (5) || SOLD (5)`.
3. **Validation:** read the quarterly performance of 2-3 funds from their HedgeFollow pages (Q4 2023-Q4 2025) into
   `hedgefollow_quarters.csv` (`fund,metric,2023-12,...,2025-12`, metric MW/EW); compare with the report's ST MW/EW.
4. **Outputs** (same as before):
   - CSV, columns: `n,fund,manager,mgrno,wrds_rank,style,val25,mw5c,mw5a,ew5a,mw3a,ew3a,q4_25,site_aum,site_hold,site_q3_26,site_3y,site_top20w,top5,counts,new,added,trimmed,sold,transcripts`
     (add the biotech columns of 6.6).
   - Markdown leaderboard (method line, validation line, left-out list, table).
   - HTML page: copy `hf_leaderboard.html`; the data is one `const D=[...]` array of the CSV rows (strings), the
     page sorts/filters and expands an activity row per fund; light/dark tokens already in place. Change the title,
     the header text and the columns. Publish with the Artifact tool (load the artifact-design skill first).
   - Project doc (Projects tool) for other chats.
5. **Transcripts column:** search the transcript library (research branch / `Processed Transcripts`) for each
   fund/manager; `NEED` if none.

---

## 6. Biotech version: what to change
Build a NEW module `tools/equity/wrds/eq_bhf.py` (copy eq_hf.py, prefix `eq_bhf_`, version `eq_bhf 1.0.0`). Keep
every method rule of section 2 except the changes below. Register before running.

### 6.1 Biotech fund rule (register the numbers before the run)
- Biotech holding = CRSP SIC code (`siccd` at the quarter-end month) in **2833, 2834, 2835, 2836, 8731**
  (medicinal chemicals, pharmaceutical preparations, diagnostics, biologicals, commercial biological research).
- Biotech share of a filer at a quarter-end = biotech value / all CRSP-matched value (all holdings, not just top 20).
- **Biotech fund = median biotech share over the window's quarter-ends >= 50%.** Print counts at 40% / 50% / 60% as
  sensitivity (counts only; the rule stays 50%).
- Also print the share at 2025-12 and the top-20 biotech share (information, not a filter).
- First job step (metadata only): `{"do": "describe", "table": "crsp.msf_v2"}` to confirm `siccd` exists in
  `msf_v2` (it does in `dsf_v2`, used by the triage adapter). If not, take `siccd` from
  `crsp.stksecurityinfohist` valid at the date.

### 6.2 Size floor
Biotech funds are smaller. Default: **13F value >= $500m at 2025-12**; print the >= $1bn flag per fund and the
count between $250m and $500m. (Register the floor; don't change it after seeing the list.)

### 6.3 Two windows (many biotech funds started after 2020)
- 5-year table: as eq_hf (21 quarter-ends 2020-12..2025-12 present, >= 5 CRSP holdings each).
- 3-year table: 13 quarter-ends 2022-12..2025-12 present (>= 5 each); START returns Q1 2023-Q4 2025; biotech median
  over those 13. Funds in both tables are marked.

### 6.4 Benchmarks
SPY, **XBI** (SPDR S&P Biotech) and **IBB** (iShares Biotechnology), price return, same quarters. Find permnos in
SQL, never hard-code from memory:
```sql
select m.permno, s.ticker, m.yyyymm, m.mthretx, m.mthret from crsp.msf_v2 m
join (select distinct permno, ticker from crsp.stksecurityinfohist
      where ticker in ('SPY','XBI','IBB') and securitytype = 'FUND' and secinfoenddt >= '2020-10-01') s
  on s.permno = m.permno
where m.yyyymm between 202010 and 202512
```
Report prints permno, ticker and month count per ETF (must be one permno each with 63 months), then 5y/3y cum and
annualised and the 9 validation quarters. Table column "5y MW vs XBI" = fund annualised minus XBI annualised.

### 6.5 SQL change (Q_SQL; everything else unchanged)
```sql
p as (select permno, abs(mthprc)::float8 as px, siccd from crsp.msf_v2
      where yyyymm = %(ym)d and mthprc is not null and mthprc <> 0),
kv as (select k.mgrno, k.permno, sum(k.sh * p.px) as v,
              max(case when p.siccd in (%(bio)s) then 1 else 0 end) as bio
       from k join p on p.permno = k.permno group by k.mgrno, k.permno),
cnt as (select mgrno, count(*) as ncrsp, sum(v) as vcrsp, sum(v * bio) as vbio from kv group by mgrno),
r as (select mgrno, permno, v, bio, row_number() over (partition by mgrno order by v desc, permno) as rk from kv),
t as (select mgrno, permno, v, bio from r where rk <= %(top)d),
-- in the final select add:
max(cnt.vbio) as vbio, sum(t.v * t.bio) as v20bio,
```
with `"bio": "2833,2834,2835,2836,8731"` in the format dict. Data sets: `eq_bhf_names`, `eq_bhf_etf`,
`eq_bhf_last`, `eq_bhf_q_YYYYMM` x 21. Expect ~60 min; budget 7800 s; resumable as before. (The old `eq_hf_q_*`
sets lack the SIC field, so they can't be reused. Leave the old `eq_hf_*` and the triage `bio_*` data sets alone.)

### 6.6 Report change (3 parts, each under 60,000 characters)
- `_stats(q, window)`: one function for both windows; adds `bio_med` (median vbio/vcrsp over the window), `bio25`,
  `top20bio` (v20bio/v20 at 2025-12).
- **Part 1:** filers with full history (5y, 3y); counts after each filter (history, value floor, region, biotech
  share at 40/50/60%); benchmarks; matched share; **seed-list check** (6.7); validation block for `VALID` funds.
- **Part 2:** 5y table, all biotech funds ranked on 5y START MW annualised:
  `rank hfR mgrno name ctry val25 val26 n25 top20 bio_med bio25 | 5y MW cum ann | 5y EW | 3y MW | 3y EW | Q4'25 | 5y MW vs XBI`.
- **Part 3:** 3y table (same columns, 3y vs XBI), mark `5y` for funds also in part 2.
- Update `tests/eq_bhf_smoke.py` (copy of the eq_hf test): invented `vbio` so that one fund passes and one fails the
  biotech rule, one fund with only 13 quarter-ends (3y table only), the ETF rows, and keep the Gendell chain check.

### 6.7 Seed list (checks the filter; never used to select)
Print for each pattern: matched filers, country, 13F value 2025-12, biotech median, history 5y/3y yes/no, in the
universe yes/no and the failing filter. Patterns (upper case, substring of `mgrname`): `BAKER BROS`, `RA CAPITAL`,
`PERCEPTIVE`, `ECOR1`, `DEERFIELD`, `ORBIMED`, `REDMILE`, `BOXER CAPITAL`, `CORMORANT`, `ROCK SPRINGS`,
`BIOTECHNOLOGY VALUE`, `AVORO`, `COMMODORE`, `FAIRMOUNT`, `CALIGAN`, `RTW`, `TANG CAPITAL`, `VIVO CAPITAL`,
`CASDIN`, `GREAT POINT`, `OPALEYE`, `SPHERA`, `VESTAL POINT`, `SOLEUS`, `OCTAGON`, `LOGOS`, `PARADIGM BIOCAPITAL`,
`SUVRETTA`, `ARMISTICE`, `FORESITE`, `FRAZIER`, `VENROCK`. Report how many of the seed funds that pass history and
size are caught by the 50% rule; explain each miss (usually medtech or services holdings). Do not add funds by hand.
`VALID` for the validation block: `COMMODORE`, `BAKER BROS`, `RA CAPITAL`, `FAIRMOUNT`, `RTW`.

### 6.8 After WRDS (biotech specifics)
- Remove by name: ETF/index sponsors (biotech ETFs pass the 50% rule), mutual-fund-only advisers, banks,
  pharma companies' and corporate strategic holders (e.g. Novo Holdings), with a reason column. Pure venture firms
  whose 13F is mostly post-IPO stakes of their own deals: keep them out of the main table and list them separately.
- Validation on HedgeFollow: Commodore plus 2 others in the table.
- HedgeFollow activity for the top 25 of each table.
- Optional, only if the user wants more than the latest quarter: quarter-by-quarter holdings changes for the final
  funds from the SEC's public Form 13F data sets (public data, so stock-level is allowed). sec.gov is usually blocked
  from the cloud sandbox: do it in a GitHub Actions workflow with the `SEC_USER_AGENT` secret (pattern:
  `.github/workflows/congress.yml`; 13F reader: `triage/owners.py` `read_13f` / `update_13f`).
- Outputs in `docs/research/equity/biotech_hf/`: `BIOTECH_HF_LEADERBOARD_<date>.md`, `top_biotech_hf_5y.csv`,
  `top_biotech_hf_3y.csv`, `hedgefollow_quarters.csv`, `hedgefollow_<q>_activity.txt`, `biotech_hf_leaderboard.html`,
  `eq_bhf_*_report.txt`; copies for the user in `G:\My Drive\Screener project\<new subfolder>`; project doc
  `claude/biotech_hf_leaderboard_<date>.md`; one line in `CLAUDE.md` (equity section).

### 6.9 Registration doc (write BEFORE the pull): `docs/research/equity/BIOTECH_HF_LEADERBOARD_REGISTRATION.md`
Sections: request (user, date, purpose: descriptive ranking, not strategy evidence); method = eq_hf START method
(section 2, unchanged); biotech rule (6.1: SIC list, share definition, 50% median, sensitivity printed); size floor
(6.2); windows (6.3); benchmarks (6.4); universe and regions; validation funds and bar (median abs diff < 1 pt);
removals by name (6.8); seed-list check (6.7); outputs; job names `eq_bhf_pull_v1` / `eq_bhf_v1`; module hash;
seal note (descriptive job reading US 2021-25 13F/CRSP, logged in SEAL_LOG). After the run, any change goes in a
dated "Correction" section (as in the eq_hf registration), never by editing the original text.

Seal entry (copy of Appendix C with): `registered_job: "biotech_hf_leaderboard"`, `module: "eq_bhf"`, patterns
`eq_bhf_pull_v\d+[a-z]?` (`pull`: `sql, save, out, DATA, budget=\d+`) and `eq_bhf_v\d+[a-z]?` (`report`:
`load, out, [1-9], [1-9]`), registration path, output description.

---

## 7. Checklist (in order)
1. Clone repo, read CLAUDE.md, the runner guide and this file.
2. Metadata job `bhf_meta_v1` (name without `eq_`, `"head_ok": true`, steps `describe crsp.msf_v2` and
   `describe crsp.stksecurityinfohist`). Confirm `siccd`.
3. Write `eq_bhf.py` + `tests/eq_bhf_smoke.py`; smoke test passes; `python3 tests/run_tests.py` still ALL PASSED.
4. Registration doc, seal_exempt entry (hash), SEAL_LOG line, job JSONs; `seal_check.py` PASS; commit and push.
5. Check runner alive; deploy module (write, read back, compare), then the pull job; `send_later` 60-70 min.
6. Re-queue the pull as `_v1b`... until `ALL PULLS COMPLETE`; then queue `eq_bhf_v1` (report).
7. Read the report: validation (pass bar), seed-list check, ETF permnos, counts.
8. Clean the list by name; HedgeFollow activity and validation quarters; build CSV, md, HTML; publish the page.
9. Commit everything; copies to the user's G:\ subfolder; project doc; CLAUDE.md line.
10. Reply: what came out, where, plain-terms summary.

---

## 8. Lessons from the first build
- The website's weights are START (previous quarter-end), not end-of-quarter. Validate before trusting the ranking.
- WRDS country tags can be wrong; check the top of the list by name.
- Generalist lists fill with non-hedge funds; biotech lists will fill with ETF sponsors and corporate holders.
- After writing a lib file to the PC, read it back before queuing the job.
- A hung WRDS login is cleared by the runner's watchdog; just wait for the next pass.
- Print limit 60,000 characters per python step.
- Biotech-specific: many acquisitions (delisting returns matter: keep `coalesce(mthretx, mthret)`); funds hold
  50-150 names, so the top 20 can be well under 100% of the book (print `top20`); positions are traded around
  catalysts within quarters and some funds file confidential 13F positions later, so 13F returns can differ a lot
  from the funds' own returns.

---

## Plain-terms summary
This file tells a new chat how the hedge fund leaderboard was built and how to build the same thing for biotech
funds: take each fund's 20 largest US stock positions from its quarterly 13F filing, compute how those positions
did the next quarter, chain the quarters over 5 and 3 years, keep only funds that put most of their money in
biotech, rank them, check a few against HedgeFollow's published numbers, and add each fund's latest buys and sells
from HedgeFollow. The WRDS data stays on WRDS; only the per-fund results come back.

---

## Appendix A: `tools/equity/wrds/eq_hf.py` (eq_hf 1.1.0, verbatim)
```python
"""eq_hf (runs on WRDS Cloud): the hedge fund leaderboard of docs/research/equity/HF_LEADERBOARD_REGISTRATION.md,
computed the way hedgefollow.com computes its table, over 5 years (Q1 2021 - Q4 2025). Seal-exempt job (registered
in tools/equity/seal_exempt.json; the opening is logged in SEAL_LOG.md).

Prints only per-filer statistics (name, country, 13F value, holdings count, top-20 weight, chained returns) and, for
the named validation funds, their quarterly top-20 returns (to check against the website). No holding, no stock.

Job names (template steps only):
  eq_hf_pull_v1 (re-run as v1b ... until pull prints ALL PULLS COMPLETE): pull(sql, save, out, DATA, budget=N)
      one SQL aggregate per quarter-end 2020-12 .. 2025-12 (per filer: top 20 by value, value-weighted and equal
      returns of those 20 over the quarter ending there and over the next quarter), names, 13F value at 2026-03,
      SPY quarterly price return.
  eq_hf_v1: report(load, out, PART, PARTS)
"""
import math
import os
import time

import numpy as np
import pandas as pd

QENDS = ["%d-%s" % (y, d) for y in range(2020, 2026) for d in ("03-31", "06-30", "09-30", "12-31")][3:]  # 2020-12..2025-12
LAST13F = "2026-03-31"
SPY_PERMNO = 84398
EUROPE = {"UNITED KINGDOM", "IRELAND", "FRANCE", "GERMANY", "SWITZERLAND", "NETHERLANDS", "SWEDEN", "NORWAY",
          "DENMARK", "FINLAND", "ITALY", "SPAIN", "BELGIUM", "LUXEMBOURG", "AUSTRIA", "PORTUGAL", "GUERNSEY",
          "JERSEY", "ISLE OF MAN", "MONACO", "LIECHTENSTEIN", "ICELAND", "GREECE", "POLAND", "CZECH REPUBLIC",
          "GIBRALTAR", "MALTA", "CYPRUS", "ENGLAND", "SCOTLAND", "CHANNEL ISLANDS", "HUNGARY"}
US = {"UNITED STATES", "USA", "US", "UNITED STATES OF AMERICA"}
MIN_VAL = 1e9
MIN_POS = 5
TOP = 20
VALID = ["TONTINE", "GENDELL", "ATREIDES", "WHALE ROCK", "DUQUESNE", "RENAISSANCE TECH", "SLATE PATH", "SPRUCE HOUSE",
         "CAS INVESTMENT", "FAIRMOUNT FUNDS", "CALIGAN", "GREENOAKS", "HELIKON"]


def _ym(d):
    return int(d[:4]) * 100 + int(d[5:7])


def _months(d, after):
    y, m = int(d[:4]), int(d[5:7])
    out = []
    for k in ((1, 2, 3) if after else (-2, -1, 0)):
        mm = m + k
        yy = y + (mm - 1) // 12
        mm = (mm - 1) % 12 + 1
        out.append(yy * 100 + mm)
    return out


def _qret(months):
    return ("select permno, exp(sum(ln(greatest(1 + coalesce(mthretx, mthret), 1e-9)))) - 1 as ret "
            "from crsp.msf_v2 where yyyymm in (%s) and coalesce(mthretx, mthret) is not null group by permno"
            % ",".join(str(x) for x in months))


Q_SQL = """/* eqhf q %(d)s */
with h as (
  select mgrno, cusip, sum(shares)::float8 as sh, sum(shares * coalesce(prc, 0))::float8 as v13
  from tfn.s34 where fdate = rdate and rdate = '%(d)s' and shares > 0 group by mgrno, cusip),
tot as (select mgrno, count(*) as nall, sum(v13) as vall from h group by mgrno),
n as (select distinct cusip, permno, namedt, coalesce(nameenddt, date '2099-12-31') as ne
      from crsp.stocknames_v2 where cusip is not null),
k as (select distinct on (h.mgrno, h.cusip) h.mgrno, h.cusip, h.sh, n.permno
      from h join n on n.cusip = h.cusip and date '%(d)s' between n.namedt and n.ne
      order by h.mgrno, h.cusip, n.permno),
p as (select permno, abs(mthprc)::float8 as px from crsp.msf_v2
      where yyyymm = %(ym)d and mthprc is not null and mthprc <> 0),
kv as (select k.mgrno, k.permno, sum(k.sh * p.px) as v from k join p on p.permno = k.permno group by k.mgrno, k.permno),
cnt as (select mgrno, count(*) as ncrsp, sum(v) as vcrsp from kv group by mgrno),
r as (select mgrno, permno, v, row_number() over (partition by mgrno order by v desc, permno) as rk from kv),
t as (select mgrno, permno, v from r where rk <= %(top)d),
e as (%(qe)s),
x as (%(qx)s)
select t.mgrno, max(tot.nall) as nall, max(tot.vall) as vall, max(cnt.ncrsp) as ncrsp, max(cnt.vcrsp) as vcrsp,
  count(*) as n20, sum(t.v) as v20,
  sum(case when e.ret is not null then t.v * e.ret end) / nullif(sum(case when e.ret is not null then t.v end), 0) as mw_end,
  avg(e.ret) as ew_end, count(e.ret) as n_end,
  sum(case when x.ret is not null then t.v * x.ret end) / nullif(sum(case when x.ret is not null then t.v end), 0) as mw_next,
  avg(x.ret) as ew_next, count(x.ret) as n_next
from t join tot on tot.mgrno = t.mgrno join cnt on cnt.mgrno = t.mgrno
left join e on e.permno = t.permno left join x on x.permno = t.permno
group by t.mgrno"""


def _clean(e):
    s = str(e).split("[SQL")[0].strip().splitlines()
    return "%s: %s" % (type(e).__name__, (s[0] if s else "")[:200])


def pull(sql, save, out, data, budget=7200):
    t0 = time.time()
    left = 0

    def have(name):
        return bool(data) and os.path.exists(os.path.join(data, name + ".csv.gz"))

    def step(name, fn):
        nonlocal left
        if have(name):
            return
        if time.time() - t0 > budget:
            left += 1
            return
        t1 = time.time()
        try:
            df = fn()
        except Exception as e:  # noqa: BLE001
            raise RuntimeError("%s not pulled: %s" % (name, _clean(e))) from None
        if data:
            save(name + "_part", df)
            os.replace(os.path.join(data, name + "_part.csv.gz"), os.path.join(data, name + ".csv.gz"))
        else:
            save(name, df)
        out("  %-18s %8d rows %6.0f s" % (name, len(df), time.time() - t1))

    step("eq_hf_names", lambda: sql("/* eqhf names */ select mgrno, mgrname, country, rdate1, rdate2 from tfn.s34names"))
    step("eq_hf_spy", lambda: sql("/* eqhf spy */ select permno, yyyymm, mthretx, mthret from crsp.msf_v2 "
                                  "where permno = %d and yyyymm between 202010 and 202512" % SPY_PERMNO))
    step("eq_hf_spyname", lambda: sql("/* eqhf spyname */ select distinct ticker from crsp.stocknames_v2 "
                                      "where permno = %d" % SPY_PERMNO))
    step("eq_hf_last", lambda: sql("/* eqhf last */ select mgrno, count(distinct cusip) as nall, "
                                   "sum(shares * coalesce(prc, 0))::float8 as vall from tfn.s34 where fdate = rdate "
                                   "and rdate = '%s' and shares > 0 group by mgrno" % LAST13F))
    for d in QENDS:
        step("eq_hf_q_%s" % d[:7].replace("-", ""), lambda d=d: sql(Q_SQL % {
            "d": d, "ym": _ym(d), "top": TOP, "qe": _qret(_months(d, False)), "qx": _qret(_months(d, True))}))
    out("pull: %s after %.0f s" % (("%d data sets left for the next run" % left) if left else "ALL PULLS COMPLETE",
                                    time.time() - t0))


# ----------------------------------------------------------------------------------------------------- report
def _chain(r):
    r = np.asarray(r, float)
    return float(np.prod(1 + r) - 1) if len(r) and np.all(np.isfinite(r)) else float("nan")


def _ann(c, years):
    return (1 + c) ** (1.0 / years) - 1 if np.isfinite(c) and c > -1 else float("nan")


def _p(x, w=7):
    return ("%*.1f" % (w, 100 * x)) if x is not None and np.isfinite(x) else " " * (w - 2) + "na"


def _region(c):
    c = (c or "").strip().upper()
    if c in US:
        return "US"
    if c in EUROPE:
        return "EU"
    return "other" if c else "blank"


def _table(load):
    names = load("eq_hf_names")
    names["rdate2"] = pd.to_datetime(names.rdate2, errors="coerce")
    names = names.sort_values(["mgrno", "rdate2"]).groupby("mgrno").tail(1).set_index("mgrno")
    q = []
    for d in QENDS:
        f = load("eq_hf_q_%s" % d[:7].replace("-", ""))
        f["q"] = d
        q.append(f)
    q = pd.concat(q, ignore_index=True)
    q["mgrno"] = q.mgrno.astype("int64")
    last = load("eq_hf_last").set_index("mgrno")
    return names, q, last


def _spy(load):
    s = load("eq_hf_spy")
    s["r"] = pd.to_numeric(s.mthretx, errors="coerce").fillna(pd.to_numeric(s.mthret, errors="coerce"))
    s = s.set_index("yyyymm").r
    out = {}
    for d in QENDS[1:]:
        out[d] = _chain([s.get(m, np.nan) for m in _months(d, False)])
    return out


def _stats(q):
    """Per filer: HF version (weights at q end, return over the quarter ending at q; q = 2021-03..2025-12) and START
    version (weights at q end, return over the next quarter; q = 2020-12..2025-09)."""
    hf_q, st_q = QENDS[1:], QENDS[:-1]
    piv = {c: q.pivot(index="mgrno", columns="q", values=c) for c in
           ("mw_end", "ew_end", "mw_next", "ew_next", "ncrsp", "vall", "nall", "v20")}
    full = piv["ncrsp"].reindex(columns=QENDS)
    ok = full.notna().all(axis=1) & (full.fillna(0) >= MIN_POS).all(axis=1)
    rows = []
    for m in full.index[ok]:
        hm, he = piv["mw_end"].loc[m, hf_q].to_numpy(float), piv["ew_end"].loc[m, hf_q].to_numpy(float)
        sm, se = piv["mw_next"].loc[m, st_q].to_numpy(float), piv["ew_next"].loc[m, st_q].to_numpy(float)
        rows.append({"mgrno": m, "hf5_mw": _chain(hm), "hf5_ew": _chain(he), "hf3_mw": _chain(hm[-12:]),
                     "hf3_ew": _chain(he[-12:]), "st5_mw": _chain(sm), "st5_ew": _chain(se),
                     "st3_mw": _chain(sm[-12:]), "st3_ew": _chain(se[-12:]), "q4_mw": hm[-1], "q4_st": sm[-1], "val25": piv["vall"].loc[m, QENDS[-1]],
                     "nall25": piv["nall"].loc[m, QENDS[-1]], "top20w": piv["v20"].loc[m, QENDS[-1]] /
                     piv["vall"].loc[m, QENDS[-1]] if piv["vall"].loc[m, QENDS[-1]] else float("nan")})
    return pd.DataFrame(rows), piv, int(ok.sum()), len(full)


def report(load, out, part=1, parts=3):
    names, q, last = _table(load)
    st, piv, nfull, nall = _stats(q)
    st["name"] = st.mgrno.map(names.mgrname).fillna("?").astype(str).str.strip()
    st["country"] = st.mgrno.map(names.country).fillna("").astype(str).str.strip()
    st["region"] = st.country.map(_region)
    st["val26"] = st.mgrno.map(last.vall)
    for c in ("hf5_mw", "hf5_ew", "st5_mw", "st5_ew"):
        st[c + "_a"] = st[c].map(lambda x: _ann(x, 5))
    for c in ("hf3_mw", "hf3_ew", "st3_mw", "st3_ew"):
        st[c + "_a"] = st[c].map(lambda x: _ann(x, 3))
    big = st[st.val25 >= MIN_VAL]
    uni = big[big.region.isin(["US", "EU"])].sort_values("st5_mw_a", ascending=False).reset_index(drop=True)
    uni["rank_st"] = np.arange(1, len(uni) + 1)
    uni["rank_hf"] = uni.hf5_mw_a.rank(ascending=False, method="min").astype(int)
    spy = _spy(load)
    if part == 1:
        out("eq_hf report part 1 of %d: universe, SPY, validation" % parts)
        out("filers with a 13F at all 21 quarter-ends 2020-12..2025-12 and >= %d CRSP holdings each: %d of %d"
            % (MIN_POS, nfull, nall))
        out("  of those with 13F value >= $1bn at 2025-12: %d; by region %s" % (
            len(big), ", ".join("%s %d" % (k, v) for k, v in big.region.value_counts().items())))
        out("  regions blank or other among >= $1bn (left out): top 15 by 5y HF MW:")
        rest = big[~big.region.isin(["US", "EU"])].sort_values("hf5_mw_a", ascending=False).head(15)
        for _, r in rest.iterrows():
            out("    %-8d %-34s %-14s %s" % (r.mgrno, r["name"][:34], r.country[:14], _p(r.hf5_mw_a)))
        sp = [spy[d] for d in QENDS[1:]]
        out("SPY (permno %d, tickers %s) price return: 5y %s%% (%s%%/yr), 3y %s%% (%s%%/yr)" % (
            SPY_PERMNO, "/".join(load("eq_hf_spyname").ticker.astype(str)), _p(_chain(sp)), _p(_ann(_chain(sp), 5)),
            _p(_chain(sp[-12:])), _p(_ann(_chain(sp[-12:]), 3))))
        out("SPY quarters 2023-12..2025-12: " + " ".join("%s %s" % (d[:7], _p(spy[d], 6)) for d in QENDS[-9:]))
        out("share of top-20 value with a quarter return (median over filer-quarters of the universe): %s"
            % _p(np.nanmedian((q.n_end / q.n20).to_numpy(float))))
        out("")
        out("VALIDATION: quarterly top-20 returns, % (HF = weights at the quarter end, return over that quarter; "
            "ST = weights at the previous quarter end)")
        hdr = " ".join("%7s" % d[:7] for d in QENDS[-9:])
        for pat in VALID:
            hit = names[names.mgrname.astype(str).str.upper().str.contains(pat, regex=False)]
            if not len(hit):
                out("  %s: no filer name matches" % pat)
                continue
            for m, r in hit.iterrows():
                if m not in piv["mw_end"].index:
                    out("  %-8d %s (%s): no 13F in 2020-12..2025-12" % (m, str(r.mgrname).strip(), r.country))
                    continue
                inu = m in set(uni.mgrno)
                out("  %-8d %s (%s)%s" % (m, str(r.mgrname).strip(), str(r.country).strip(),
                                          "  rank %d" % int(uni.loc[uni.mgrno == m, "rank_st"].iloc[0]) if inu else
                                          "  not in the universe"))
                out("      quarter  " + hdr)
                mw = piv["mw_end"].reindex(columns=QENDS).loc[m]
                ew = piv["ew_end"].reindex(columns=QENDS).loc[m]
                mn = piv["mw_next"].reindex(columns=QENDS).loc[m]
                out("      HF MW    " + " ".join(_p(mw.get(d)) for d in QENDS[-9:]))
                out("      HF EW    " + " ".join(_p(ew.get(d)) for d in QENDS[-9:]))
                prev = {QENDS[i + 1]: mn.get(QENDS[i]) for i in range(len(QENDS) - 1)}
                out("      ST MW    " + " ".join(_p(prev.get(d)) for d in QENDS[-9:]))
                en = piv["ew_next"].reindex(columns=QENDS).loc[m]
                preve = {QENDS[i + 1]: en.get(QENDS[i]) for i in range(len(QENDS) - 1)}
                out("      ST EW    " + " ".join(_p(preve.get(d)) for d in QENDS[-9:]))
        return
    per = int(math.ceil(250.0 / (parts - 1)))
    lo = (part - 2) * per
    sub = uni.iloc[lo:lo + per]
    out("eq_hf report part %d of %d: ranks %d-%d of %d (US + UK/Europe, 13F >= $1bn at 2025-12; ranked on 5y START "
        "MW annualised = weights at the previous quarter end, the website's method; returns %%; value $bn)"
        % (part, parts, lo + 1, lo + len(sub), len(uni)))
    out("rank hfR mgrno    name                              ctry  val25  val26  n25 top20 | 5y MW cum    ann | "
        "5y EW cum    ann | 3y MW cum    ann | 3y EW cum    ann | Q4'25 MW | 5y endW MW ann")
    for _, r in sub.iterrows():
        out("%4d %4d %-8d %-34s %-4s %6.1f %6s %4d %5s | %9s %6s | %9s %6s | %9s %6s | %9s %6s | %8s | %14s" % (
            r.rank_st, r.rank_hf, r.mgrno, r["name"][:34], r.region, r.val25 / 1e9,
            ("%6.1f" % (r.val26 / 1e9)) if np.isfinite(r.val26) else "    na", int(r.nall25), _p(r.top20w, 5),
            _p(r.st5_mw, 9), _p(r.st5_mw_a, 6), _p(r.st5_ew, 9), _p(r.st5_ew_a, 6), _p(r.st3_mw, 9),
            _p(r.st3_mw_a, 6), _p(r.st3_ew, 9), _p(r.st3_ew_a, 6), _p(r.q4_st, 8), _p(r.hf5_mw_a, 14)))
```

## Appendix B: `tests/eq_hf_smoke.py` (verbatim)
```python
#!/usr/bin/env python3
"""Smoke test of tools/equity/wrds/eq_hf.py report on invented data (no WRDS)."""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools", "equity", "wrds"))
import eq_hf  # noqa: E402

rng = np.random.default_rng(1)
D = {}
D["eq_hf_names"] = pd.DataFrame({"mgrno": [1, 2, 3, 4, 5], "mgrname": ["TONTINE ASSET", "ALPHA LP", "BETA CAPITAL",
                                 "GAMMA HK", "DELTA SMALL"], "country": ["UNITED STATES", "UNITED KINGDOM",
                                 "UNITED STATES", "HONG KONG", "UNITED STATES"],
                                 "rdate1": "2000-03-31", "rdate2": "2026-03-31"})
D["eq_hf_spy"] = pd.DataFrame({"permno": 84398, "yyyymm": [y * 100 + m for y in range(2020, 2026) for m in range(1, 13)
                                                            if y * 100 + m >= 202010], "mthretx": 0.01, "mthret": 0.011})
D["eq_hf_spyname"] = pd.DataFrame({"ticker": ["SPY"]})
D["eq_hf_last"] = pd.DataFrame({"mgrno": [1, 2, 3, 4, 5], "nall": 30, "vall": [9e9, 3e9, 2e9, 5e9, 1e8]})
for d in eq_hf.QENDS:
    D["eq_hf_q_%s" % d[:7].replace("-", "")] = pd.DataFrame({
        "mgrno": [1, 2, 3, 4, 5], "nall": 30, "vall": [9e9, 3e9, 2e9, 5e9, 1e8], "ncrsp": 25, "vcrsp": 1, "n20": 20,
        "v20": [5e9, 2e9, 1e9, 3e9, 5e7], "mw_end": rng.normal(0.05, 0.1, 5), "ew_end": rng.normal(0.03, 0.1, 5),
        "n_end": 20, "mw_next": rng.normal(0.05, 0.1, 5), "ew_next": rng.normal(0.03, 0.1, 5), "n_next": 20})
lines = []
for k in (1, 2, 3):
    eq_hf.report(lambda n: D[n].copy(), lines.append, k, 3)
txt = "\n".join(lines)
assert "rank hfR" in txt and "TONTINE" in txt and "GAMMA" in txt and "DELTA" not in txt.split("part 2")[1]
assert "ALPHA LP" in txt.split("part 2")[1]
# chaining check against the website's published Gendell quarters
mw = [13.72, 31.49, 4.03, 26.5, -1.59, -18.07, 66.4, 33.28, 1.3, 21.38, 51.32, -11.94]
c = eq_hf._chain(np.array(mw) / 100)
assert abs(c - 4.7652) < 1e-3 and abs(eq_hf._ann(c, 3) - 0.7931) < 1e-3
print(txt[:3000])
print("EQ_HF SMOKE PASSED")
```

## Appendix C: job files and seal entry (verbatim)
`tools/wrdsq/jobs/eq_hf_pull_v1.json`
```json
{
 "name": "eq_hf_pull_v1",
 "steps": [
  {
   "do": "python",
   "code": "import eq_hf\neq_hf.pull(sql, save, out, DATA, budget=7800)"
  },
  {
   "do": "datasets"
  }
 ]
}
```
`tools/wrdsq/jobs/eq_hf_v2.json`
```json
{
 "name": "eq_hf_v2",
 "steps": [
  {
   "do": "python",
   "code": "import eq_hf\neq_hf.report(load, out, 1, 3)"
  },
  {
   "do": "python",
   "code": "import eq_hf\neq_hf.report(load, out, 2, 3)"
  },
  {
   "do": "python",
   "code": "import eq_hf\neq_hf.report(load, out, 3, 3)"
  }
 ]
}
```
`tools/equity/seal_exempt.json`, entry `hf_leaderboard`
```json
{
 "registered_job": "hf_leaderboard",
 "module": "eq_hf",
 "code_sha256": "0f78ced553b2d06687dcc49edc5cac29c8431d6fca0f8d3dd397346b2ca4dbb7",
 "registration": "docs/research/equity/HF_LEADERBOARD_REGISTRATION.md",
 "output": "per-filer statistics and validation quarters (registration)",
 "names": [
  {
   "pattern": "eq_hf_pull_v\\d+[a-z]?",
   "functions": {
    "pull": "sql, save, out, DATA, budget=\\d+"
   }
  },
  {
   "pattern": "eq_hf_v\\d+[a-z]?",
   "functions": {
    "report": "load, out, [1-9], [1-9]"
   }
  }
 ],
 "code_history": [
  {
   "code_sha256": "04b59fd5b396f7cdfe445f351a59eebe6608b7946a1d697c11c55bf9cae8bc1e",
   "version": "eq_hf-1.0.0",
   "runs": "eq_hf_pull_v1, eq_hf_v1 (2026-11-18/19)",
   "replaced_by": "0f78ced553b2d06687dcc49edc5cac29c8431d6fca0f8d3dd397346b2ca4dbb7"
  }
 ]
}
```
