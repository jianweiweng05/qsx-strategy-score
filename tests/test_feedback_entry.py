"""Keep the public feedback entry links tied to the repository issue templates."""

import ast
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def test_feedback_entry_uses_existing_issue_templates():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    app = ast.parse((ROOT / "app" / "streamlit_app.py").read_text(encoding="utf-8"))
    urls = {
        node.targets[0].id: ast.literal_eval(node.value)
        for node in app.body
        if isinstance(node, ast.Assign)
        and len(node.targets) == 1
        and isinstance(node.targets[0], ast.Name)
        and node.targets[0].id in ("FEEDBACK_URL", "BUG_REPORT_URL")
    }
    expected = {
        "FEEDBACK_URL": "feature_request.yml",
        "BUG_REPORT_URL": "bug_report.yml",
    }
    assert urls.keys() == expected.keys()
    for name, template in expected.items():
        url = urlsplit(urls[name])
        assert url.scheme == "https"
        assert url.netloc == "github.com"
        assert url.path == "/jianweiweng05/qsx-strategy-score/issues/new"
        assert parse_qs(url.query) == {"template": [template]}
        assert (ROOT / ".github" / "ISSUE_TEMPLATE" / template).is_file()
        assert urls[name] in readme
    # The invitation is visible near quickstart, not buried below the comparison.
    assert readme.index("Feedback / 意见与建议") < readme.index("<!-- demo:start -->")
