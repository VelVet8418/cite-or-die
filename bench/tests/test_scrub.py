"""The scrubber's two blind spots, found by scanning already-scrubbed records.

`PATH_RE` only sees a path that still has its separators. Two forms survive it:

* Claude Code's **project slug**, where every separator is flattened to `-`
  (`C--Users-alice-Desktop------github-proj`). It carries the OS username.
* A directory name the model mentions **in prose** ("the non-ASCII characters
  (…) in the directory path"), which is not a path at all.

The negative tests matter as much as the positive ones: the records exist to
show what evidence was fetched, and a scrubber that eats a source URL destroys
the thing being published. Every string under "must survive" was taken from a
real record.
"""
from bench.lib.scrub import local_terms, scrub


# --- the slug form ---------------------------------------------------------

def test_project_slug_is_removed():
    t = r'{"description":"Reading ~\.claude\projects\C--Users-alice-Desktop------github-proj-bench\x.json"}'
    assert "alice" not in scrub(t)


def test_slug_removal_keeps_the_rest_of_the_line_intact():
    t = r'Reading ~\.claude\projects\C--Users-alice-Desktop------proj\out.json now'
    s = scrub(t)
    assert s.startswith("Reading ") and s.endswith(r"\out.json now")


def test_slug_form_in_a_file_url():
    t = "file:///C--Users-bob-Desktop------github-proj/abc/tool-results/webfetch-1.pdf"
    assert "bob" not in scrub(t)


# --- prose mentions of a local directory name ------------------------------

def test_prose_mention_of_a_local_directory_is_removed():
    t = "probably a glob path issue with the non-ASCII characters (私人目录) in the path"
    assert "私人目录" not in scrub(t, extra_terms=("私人目录",))


def test_local_terms_are_derived_at_runtime_not_hardcoded():
    """The author's own directory names must never appear in this repo's source."""
    import inspect

    import bench.lib.scrub as m

    src = inspect.getsource(m)
    for term in local_terms():
        assert term not in src, f"{term!r} is hardcoded in scrub.py"


def test_local_terms_only_returns_non_ascii_components():
    assert all(not t.isascii() and len(t) >= 2 for t in local_terms())


# --- must survive: these are the published evidence ------------------------

def test_sciencedirect_pii_survives():
    """S1350449... contains the author's username as a substring, by coincidence."""
    t = "https://www.sciencedirect.com/science/article/abs/pii/S1350449524001993"
    assert scrub(t) == t


def test_token_counts_survive():
    t = '{"subtype":"thinking_tokens","estimated_tokens":13504,"delta":12}'
    assert scrub(t) == t


def test_evidence_urls_that_look_like_home_directories_survive():
    for t in ("https://agc.org/sites/default/files/users/user50797/report.pdf",
              "https://ijasit.org/index.php/home/article/view/91"):
        assert scrub(t) == t


def test_a_bare_drive_letter_word_is_not_a_slug():
    """`A--Users-` needs the literal `Users` segment; prose with dashes is not a path."""
    t = "see table C--2 and the Users-first design"
    assert scrub(t) == t
