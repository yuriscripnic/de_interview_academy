## Key idea

A generator hides pagination behind a flat item stream: fetch a page, `yield
from` its items, increment the page number, and stop on an empty page.

## Details

- Laziness means the first `next()` fetches only page 1; page 2 is fetched only
  after page 1's items are consumed.
- Stop immediately on an empty page — do not make an extra request.
- Rate limiting, retries, and cursors can live inside the generator later; the
  caller still sees one flat stream.
- A broken cursor/fetch error surfaces only when the consumer reaches that
  page, which is the trade-off of lazy streams.
