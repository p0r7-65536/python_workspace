# Session 6 — Tests

Practice from the Python learning schedule. The original demos stay in the repo root. Sessions 2–5 live on other branches, so the functions under test were copied into this folder.

## What was copied

| File in this folder | Copied from |
| --- | --- |
| `functions.py` | `cursor/session-02-functions-2499` `practice/session-02/functions.py` (`parse_age`, `sorted_copy`, `append_item`, `square_numbers`, `even_numbers`, `zip_pairs`, `sequence_stats`) |
| `files_and_errors.py` | `cursor/session-03-files-errors-b563` `practice/session-03/files_and_errors.py` (`read_text`, `write_text`, `load_json`, `dump_json`) |
| `shop.py` | `cursor/session-04-modules-classes-8148` `practice/session-04/shop.py` (`Day`, `is_weekend`, `Product`, `Store`) |
| `add_cli.py` | `cursor/session-05-cli-logging-43b1` `practice/session-05/add_cli.py` (`parse_number`, `format_number`) |

Those source branches were read only. Demo scripts, sample data, and CLI wiring were not copied.

## What to run

Install pytest, then from the repo root:

```bash
python3 -m pytest practice/session-06 -v
```

The tests cover:

- a pure function (`sorted_copy`, `square_numbers`, `is_weekend`, `line_total`)
- a file helper (`write_text` / `read_text`, `dump_json` / `load_json`)
- a function that should raise (`parse_age`, `sequence_stats`, `read_text` on a missing file, `parse_number`)

## Checkpoint

`parse_age` was broken on purpose so a negative age returned `-1` instead of raising `ValueError`. `test_parse_age_rejects_negative_age` failed, then the original check was restored and the suite passed.
