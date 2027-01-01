#!/usr/bin/env python3
"""Offline workflow tests. Synthetic fixtures are NOT actual imagery or geometry."""
import copy, importlib.util, json, subprocess, sys, tempfile, unittest
from pathlib import Path
SCRIPT=Path(__file__).with_name("dot-headflow.py")
spec=importlib.util.spec_from_file_location("headflow",SCRIPT)
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

def matrix_report(sha):
    cell={k:{"total_verts":4,"min_clearance_bu":0.001,"penetration_verts":0} for k in ("lid_margin_L","lid_margin_R","orbital_all_L","orbital_all_R")}
    matrix={g:{f"blink_{b:.2f}":copy.deepcopy(cell) for b in (0,.25,.5,.75,1)} for g in ("neutral","look_left","look_right","look_up","look_down")}
    return {"blend_sha256":sha,"audit":{"tolerances_bu":{"actual_penetration_lt":-.0005},"eyeball_clearance_summary":{"states_tested":25,"eval_subsurf_level":2},"eyeball_clearance_matrix":matrix}}

class Flow(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix="dot-headflow-test-")
        self.root=Path(self.tmp.name); self.run=self.root/"run"
        self.anchor=self.root/"fixture.png";self.anchor.write_bytes(b"synthetic only; not an image")
        self.cmd("init","--run",self.run,"--anchor",self.anchor,"--character","Test")
    def tearDown(self): self.tmp.cleanup()
    def cmd(self,*args,ok=True):
        r=subprocess.run([sys.executable,str(SCRIPT),*map(str,args)],capture_output=True,text=True)
        self.assertEqual(r.returncode,0 if ok else 1,r.stderr)
        return json.loads(r.stdout) if ok else r.stderr
    def fixture(self,stage):
        roles,checks=m.STAGES[stage]; a={}
        for role,n in roles.items():
            a[role]=[]
            for i in range(n):
                p=self.root/f"{stage}-{role}-{i}";p.write_bytes(f"fixture {stage}/{role}/{i}".encode());a[role].append(str(p))
        if stage in ("G4","G5","G6"):
            Path(a["eye_report"][0]).write_text(json.dumps(matrix_report(m.digest(Path(a["blend"][0])))))
        return {"stage":stage,"status":"PASS","notes":"SYNTHETIC TEST ONLY","artifacts":a,"checks":dict.fromkeys(checks,True)}
    def submit(self,qa,ok=True):
        p=self.root/"qa.json";p.write_text(json.dumps(qa))
        return self.cmd("record","--run",self.run,"--stage",qa["stage"],"--qa",p,ok=ok)
    def until(self,s):
        for stage in m.ORDER[:m.ORDER.index(s)]: self.submit(self.fixture(stage))
    def test_prompts(self):
        p=m.load(self.run/"dot-headflow-prompts.json")
        self.assertEqual(len(p),21); self.assertEqual(len({x["id"] for x in p}),21)
        self.assertEqual([sum(x["kind"]==k for x in p) for k in ("color","bald-gray","hair-gray")],[8,8,5])
        self.assertTrue(all("approved_color_anchor" in x["inputs"] and not x["geometry_evidence"] and x["output_name"].startswith("dot-") for x in p))
        self.assertTrue(all(x["output_name"].startswith("antigravity-") for x in m.prompts("Test","antigravity")))
    def test_bilingual_prompts(self):
        en=m.prompts("Sample","dot","en");zh=m.prompts("Sample","dot","zh-TW")
        self.assertEqual([x["id"] for x in en],[x["id"] for x in zh])
        self.assertEqual(len(en),21)
        self.assertTrue(all(x["language"]=="en" and "approved color reference" in x["prompt"] for x in en))
        self.assertTrue(all(x["language"]=="zh-TW" and "彩色參考圖" in x["prompt"] for x in zh))
        self.assertTrue(all(x["inputs"]==y["inputs"] for x,y in zip(en,zh)))
    def test_offline_demo_both_languages(self):
        demo=SCRIPT.resolve().parents[1]/"examples/dot-first-run.py"
        for lang in ("en","zh-TW"):
            out=self.root/f"demo-{lang}"
            r=subprocess.run([sys.executable,str(demo),"--run",str(out),"--language",lang],capture_output=True,text=True)
            self.assertEqual(r.returncode,0,r.stderr)
            x=json.loads(r.stdout)
            self.assertTrue(x["demo_only"])
            self.assertEqual((x["prompts"],x["next"],x["passed"]),(21,"R0",[]))
            self.assertEqual(x["prompt_example"]["language"],lang)
            qa=m.load(out/"dot-r0-template.json")
            self.assertEqual(qa["status"],"FAIL")
            self.assertTrue(all(v is False for v in qa["checks"].values()))
            self.assertTrue((out/"dot-synthetic-swatch-not-a-character.png").read_bytes().startswith(b"\x89PNG"))
    def test_demo_refuses_overwrite(self):
        demo=SCRIPT.resolve().parents[1]/"examples/dot-first-run.py"
        before=(self.run/"dot-headflow-state.json").read_bytes()
        r=subprocess.run([sys.executable,str(demo),"--run",str(self.run)],capture_output=True,text=True)
        self.assertNotEqual(r.returncode,0)
        self.assertEqual((self.run/"dot-headflow-state.json").read_bytes(),before)
    def test_no_skip(self): self.submit(self.fixture("G1"),ok=False)
    def test_missing_checks(self):
        q=self.fixture("R0");q["checks"]["identity_locked"]=False;self.submit(q,ok=False)
    def test_duplicates(self):
        self.until("R1");q=self.fixture("R1");q["artifacts"]["color_views"]=[q["artifacts"]["color_views"][0]]*8;self.submit(q,ok=False)
    def test_modified_evidence(self):
        q=self.fixture("R0");self.submit(q);Path(q["artifacts"]["color_anchor"][0]).write_text("changed")
        self.cmd("next","--run",self.run,ok=False)
    def test_failure_stop(self):
        q={"stage":"R0","status":"FAIL","notes":"synthetic failure"}
        for _ in range(3): out=self.submit(q)
        self.assertEqual(out["status"],"STOP")
        self.submit(self.fixture("R0"),ok=False)
    def test_wrong_sha(self):
        self.until("G4");q=self.fixture("G4");Path(q["artifacts"]["eye_report"][0]).write_text(json.dumps(matrix_report("wrong")))
        self.submit(q,ok=False)
    def test_false_pass_empty_case(self):
        self.until("G4");q=self.fixture("G4");p=Path(q["artifacts"]["eye_report"][0]);r=m.load(p)
        r["audit"]["eyeball_clearance_matrix"]["look_right"]["blink_0.50"]["lid_margin_R"]["total_verts"]=0;p.write_text(json.dumps(r));self.submit(q,ok=False)
    def test_penetration(self):
        self.until("G4");q=self.fixture("G4");p=Path(q["artifacts"]["eye_report"][0]);r=m.load(p)
        r["audit"]["eyeball_clearance_matrix"]["look_right"]["blink_0.50"]["orbital_all_R"]["min_clearance_bu"]=-.0007;p.write_text(json.dumps(r));self.submit(q,ok=False)
    def test_end_to_end_gate(self):
        for stage in m.ORDER: self.submit(self.fixture(stage))
        self.assertEqual(self.cmd("next","--run",self.run)["status"],"COMPLETE")
        self.assertEqual(len(m.load(self.run/"dot-headflow-state.json")["passed"]),10)
if __name__=="__main__":unittest.main(verbosity=2)
