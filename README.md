# Price store (data entry D4)

Append-only store of the monthly prices of the 78 Yahoo files the Global Macro Book reads (gm/CHANGES.md, data entry D4). Free public data (Yahoo Finance), kept so that months already used never change under the record. One file per symbol, rows month,value,source,added in month order; manifest.csv holds each file's sha256, row count and last month. Never force-pushed; a stored row is never changed or removed. Paper research only.
