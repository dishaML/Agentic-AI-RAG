import tempfile
from pathlib import Path
from unittest.mock import patch
import unittest
from src import local_workspace
class PersistenceTests(unittest.TestCase):
    def test_save_load_and_secret_exclusion(self):
        with tempfile.TemporaryDirectory() as tmp,patch.object(local_workspace,"DATA_DIR",Path(tmp)),patch.object(local_workspace,"enabled",return_value=True):
            local_workspace.save({"Physics":{"messages":[{"question":"hi"}],"key":"SECRET"}})
            self.assertEqual(local_workspace.load(),{"Physics":{"messages":[{"question":"hi"}]}})
            local_workspace.save({})
            self.assertEqual(local_workspace.load(),{})
    def test_hosted_disabled(self):
        with patch.dict("os.environ",{"RENDER":"true"}):
            self.assertFalse(local_workspace.enabled())
