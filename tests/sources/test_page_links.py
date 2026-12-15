"""The DocumentCloud snapshot (``reports/documentcloud_links.json``) that ``sources-highlight`` and ``sources-cite`` read."""

from __future__ import annotations

import json

from lib.sources import page_links, shortlinks

DC = "https://www.documentcloud.org/documents/{}-x/"


def test_is_documentcloud():
    assert page_links.is_documentcloud("https://www.documentcloud.org/documents/28988951-rsp-project-list/")
    assert page_links.is_documentcloud("https://www.documentcloud.org/documents/26016907-e3-near-term")
    assert not page_links.is_documentcloud("https://drive.google.com/file/d/1XKb/view")
    assert not page_links.is_documentcloud("https://www.documentcloud.org/app?q=x")
    assert not page_links.is_documentcloud("https://documentcloud.org.evil.example/documents/1-x/")


def test_snapshot_keeps_only_documentcloud_links_from_pub(pub_remote, tmp_path):
    batch = shortlinks.Batch()
    batch.add("dc_2026", DC.format(9))
    batch.add("drive_2026", "https://drive.google.com/file/d/abc/view")
    batch.publish()
    path = tmp_path / "documentcloud_links.json"
    assert page_links.refresh_snapshot(path).startswith("Wrote documentcloud_links.json (1 DocumentCloud sources)")
    assert json.loads(path.read_text()) == {"dc_2026": DC.format(9)}
    assert page_links.refresh_snapshot(path).startswith("Up to date:")


def test_committed_snapshot_is_documentcloud_only_and_sorted():
    links = json.loads(page_links.SNAPSHOT.read_text(encoding="utf-8"))
    assert links and all(page_links.is_documentcloud(u) for u in links.values())
    assert list(links) == sorted(links)
