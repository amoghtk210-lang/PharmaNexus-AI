"""Optional Streamlit component smoke test. Skips when Streamlit is unavailable.
This is not a real browser interaction or live LLM test.
"""
import pytest
from database.seed import seed_db
from database.db import ROOT


def test_all_pages_render(tmp_path,monkeypatch):
    pytest.importorskip('streamlit')
    from streamlit.testing.v1 import AppTest
    p=tmp_path/'ui.db'; seed_db(p)
    monkeypatch.setenv('DATABASE_PATH',str(p))
    at=AppTest.from_file(str(ROOT/'app.py'),default_timeout=30).run()
    assert not at.exception
    for page in ['Lead Inbox','Lead Intelligence','Smart Assignment','Opportunities','AI Copilot','Compliance Center','Settings','Overview']:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception, f'{page}: {at.exception}'
