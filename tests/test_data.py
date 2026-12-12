import pytest
import requests

from thrive_chatbot import config, data

OLD_HEADER = "Link,Title,Authors,MainIdea,Problems,Solutions,THRIVE,Implement"


def csv(*rows: str, header: str = OLD_HEADER) -> str:
    return "\n".join([header, *rows]) + "\n"


def test_normalize_category_variants():
    assert data.normalize_category("Community&Social") == "Community & Social Connection"
    assert data.normalize_category("Community & Social") == "Community & Social Connection"
    assert data.normalize_category("Education (Case Studies, White Papers)") == "Education"
    assert data.normalize_category("economic stability") == "Economic Stability"
    assert data.normalize_category("Closed-Loop Referrals") == "Closed-Loop Referrals"  # unknown passes through
    assert data.normalize_category("") == ""


def test_split_categories_dedupes_and_normalizes():
    assert data.split_categories("Livability; Economic Stability; Livability") == ["Livability", "Economic Stability"]
    assert data.split_categories("-") == []


def test_basic_parse_and_missing_link_kept():
    arts = data.parse_csv_text(
        csv(
            "https://drive.google.com/file/d/abc,Senior Cohousing,AARP,Idea one,Isolation,Cohousing,Community&Social,Pilot it",
            ",No Link Article,Someone,Idea two,Problem,Solution,Healthcare,Do it",
        )
    )
    assert [a.title for a in arts] == ["Senior Cohousing", "No Link Article"]
    assert arts[0].categories == ["Community & Social Connection"]
    assert arts[1].link == ""  # kept, cited by title only


def test_empty_markers_become_empty_strings():
    (a,) = data.parse_csv_text(csv("http://x,T,-,Idea,N/A,-,Education,NA"))
    assert (a.authors, a.problems, a.solutions, a.implement) == ("", "", "", "")
    assert "Problems:" not in a.text


def test_placeholder_and_blank_title_rows_skipped():
    arts = data.parse_csv_text(
        csv("http://x,DO NOT DELETE THIS ROW - LO ORGANIZATION,,,,,,", ",,,,,,,", "http://y,Real,A,Idea,P,S,Education,I")
    )
    assert [a.title for a in arts] == ["Real"]


def test_duplicate_titles_with_different_sources_remain_separate():
    arts = data.parse_csv_text(
        csv(
            "http://x,Same Title,A,Short,,,Healthcare,",
            "http://y,Same Title,A,A much longer main idea,Longer problems,Sols,Livability,Imp",
        )
    )
    assert len(arts) == 2
    assert len({a.id for a in arts}) == 2
    assert {a.link for a in arts} == {"http://x", "http://y"}


def test_duplicate_titles_without_links_with_different_content_remain_separate():
    arts = data.parse_csv_text(
        csv(
            ",Same Title,Author A,First article summary,,,Healthcare,",
            ",Same Title,Author B,Second article summary,,,Livability,",
        )
    )
    assert len(arts) == 2
    assert len({a.id for a in arts}) == 2


def test_new_sheet_layout_with_band_row_and_renamed_columns():
    header = (
        "Link to Document in Drive,Title,Author(s),Summary,Issues Identified,Solutions Identified,Other,"
        "THRIVE area(s),How can the THRIVE working group operationalize this?,CFF Potential Partners (nonprofit search),Status"
    )
    band = "File Info,Article Information,,,,,,THRIVE things,,,Reviewer"
    arts = data.parse_csv_text(
        band + "\n" + header + "\nhttp://x,Title A,Auth,Sum,Iss,Sol,,Education,Operate it,Partner,Completed\n"
    )
    (a,) = arts
    assert (a.main_idea, a.problems, a.solutions, a.implement) == ("Sum", "Iss", "Sol", "Operate it")
    assert a.categories == ["Education"]


def test_unknown_extra_columns_are_ignored():
    arts = data.parse_csv_text(csv("http://x,T,A,Idea,P,S,Education,I,extra", header=OLD_HEADER + ",Brand New Column"))
    assert len(arts) == 1


