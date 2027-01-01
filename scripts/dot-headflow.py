#!/usr/bin/env python3
"""Offline prompt builder and evidence-gated agent workflow. Never invokes providers or deletes assets."""
import argparse, hashlib, json, math, os, sys
from pathlib import Path

VIEWS = {
    "front": "嚴格正面，頭部不傾斜，兩眼同高，完整頭頂、雙耳、下巴與頸部。",
    "face-left-45": "相機於正面水平轉至約45°，鼻尖朝畫面左方，完整近側臉與耳。",
    "face-right-45": "相機於另一側水平轉至約45°，鼻尖朝畫面右方，完整近側臉與耳。",
    "face-left-90": "嚴格90°側面，鼻尖朝畫面左方，完整頭顱與耳，避免看見遠側眼。",
    "face-right-90": "嚴格90°另一側面，鼻尖朝畫面右方，完整頭顱與耳，避免看見遠側眼。",
    "back": "嚴格180°正背面，完整後腦、雙耳位置、頸部，不出現五官。",
    "low": "由正前方下方仰視約15–20°，完整下巴與鼻底、頸部，不改頭型或表情。",
    "high": "由正前方上方俯視約15–20°，完整頭頂與額頭，不改頭型或表情。",
}
VIEWS_EN = {
    "front": "Strict front view, level eyes, upright head, complete crown, ears, chin, and neck.",
    "face-left-45": "Approximately 45 degrees from front, nose pointing screen-left, complete near side and ear.",
    "face-right-45": "Approximately 45 degrees toward the opposite side, nose pointing screen-right, complete near side and ear.",
    "face-left-90": "Strict 90-degree profile, nose pointing screen-left, show the near eye and ear, complete cranium.",
    "face-right-90": "Strict opposite 90-degree profile, nose pointing screen-right, show the near eye and ear, complete cranium.",
    "back": "Strict rear 180-degree view, complete skull, both ear locations and neck, no facial features.",
    "low": "From the front, looking up about 15–20 degrees, show the chin and nose base; preserve head shape and expression.",
    "high": "From the front, looking down about 15–20 degrees, show crown and forehead; preserve head shape and expression.",
}
COMMON_EN = ("Show only the same character. Preserve facial proportions, head shape, eyelids, iris, pupil, brows, "
             "nose wings, closed lip line, ears, chin and neck. Neutral expression, same scale, centered complete head and neck, "
             "single character per image, 2048×2048 or highest common size; orthographic or 85 mm long-lens look, "
             "fixed mid-gray background and soft neutral studio lighting. No identity drift, beautification, expression change, "
             "cropping, collage, watermark, text, props, or added accessories.")
HAIR = ("front","face-left-45","face-left-90","face-right-90","back")
COMMON = ("只呈現同一角色，固定五官比例、臉型、眼皮、虹膜瞳孔、眉、鼻翼、閉合唇線、耳、下巴及頸部。"
          "中性表情、同一尺度、居中完整頭頸，單張單角色、2048×2048（或相同最高尺寸），"
          "正交或85mm長焦感，固定中灰背景、柔和中性工作室光。禁止改身份、過度美化、變更表情、"
          "裁切、拼貼、文字浮水印、道具或額外飾品。")
STAGES = {
    "R0": ({"color_anchor":1,"source_index":1},["identity_locked","source_rights_checked","tool_and_cost_preflight"]),
    "R1": ({"color_views":8,"reference_index":1},["same_identity","same_color_style","view_coverage","conflicts_recorded"]),
    "R2": ({"bald_gray_views":8,"hair_gray_views":5,"reference_index":1},["bald_front_locked","hair_anchor_locked","derived_not_measured_geometry","view_conflicts_resolved","no_crop"]),
    "G0": ({"measurements":1,"cameras":1,"comparison":1},["mcp_gui_verified","bpy_verified","coordinate_convention","camera_pose_uncertainty","landmark_validation"]),
    "G1": ({"blend":1,"comparison":1,"topology_report":1},["editable_mesh","silhouette_pass","shape_visual_pass","boundaries_explained"]),
    "G2": ({"blend":1,"comparison":1,"eye_report":1},["independent_eyes","lid_topology","blink_controls","brow_iris_presence","visual_check"]),
    "G3": ({"blend":1,"comparison":1,"topology_report":1},["nose_lip_ear_geometry","eye_regression_check","mouth_scope_documented","shape_visual_pass"]),
    "G4": ({"blend":1,"views":8,"comparison":1,"eye_report":1,"holdout_report":1,"topology_uv_report":1},["same_angle_visual_pass","closed_lids","no_exposed_eyeball","eye_vertex_and_face_check","uv_boundary_check","required_user_approval_or_autonomous_visual_pass"]),
    "G5": ({"blend":1,"hair_views":5,"eye_report":1,"hair_lash_report":1},["hair_separate","hair_style_locked","hair_clearance","lash_follows_lid","eye_regression_check"]),
    "G6": ({"blend":1,"views":8,"eye_report":1,"holdout_report":1,"archive_manifest":1,"handoff":1},["reopened","editable_head","head_controls_verified","hair_and_lash_verified","no_missing_dependencies","cloud_verified","local_cleanup_verified","limitations_recorded"]),
}
ORDER = list(STAGES)

