# Investor screens run 50433057924
event: workflow_run, finished: 2026-12-19 02:44 UTC, job status: success, password secret: SCREENER_PASSWORD

## kan (kan-live-1.0.0, recipe kantesaria_v2)
scan 2026-11-30, prices 2026-12-18, accounts as of 2026-12-19, 10-year Treasury 4.99% (2026-12-17)
universe 1249, eligible 1180, pass all rules 15
passes by rule (of the eligible): B1 901, B2 454, B3 191, B5 702, B6 559, P1 381, AX 710, A5 894
medians: g_rev 0.0924, g_eps 0.095, capex 0.0346
not measurable among the eligible: fy 0, g_rev 127, g_eps 472, d_opm 151, capex 61, fcfy 42, acq 100
data notes: 125 companies

### Replay (quarter-end lists)
- 2024-12-31 -> 2025-03-31: 19 picks of 1180 eligible; list -8.0%, eligible universe -7.4%, SPY -5.1%
- 2025-03-31 -> 2025-06-30: 30 picks of 1180 eligible; list +9.4%, eligible universe +8.1%, SPY +10.9%
- 2025-06-30 -> 2025-09-30: 26 picks of 1180 eligible; list +5.9%, eligible universe +7.6%, SPY +7.9%
- 2025-09-30 -> 2025-12-31: 25 picks of 1180 eligible; list -4.3%, eligible universe +2.3%, SPY +3.7%
- 2025-12-31 -> 2026-03-31: 28 picks of 1180 eligible; list -3.5%, eligible universe +1.2%, SPY -4.4%
- 2026-03-31 -> 2026-06-30: 20 picks of 1180 eligible; list +12.7%, eligible universe +14.2%, SPY +14.2%
- 2026-06-30 -> 2026-09-30: 18 picks of 1180 eligible; list +1.5%, eligible universe -3.9%, SPY +2.9%
- 2026-09-30 -> 2026-11-30: 13 picks of 1180 eligible; list +2.0%, eligible universe +1.8%, SPY -3.8%

### Sealed record
snapshots 1 (latest 2026-11-30), formations 0


## Log
```
panel files: 50, fact files: 6296
10-year Treasury yield from FRED API: 990 days to 2026-12-17
  replay [kan] 2024-12-31 -> 2025-03-31: 19 picks -0.0804, eligible universe -0.0744, SPY -0.0513
  replay [kan] 2025-03-31 -> 2025-06-30: 30 picks 0.094, eligible universe 0.0811, SPY 0.1088
  replay [kan] 2025-06-30 -> 2025-09-30: 26 picks 0.0587, eligible universe 0.0762, SPY 0.0789
  replay [kan] 2025-09-30 -> 2025-12-31: 25 picks -0.0428, eligible universe 0.0231, SPY 0.037
  replay [kan] 2025-12-31 -> 2026-03-31: 28 picks -0.0352, eligible universe 0.0116, SPY -0.0438
  replay [kan] 2026-03-31 -> 2026-06-30: 20 picks 0.1267, eligible universe 0.142, SPY 0.1422
  replay [kan] 2026-06-30 -> 2026-09-30: 18 picks 0.0146, eligible universe -0.0387, SPY 0.0285
  replay [kan] 2026-09-30 -> now: 13 picks 0.0197, eligible universe 0.0183, SPY -0.0377
Picks [kan]: scan 2026-11-30, prices 2026-12-18, 10-year 4.99% (2026-12-17); universe 1249, eligible 1180, pass 15
  rule passes among the eligible: B1 901, B2 454, B3 191, B5 702, B6 559, P1 381, AX 710, A5 894
Site [kan]: 15 picks of 1180 eligible
Site -> /home/runner/work/stock-screener/stock-screener/screens_site
```

## Deploy
```
Uploaded 1 of 3 assets
Uploaded 2 of 3 assets
Uploaded 3 of 3 assets
✨ Success! Uploaded 3 files (9 already uploaded) (0.87 sec)
Uploaded investor-screens (2.97 sec)
Deployed investor-screens triggers (0.42 sec)
  https://investor-screens.haing-penn.workers.dev
Cloudflare collects anonymous telemetry about your usage of Wrangler. Learn more at https://github.com/cloudflare/workers-sdk/tree/main/packages/wrangler/telemetry.md
```
