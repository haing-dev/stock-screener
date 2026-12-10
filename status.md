# D2 fourth attempt, step 1: names-only probe of the DMO reports

Registered in gm/CHANGES.md (d6d06a5) BEFORE it ran. Names, counts and dates only; no tender number printed.

## P1 https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2A
```
{
 "status": 200,
 "content_type": "text/xml",
 "bytes": 105,
 "xml": {
  "elements": {
   "Error": 1,
   "ErrorDetails": 1
  },
  "attributes": {
   "ErrorDetails": [
    "Message"
   ]
  },
  "leaf_children": {
   "Error": [
    "ErrorDetails"
   ]
  },
  "row_element": "ErrorDetails",
  "rows": 1,
  "date_fields": {}
 }
}
```

## P2 https://www.dmo.gov.uk/data/XmlDataReport?reportCode=D2.2D
```
{
 "status": 200,
 "content_type": "text/html; charset=UTF-8",
 "bytes": 14011,
 "xml_error": "not well-formed (invalid token): line 18, column 2398",
 "html": {
  "title": "ShieldSquare Block",
  "form_fields": [],
  "select_options": {},
  "links": []
 }
}
```

## P3 https://www.dmo.gov.uk/data/ExportReport?reportCode=D2.2A
```
{
 "status": 200,
 "content_type": "text/html; charset=UTF-8",
 "bytes": 14011,
 "xml_error": "not well-formed (invalid token): line 18, column 2398",
 "html": {
  "title": "ShieldSquare Block",
  "form_fields": [],
  "select_options": {},
  "links": []
 }
}
```

## P4 https://www.dmo.gov.uk/data/pdfdatareport?reportCode=D2.2A
```
{
 "status": 200,
 "content_type": "text/html; charset=UTF-8",
 "bytes": 14011,
 "xml_error": "not well-formed (invalid token): line 18, column 2398",
 "html": {
  "title": "ShieldSquare Block",
  "form_fields": [],
  "select_options": {},
  "links": []
 }
}
```

## P5 https://www.dmo.gov.uk/data/treasury-bills/tender-results
```
{
 "status": 200,
 "content_type": "text/html; charset=UTF-8",
 "bytes": 14011,
 "xml_error": "not well-formed (invalid token): line 18, column 2398",
 "html": {
  "title": "ShieldSquare Block",
  "form_fields": [],
  "select_options": {},
  "links": []
 }
}
```

