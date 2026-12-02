"""In-place Google Doc edits: revision-checked, exact-count replacements, dry runs, and comments."""

from __future__ import annotations

from unittest.mock import MagicMock

import pytest
from googleapiclient.errors import HttpError

from lib.data import gdoc, gdrive


def para(text, start, style="NORMAL_TEXT"):
    return {
        "startIndex": start,
        "endIndex": start + len(text),
        "paragraph": {
            "paragraphStyle": {"namedStyleType": style},
            "elements": [{"textRun": {"content": text}}],
        },
    }


def make_doc(last_is_heading=False):
    content = [
        para("Overview\n", 1, "HEADING_1"),
        para("The rate would fall 12%.\n", 10),
        para("Details\n", 35, "HEADING_2"),
        para("It would fall 12% again.\n", 43),
    ]
    if last_is_heading:
        content.append(para("Appendix\n", 68, "HEADING_1"))
    end = content[-1]["endIndex"]
    return {
        "revisionId": "rev1",
        "body": {"content": content},
        "footnotes": {"fn1": {"content": [para("Source: 12% from the filing.\n", 0)]}},
        "_end": end,
    }


def use(monkeypatch, doc, batch_error=None):
    svc = MagicMock()
    svc.documents.return_value.get.return_value.execute.return_value = doc
    if batch_error:
        svc.documents.return_value.batchUpdate.return_value.execute.side_effect = batch_error
    monkeypatch.setattr(gdoc, "docs_service", lambda: svc)
    return svc


def sent(svc):
    return svc.documents.return_value.batchUpdate.call_args.kwargs


def test_outline_lists_headings_with_levels_and_positions(monkeypatch):
    use(monkeypatch, make_doc())
    heads = gdoc.outline("https://docs.google.com/document/d/DOC1/edit")
    assert [(h.level, h.text, h.start) for h in heads] == [(1, "Overview", 1), (2, "Details", 35)]


def test_replace_must_match_the_expected_count_and_shows_where(monkeypatch):
    svc = use(monkeypatch, make_doc())
    with pytest.raises(gdoc.DocError) as err:
        gdoc.replace_text("DOC1", "12%", "13%")  # 3 places: two body, one footnote
    text = str(err.value)
    assert "occurs 3 times, not the 1 expected" in text and "nothing was changed" in text
    assert "The rate would fall 12%" in text and "Source: 12% from the filing" in text
    svc.documents.return_value.batchUpdate.assert_not_called()


def test_replace_with_a_specific_phrase_sends_one_revision_checked_request(monkeypatch):
    svc = use(monkeypatch, make_doc())
    result = gdoc.replace_text("DOC1", "would fall 12%.", "would fall 13%.")
    assert result.applied and result.count == 1 and result.revision == "rev1"
    body = sent(svc)["body"]
    assert body["writeControl"] == {"requiredRevisionId": "rev1"}
    assert body["requests"] == [
        {
            "replaceAllText": {
                "containsText": {"text": "would fall 12%.", "matchCase": True},
                "replaceText": "would fall 13%.",
            }
        }
    ]
    assert sent(svc)["documentId"] == "DOC1"


def test_replace_all_occurrences_when_asked(monkeypatch):
    svc = use(monkeypatch, make_doc())
    result = gdoc.replace_text("DOC1", "12%", "13%", expect=3)
    assert result.count == 3
    svc.documents.return_value.batchUpdate.assert_called_once()


def test_replace_dry_run_changes_nothing(monkeypatch):
    svc = use(monkeypatch, make_doc())
    result = gdoc.replace_text("DOC1", "Details", "Notes", dry_run=True)
    assert not result.applied and result.count == 1
    svc.documents.return_value.batchUpdate.assert_not_called()


def test_replace_missing_text_is_an_error(monkeypatch):
    use(monkeypatch, make_doc())
    with pytest.raises(gdoc.DocError, match="was not found"):
        gdoc.replace_text("DOC1", "nope", "x")


