import copy,json,subprocess,sys,tempfile,unittest,shutil,os
from pathlib import Path
from core import audit
ROOT=Path(__file__).resolve().parent
EX=json.loads((ROOT/"example.json").read_text())
class AuditTests(unittest.TestCase):
    def test_deterministic_no_mutation(self):
        obj=copy.deepcopy(EX); result=audit(obj)
        self.assertEqual(obj,EX);self.assertEqual(result,audit(obj))
    def test_cli_json(self):
        p=subprocess.run([sys.executable,str(ROOT/"tool.py"),str(ROOT/"example.json")],capture_output=True,text=True,check=True)
        self.assertEqual(json.loads(p.stdout),audit(EX))
    def test_cli_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"invalid.json";path.write_text("[]")
            p=subprocess.run([sys.executable,str(ROOT/"tool.py"),str(path)],capture_output=True,text=True)
            self.assertEqual(p.returncode,2)
    def test_clipping(self):
        self.assertGreater(audit(EX)["clipped_fraction"],0)
    def test_clean(self):
        self.assertFalse(audit(dict(EX,samples=[1000,-1000]*800))["needs_review"])
    def test_silence(self):
        self.assertTrue(audit(dict(EX,samples=[0]*8000))["needs_review"])
    def test_pause(self):
        r=audit(dict(EX,samples=[1000]*1600+[0]*4800+[1000]*1600))
        self.assertAlmostEqual(r["longest_quiet_ms"],600)
    def test_bad_sample(self):
        with self.assertRaises(ValueError): audit(dict(EX,samples=[99999]))

    def test_synthetic_media(self):
        if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
            if os.environ.get("UBD_REQUIRE_FFMPEG")=="1": self.fail("FFmpeg and FFprobe required")
            self.skipTest("external FFmpeg and FFprobe not installed")
        from fixtures import make_fixture
        with tempfile.TemporaryDirectory() as tmp:
            path=make_fixture(tmp,'audio')
            args=[sys.executable,str(ROOT/"tool.py"),"--media",str(path)]
            pass
            p=subprocess.run(args,capture_output=True,text=True,timeout=90)
            self.assertEqual(p.returncode,0,p.stderr)
            result=json.loads(p.stdout)
            self.assertGreaterEqual(result["longest_quiet_ms"],500)
            self.assertTrue(result["needs_review"])
