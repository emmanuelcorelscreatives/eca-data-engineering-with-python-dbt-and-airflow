# Lesson 8: exact CSV and controlled local pagination

The original extracted `ingestion/extract_sources.py` main calls an external
site. Do not execute that main for this lab. This alternative reuses its exact
UTF-8 bounded file reader and supplies a **separate synthetic local offset API**.
`fixtures/synthetic_products.json` is newly derived teaching data (titles and
prices from the supplied CSV, generated IDs/category), not archived external
responses or a mapping to another lesson's product keys. The CSV itself is the
exact original payload, unwrapped. This is not the earlier cursor contract or
the later lesson12 catalog fixture.

In a scratch copy of `practice/`, with Python 3.10+ and the lesson's existing
`requests` dependency available in your isolated environment, run:

```sh
python3 local_extraction.py
```

No external access is needed. The fixture binds only to an ephemeral loopback
port, rejects unexpected request parameters, stops on completion or exception,
and the client ignores proxies/netrc and does not follow redirects. Do not
turn this into a public service. This route was authored and checked offline;
local HTTP execution is **NOT RUN**. The two pages are fixed to this fixture;
this is not proof of every early-stop case in the original reader.

## Exercise and worked expected result

Before running, predict the first 3 CSV order IDs and where the second product
page starts. The first file batch is R-1001 through R-1003 (not the whole six
rows); `Café Mug` retains its accent. The product requests use `limit=3` with
`skip=0` and `skip=3`; returned IDs are 1–3 then 4–6, exactly two pages. The
header is not a data row. The final expected line reports 3 file rows, 6 API
rows and 2 requests. Record actual outputs separately; any unexpected exit or
missing summary is incomplete. The printed API lines are synthetic fixture
observations only when the local exercise actually ran, never a live catalog
availability claim.