def test_missing_required_column_gives_clear_error():
    with pytest.raises(data.SheetFormatError) as err:
        data.parse_csv_text("Link,Title,Authors,Foo,Bar,THRIVE\nx,y,z,1,2,Education\n")
    assert "main_idea" in str(err.value)


def test_content_hash_changes_with_text():
    (a,) = data.parse_csv_text(csv("http://x,T,A,Idea,P,S,Education,I"))
    (b,) = data.parse_csv_text(csv("http://x,T,A,Idea CHANGED,P,S,Education,I"))
    assert a.id == b.id and a.content_hash != b.content_hash


# ---- Downloading the sheet: an invalid download must never replace the cached copy ----

GOOD_CSV = csv("http://x,Good Article,A,Idea,P,S,Education,I")
SIGN_IN_PAGE = "<!DOCTYPE html><html><head><title>Sign in - Google Accounts</title></head></html>"


class FakeResponse:
    """Stands in for requests.Response: a 'successful' download with the given body."""

    def __init__(self, text: str):
        self.text = text
        self.encoding = None

    def raise_for_status(self):
        pass


@pytest.fixture
def cache_file(tmp_path, monkeypatch):
    path = tmp_path / "cache" / "thrive.csv"
    monkeypatch.setattr(config, "CACHE_PATH", path)
    return path


def fake_download(monkeypatch, body: str):
    monkeypatch.setattr(data.requests, "get", lambda *a, **k: FakeResponse(body))


def test_valid_download_is_saved_to_cache_and_returned(cache_file, monkeypatch):
    fake_download(monkeypatch, GOOD_CSV)
    assert data.fetch_csv_text() == GOOD_CSV
    assert cache_file.read_text(encoding="utf-8") == GOOD_CSV


@pytest.mark.parametrize(
    "bad_body",
    [
        SIGN_IN_PAGE,  # Google answers 200 with a sign-in page when the sheet is no longer public
        "",  # empty body
        "Name,Blurb\nx,y\n",  # headers renamed: required columns are gone
        OLD_HEADER + "\n",  # right headers but no article rows
    ],
    ids=["sign_in_page", "empty_body", "renamed_headers", "no_rows"],
)
def test_invalid_download_keeps_cached_copy(cache_file, monkeypatch, bad_body):
    cache_file.parent.mkdir(parents=True)
    cache_file.write_text(GOOD_CSV, encoding="utf-8")
    fake_download(monkeypatch, bad_body)
    assert data.fetch_csv_text() == GOOD_CSV  # falls back to the cached copy
    assert cache_file.read_text(encoding="utf-8") == GOOD_CSV  # and does not overwrite it
    assert len(data.load_articles(refresh=False)) == 1  # the app still loads offline afterwards


def test_invalid_download_with_no_cache_raises_and_saves_nothing(cache_file, monkeypatch):
    fake_download(monkeypatch, SIGN_IN_PAGE)
    with pytest.raises(data.SheetFormatError):
        data.fetch_csv_text()
    assert not cache_file.exists()


def test_invalid_download_logs_a_warning(cache_file, monkeypatch, caplog):
    cache_file.parent.mkdir(parents=True)
    cache_file.write_text(GOOD_CSV, encoding="utf-8")
    fake_download(monkeypatch, SIGN_IN_PAGE)
    with caplog.at_level("WARNING"):
        data.fetch_csv_text()
    assert "cached copy" in caplog.text


def test_network_error_still_falls_back_to_cache(cache_file, monkeypatch):
    cache_file.parent.mkdir(parents=True)
    cache_file.write_text(GOOD_CSV, encoding="utf-8")

    def offline(*a, **k):
        raise requests.ConnectionError("no internet")

    monkeypatch.setattr(data.requests, "get", offline)
    assert data.fetch_csv_text() == GOOD_CSV