def digest(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda:f.read(1024*1024),b""): h.update(b)
    return h.hexdigest()

def evidence_file(path):
    p=Path(path).expanduser().resolve(strict=True)
    if not p.is_file() or p.stat().st_size<=0: raise ValueError(f"Missing/empty file: {p}")
    return {"path":str(p),"bytes":p.stat().st_size,"sha256":digest(p)}

def write_json(path,obj,exclusive=False):
    if exclusive and path.exists(): raise ValueError(f"Refusing overwrite: {path}")
    tmp=path.with_name(path.name+".tmp")
    with tmp.open("w",encoding="utf-8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)
        f.write("\n")
    os.replace(tmp,path)

def load(path):
    return json.loads(path.read_text(encoding="utf-8"))

def prompts(character, provider='dot', language='zh-TW'):
    result=[]
    for kind,views in [("color",list(VIEWS)),("bald-gray",list(VIEWS)),("hair-gray",list(HAIR))]:
        for view in views:
            if kind=="color":
                inputs=["approved_color_anchor"]
                style="保留彩色錨點的膚色、眼睛顏色、髮色、髮束、分線與原有造型，不新增妝容或光效。"
            elif kind=="bald-gray":
                inputs=["approved_color_anchor",f"color-{view}"]
                style=("轉成單一中灰黏土雕塑，移除所有頭髮和頭飾、完整露出頭顱，保留五官實體形狀、眉毛微浮雕、"
                       "眼皮厚度、虹膜與瞳孔雕刻、鼻唇耳原比例，無彩色貼圖、強反光或妝容。不得把去髮變成改臉。")
            else:
                inputs=["approved_color_anchor","bald-gray-front","color-"+view]
                style=("轉為中灰公仔雕塑，保留原髮型與頭顱相對位置、髮際線、分線、外輪廓、髮量、髮束方向、側鬢與髮尾高度。"
                       "展示有髮的頭部，非漂浮髮帽；不得更改髮型或五官。")
            if language == "en":
                styles = {
                    "color": "Preserve the approved palette, skin, iris color, hair color, part, strand groups and silhouette. No added makeup or light effects.",
                    "bald-gray": "Convert to uniform mid-gray clay. Remove scalp hair and accessories, expose the complete skull, retain the same facial geometry, brow relief, lid thickness, iris/pupil relief, nose, lips and ears. No color textures, strong specular effects or makeup. Hair removal must not change the face.",
                    "hair-gray": "Convert to neutral sculpted clay. Keep the original hairstyle attached to the same head, preserving hairline, part, silhouette, volume, strand/group flow, temple locks and tip height. Not a floating hair cap. Do not change facial features or hair design.",
                }
                prompt = f"Use the approved color reference as the sole character design anchor for the stylized 3D doll {character}. {COMMON_EN} {styles[kind]} {VIEWS_EN[view]}"
            else:
                prompt = f"以核准的彩色參考圖為唯一角色錨點，製作「{character}」3D Doll 公仔造型參考。{COMMON}{style}{VIEWS[view]}"
            result.append({"id":f"{kind}-{view}","kind":kind,"view":view,"inputs":inputs,
              "prompt":prompt,"language":language,
              "output_name":f"{provider}-{kind}-{view}.png","geometry_evidence":False})
    return result

def find_next(state):
    for s in ORDER:
        if s not in state["passed"]: return s
    return None

def check_history(state):
    for stage,record in state["passed"].items():
        for role,items in record["artifacts"].items():
            for e in items:
                if evidence_file(e["path"])!=e: raise ValueError(f"Evidence changed: {stage}/{role}; create new revision and revalidate")
    if evidence_file(state["source"]["path"])!=state["source"]: raise ValueError("Source anchor changed")

def eye_report(report, blendsha):
    """Accept the documented normalized audit format. Fails closed."""
    if report.get("blend_sha256")!=blendsha: raise ValueError("Eye report does not match current blend SHA")
    audit=report["audit"]; summary=audit["eyeball_clearance_summary"]
    if summary["states_tested"]<25 or summary["eval_subsurf_level"]<1: raise ValueError("Insufficient evaluated states/subsurf")
    tol=audit["tolerances_bu"]["actual_penetration_lt"]
    if not isinstance(tol,(float,int)) or not math.isfinite(tol) or not (-0.0005<=tol<=0): raise ValueError("Unsafe or missing penetration tolerance")
    matrix=audit["eyeball_clearance_matrix"]
    if len(matrix)<5: raise ValueError("Insufficient gaze states")
    if not all(g in matrix for g in ("neutral","look_left","look_right","look_up","look_down")): raise ValueError("Missing gaze state")
    count=0
    for gaze,cases in matrix.items():
        for b in ("blink_0.00","blink_0.25","blink_0.50","blink_0.75","blink_1.00"):
            case=cases[b]
            for role in ("lid_margin_L","lid_margin_R","orbital_all_L","orbital_all_R"):
                x=case[role]; m=x["min_clearance_bu"]
                if x["total_verts"]<=0 or x["penetration_verts"]!=0 or isinstance(m,bool) or not isinstance(m,(int,float)) or not math.isfinite(m) or m<tol:
                    raise ValueError(f"Clearance fail: {gaze}/{b}/{role}")
            count+=1
    if count<25: raise ValueError("Matrix too small")
    return count

def init(args):
    run=Path(args.run).expanduser().resolve(); run.mkdir(parents=True,exist_ok=True)
    source=evidence_file(args.anchor)
    if (run/"dot-headflow-state.json").exists(): raise ValueError("Run already exists; use next or a new revision directory")
    state={"schema":1,"character":args.character,"provider":args.provider,"language":args.language,"source":source,"passed":{},"attempts":{}}
    write_json(run/"dot-headflow-prompts.json",prompts(args.character,args.provider,args.language),exclusive=True)
    write_json(run/"dot-headflow-state.json",state,exclusive=True)
    return {"next":"R0","prompt_count":21,"run":str(run)}

def record(args):
    run=Path(args.run).expanduser().resolve()
    p=run/"dot-headflow-state.json"; state=load(p); check_history(state)
    stage=find_next(state)
    if stage!=args.stage: raise ValueError(f"Expected {stage}, not {args.stage}")
    if state["attempts"].get(stage,0)>=3: raise ValueError("3 recorded failures; stop and create new reviewed run, do not relax thresholds")
    qa=load(Path(args.qa).expanduser())
    if qa.get("stage")!=stage: raise ValueError("Evidence stage mismatch")
    if qa.get("status")=="FAIL":
        if not str(qa.get("notes","")).strip(): raise ValueError("Explain failure")
        state["attempts"][stage]=state["attempts"].get(stage,0)+1
        write_json(run/f"dot-headflow-{stage}-failure-{state['attempts'][stage]}.json",qa,exclusive=True)
        write_json(p,state)
        return {"next":stage,"status":"STOP" if state["attempts"][stage]>=3 else "RETRY","attempts":state["attempts"][stage]}
    if qa.get("status")!="PASS": raise ValueError("Only explicit PASS/FAIL")
    role_counts, checks=STAGES[stage]
    if not str(qa.get("notes","")).strip(): raise ValueError("Document observations, limitations and actual tool")
    if any(qa.get("checks",{}).get(c) is not True for c in checks): raise ValueError("Missing or failed check; cannot pass")
    artifacts={}
    for role,n in role_counts.items():
        paths=qa.get("artifacts",{}).get(role,[])
        if not isinstance(paths,list) or len(paths)<n: raise ValueError(f"{role} requires >= {n} files")
        artifacts[role]=[evidence_file(path) for path in paths]
        if len({a["sha256"] for a in artifacts[role]})<n: raise ValueError(f"{role}: duplicate evidence")
    if stage in ("G4","G5","G6"):
        eye_report(load(Path(artifacts["eye_report"][0]["path"])),artifacts["blend"][0]["sha256"])
    # QA notes and artifact hashes are auditable; a human/agent must actually inspect geometry and imagery.
    state["passed"][stage]={"artifacts":artifacts,"checks":qa["checks"],"notes":qa["notes"]}
    write_json(p,state)
    return {"passed":stage,"next":find_next(state),"status":"COMPLETE" if not find_next(state) else "PASS"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="command",required=True)
    i=sub.add_parser("init");i.add_argument("--run",required=True);i.add_argument("--anchor",required=True);i.add_argument("--character",required=True);i.add_argument("--provider",choices=("dot","antigravity","codex","opencode"),default="dot");i.add_argument("--language",choices=("en","zh-TW"),default="en")
    n=sub.add_parser("next");n.add_argument("--run",required=True)
    q=sub.add_parser("template");q.add_argument("--stage",choices=ORDER,required=True)
    r=sub.add_parser("record");r.add_argument("--run",required=True);r.add_argument("--stage",choices=ORDER,required=True);r.add_argument("--qa",required=True)
    a=p.parse_args()
    try:
        if a.command=="init": out=init(a)
        elif a.command=="record": out=record(a)
        elif a.command=="template":
            roles,checks=STAGES[a.stage];out={"stage":a.stage,"status":"FAIL","notes":"","checks":{k:False for k in checks},"artifacts":{k:[] for k in roles},"minimum_counts":roles}
        else:
            st=load(Path(a.run).expanduser()/"dot-headflow-state.json");check_history(st); nxt=find_next(st)
            out={"next":nxt,"status":"COMPLETE" if nxt is None else ("STOP" if st["attempts"].get(nxt,0)>=3 else "READY"),"attempts":st["attempts"].get(nxt,0),"passed":list(st["passed"])}
        print(json.dumps(out,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError) as e:
        print(f"BLOCKED: {e}",file=sys.stderr);return 1
    return 0
if __name__=="__main__": sys.exit(main())