def test_replace_ignore_case_counts_case_insensitively(monkeypatch):
    use(monkeypatch, make_doc())
    assert gdoc.replace_text("DOC1", "OVERVIEW", "Summary", match_case=False, dry_run=True).count == 1


def test_edit_after_someone_else_changed_the_doc_raises_doc_changed(monkeypatch):
    resp = MagicMock(status=400)
    error = HttpError(
        resp, b'{"error": {"message": "Precondition: requiredRevisionId does not match the latest revision"}}'
    )
    use(monkeypatch, make_doc(), batch_error=error)
    with pytest.raises(gdoc.DocChanged, match="nothing was changed"):
        gdoc.replace_text("DOC1", "Details", "Notes")


def test_insert_after_heading_splits_the_heading_paragraph_and_restyles_the_new_one(monkeypatch):
    svc = use(monkeypatch, make_doc())
    result = gdoc.insert_after_heading("DOC1", "Overview", "A new paragraph.")
    assert result.applied
    insert, style = sent(svc)["body"]["requests"]
    # "Overview\n" spans 1-10; the insert goes before its final newline (index 9), so it never depends on what follows
    assert insert == {"insertText": {"location": {"index": 9}, "text": "\nA new paragraph."}}
    assert style["updateParagraphStyle"]["range"] == {"startIndex": 10, "endIndex": 10 + len("A new paragraph.") + 1}
    assert style["updateParagraphStyle"]["paragraphStyle"] == {"namedStyleType": "NORMAL_TEXT"}
    assert sent(svc)["body"]["writeControl"] == {"requiredRevisionId": "rev1"}


def test_insert_under_the_last_heading_uses_the_same_split(monkeypatch):
    doc = make_doc(last_is_heading=True)
    svc = use(monkeypatch, doc)
    gdoc.insert_after_heading("DOC1", "Appendix", "Closing note.")
    insert, style = sent(svc)["body"]["requests"]
    last_end = doc["body"]["content"][-1]["endIndex"]
    assert insert["insertText"] == {"location": {"index": last_end - 1}, "text": "\nClosing note."}
    assert style["updateParagraphStyle"]["range"]["startIndex"] == last_end


def test_insert_needs_exactly_one_matching_heading(monkeypatch):
    use(monkeypatch, make_doc())
    with pytest.raises(gdoc.DocError, match=r"Expected exactly one heading 'Missing'.*'Overview', 'Details'"):
        gdoc.insert_after_heading("DOC1", "Missing", "x")


def test_comments_include_quoted_text_and_replies(monkeypatch):
    svc = MagicMock()
    svc.comments.return_value.list.return_value.execute.return_value = {
        "comments": [
            {
                "id": "c1",
                "content": "Cite this.",
                "resolved": False,
                "createdTime": "2026-12-01T10:00:00Z",
                "author": {"displayName": "Partner"},
                "quotedFileContent": {"value": "12%"},
                "replies": [{"content": "Done.", "author": {"displayName": "JPV"}}],
            },
            {"id": "c2", "content": "Typo", "resolved": True, "author": {"displayName": "Partner"}},
        ]
    }
    monkeypatch.setattr(gdrive, "service", lambda: svc)
    everything = gdoc.comments("https://docs.google.com/document/d/DOC1/edit")
    assert [c.id for c in everything] == ["c1", "c2"]
    assert everything[0].quoted == "12%" and everything[0].replies == ["JPV: Done."]
    assert [c.id for c in gdoc.comments("DOC1", include_resolved=False)] == ["c1"]
    assert svc.comments.return_value.list.call_args.kwargs["fileId"] == "DOC1"


def test_cli_replace_dry_run_and_failure_exit_codes(monkeypatch, capsys):
    svc = use(monkeypatch, make_doc())
    assert gdoc.main(["replace", "DOC1", "Details", "Notes", "--dry-run"]) == 0
    assert "DRY RUN" in capsys.readouterr().out
    assert gdoc.main(["replace", "DOC1", "12%", "13%"]) == 1
    assert "occurs 3 times" in capsys.readouterr().err
    svc.documents.return_value.batchUpdate.assert_not_called()
