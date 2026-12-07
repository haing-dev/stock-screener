Market monitor LSEG files (empty formula templates, built by docs/data_requests/build_lseg_monitor.py).
Copy to G:\My Drive\Screener project\LSEG\11_monitor on the PC. Refresh MON1-MON3 once (history), and
MONW_weekly every week before the Saturday run: open with Workspace signed in, wait until Check!B4 stops
changing, Ctrl+S. Then the job mon_lseg_v1 (tools/bbgq/jobs) turns them into fifths 1-5 and flags only,
and seals them with the site password: save that password ONCE in site_key.txt in the same folder (one
line, nothing else); without that file the job writes no fifths. Never paste the password into a chat.
Nothing in these files may be committed or pasted anywhere (licence: values stay on the PC).
