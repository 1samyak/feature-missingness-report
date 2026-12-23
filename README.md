# Feature missingness report

A missing dictionary key, an explicit null and a blank string can mean different things in an ingest pipeline. This report counts them separately and shows which features tend to be missing on the same rows.

```python
from missingness import report

rows = [{"height": 2, "group": "x"}, {"height": None}, {"group": "y"}]
result = report(rows, ["height", "group"])
print(result["features"]["height"])
print(result["complete_rows"])
```

```text
{'missing': 2, 'rate': 0.6666666666666666, 'absent': 1, 'null': 1, 'blank': 0, 'nan': 0}
1
```

Pass unique nonempty feature names. Blank strings and float NaN are counted by default; adjust `blank_is_missing` and `nan_is_missing` to change those conventions. Present field values are not included in the report, and sentinel values such as -999 or "NA" are not guessed.

For n rows and f features, the pass costs O(n × f); memory depends on f and how many distinct observed patterns exist. The number of patterns can grow quickly, and small-cohort aggregate counts can reveal information. This utility reports missingness, not imputation.

Python 3.10+, standard library. Test with `python -m unittest -v`. MIT.
