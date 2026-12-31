# Paginated API Generator

Implement `iter_pages(fetch_page)`, a generator that yields every item from a
paginated API.

- `fetch_page(page)` is a callable taking a 1-based integer page number and
  returning a list of items for that page (an empty list means no more pages).
- Call pages sequentially starting at 1, yield each item in order, and stop as
  soon as a page returns an empty list without requesting further pages.
- Be lazy: fetch the next page only when the consumer asks for more items.
- Items are yielded as-is (duplicates across pages are not removed).
