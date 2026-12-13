"""Jacky Index pipeline: collect, extract, validate, score.

Every step is deterministic given the files in data/:
raw fetched pages are stored by content hash, model outputs are cached by request hash,
and scores are computed only from reviewed records.
"""
