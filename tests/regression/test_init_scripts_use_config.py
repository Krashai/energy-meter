"""Two scripts carried a database password in the source and ignored the configuration."""

import pytest

from ._scripts import ROOT, run_script


@pytest.mark.parametrize("script", ["scripts/init_groups_db.py", "scripts/init_settings.py"])
async def test_script_uses_the_configured_database(test_db_pool, script):
    code, output = await run_script(test_db_pool, script)
    assert code == 0 and "❌" not in output, output
    assert "postgresql://" not in (ROOT / script).read_text()
