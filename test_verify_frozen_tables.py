import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import verify_frozen_tables as strict

ROOT=Path(__file__).resolve().parent


class StrictAuditTests(unittest.TestCase):
    def copy_results(self, path):
        for file in (ROOT/"results").glob("*.csv"):
            shutil.copy2(file,path/file.name)

    def alter(self,path,edit):
        with path.open(newline="") as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
        rows=edit(rows)
        with path.open("w",newline="") as f:
            writer=csv.DictWriter(f,fields,lineterminator="\n")
            writer.writeheader();writer.writerows(rows)

    def test_actual_archived_trace_and_every_table(self):
        got=strict.verify_tables(ROOT,ROOT/"results")
        self.assertEqual(got,{"archived_extract_rows":1260,"recorded_bulletins":34,
            "equivalent_header_spellings":9,"selected_vintages":432,"provisional":9,
            "index_cells":432,"scenario_windows":324,"scenario_summaries":9,"material_summaries":9})

    def test_missing_summary_and_material_original_audit_gap(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);self.copy_results(path)
            self.alter(path/"window_summary.csv",lambda rows:rows[:-1])
            (path/"materials.csv").unlink()
            old=subprocess.run([sys.executable,str(ROOT/"audit.py"),"--out",tmp],capture_output=True)
            self.assertEqual(old.returncode,0,old.stderr)
            self.assertIn(b"nine aggregate summaries",old.stdout)
            with self.assertRaisesRegex(ValueError,"scenario summaries: incomplete"):
                strict.verify_tables(ROOT,path)
            shutil.copy2(ROOT/"results/window_summary.csv",path/"window_summary.csv")
            with self.assertRaises(FileNotFoundError):
                strict.verify_tables(ROOT,path)

    def test_duplicate_key_and_unexpected_window(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);self.copy_results(path)
            self.alter(path/"windows.csv",lambda rows:rows[:-1]+[rows[0]])
            with self.assertRaisesRegex(ValueError,"duplicate key"):
                strict.verify_tables(ROOT,path)
            shutil.copy2(ROOT/"results/windows.csv",path/"windows.csv")
            def change(rows):
                rows[-1]["start"]="2021-01";return rows
            self.alter(path/"windows.csv",change)
            with self.assertRaisesRegex(ValueError,"incomplete or unexpected"):
                strict.verify_tables(ROOT,path)

    def test_independent_checks_catch_unchecked_summary_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);self.copy_results(path)
            for name,field,value,message in [
                ("window_summary.csv","median_gap_pp","999","median_gap_pp"),
                ("window_summary.csv","gap_gt2pp","999","gap_gt2pp"),
                ("window_summary.csv","gap_gt5pp","999","gap_gt5pp"),
                ("materials.csv","max_yoy_start","2020-01","max_yoy_start"),
                ("materials.csv","period_pct","999","period_pct"),
                ("indices.csv","cement_lime_plaster","999","index mismatch"),
                ("selected_vintages.csv","header","wrong","selected source row differs"),
            ]:
                def change(rows):
                    rows[0][field]=value;return rows
                self.alter(path/name,change)
                with self.subTest(field=field),self.assertRaisesRegex(ValueError,message):
                    strict.verify_tables(ROOT,path)
                shutil.copy2(ROOT/"results"/name,path/name)

    def test_original_source_trace_is_pinned_and_read_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp);(path/"data").mkdir()
            for name in ("SHA256SUMS","PROTOCOL.md","data/SOURCES.md","data/headers.json",
                         "data/observations_all_vintages.csv"):
                shutil.copy2(ROOT/name,path/name)
            before=(path/"data/headers.json").read_bytes()
            (path/"data/headers.json").write_bytes(before+b"\n")
            with self.assertRaisesRegex(ValueError,"differs from frozen input"):
                strict.verify_tables(path,ROOT/"results")
            (path/"data/headers.json").write_bytes(before)
            self.assertEqual(strict.verify_tables(path,ROOT/"results")["selected_vintages"],432)
            self.assertEqual((path/"data/headers.json").read_bytes(),before)

    def test_fresh_regeneration_byte_replay_and_actual_cli(self):
        original={p.name:p.read_bytes() for p in (ROOT/"results").glob("*.csv")}
        with tempfile.TemporaryDirectory() as tmp:
            result=subprocess.run([sys.executable,str(ROOT/"study.py"),"--out",tmp],capture_output=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual({p.name:p.read_bytes() for p in Path(tmp).glob("*.csv")},original)
            args=[sys.executable,str(ROOT/"verify_frozen_tables.py"),"--out",tmp]
            one=subprocess.run(args,capture_output=True);two=subprocess.run(args,capture_output=True)
            self.assertEqual((one.returncode,one.stdout,one.stderr),(two.returncode,two.stdout,two.stderr))
            self.assertEqual(one.returncode,0,one.stderr)
            self.assertIn(b"Remote HTML/DOI files were not checked",one.stdout)
            (Path(tmp)/"materials.csv").unlink()
            error=subprocess.run(args,capture_output=True)
            self.assertEqual(error.returncode,1)
            self.assertEqual(error.stdout,b"")
        self.assertEqual({p.name:p.read_bytes() for p in (ROOT/"results").glob("*.csv")},original)


if __name__=="__main__":
    unittest.main()
