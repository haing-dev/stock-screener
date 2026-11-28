# congress/ changes
- 2026-11-28 congress-1.0.0, jurisdiction-1.0.0: first version (Bargo free API trades, congress-legislators seats,
  SEC industry codes; committee-relevant flags, clusters, estimated net positions). Committee map is a judgement map.
  Not scheduled yet: the GitHub workflow that runs it daily waits for the user's go.
- 2026-11-28 congress-1.0.1: the SEC user agent secret is joined onto one line (it held a line break, which broke the request) and an error is logged by type and place only, never its text (the first run printed the secret in the status log; that branch was overwritten the same minute).
