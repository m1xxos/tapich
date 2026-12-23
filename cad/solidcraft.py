"""Create a native assembly and a two-button motion study from a Tapich STEP."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
CLI = os.environ.get("SOLIDCRAFT_CLI", "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli")
STUDY = "Page turns"


def build(name):
    target = "tapich-round-bear" if name=="tapich-bear" else name.replace("tapich","tapich-edge")
    with subprocess.Popen([CLI, "mcp", "--headless", "--allow-path", str(ROOT)],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True) as server:
        serial = 0

        def rpc(method, params, notify=False):
            nonlocal serial
            serial += 1
            msg = {"jsonrpc": "2.0", "method": method, "params": params}
            if not notify:
                msg["id"] = serial
            print(json.dumps(msg), file=server.stdin, flush=True)
            if notify:
                return
            for line in server.stdout:
                reply = json.loads(line)
                if reply.get("id") == serial:
                    if "error" in reply:
                        raise RuntimeError(reply["error"])
                    return reply["result"]
            raise RuntimeError("MCP server stopped")

        def tool(name, **args):
            reply = rpc("tools/call", {"name": name, "arguments": args})
            text = reply["content"][0]["text"]
            if reply.get("isError"):
                raise RuntimeError(text)
            return json.loads(text)

        def cmd(action, **params):
            result = tool("call_command", id=action, params=params)
            if result.get("errors") or result.get("conflicts"):
                raise RuntimeError((action, result))
            return result

        info = rpc("initialize", dict(protocolVersion="2025-06-18", capabilities={},
                                      clientInfo=dict(name="Tapich", version="1")))
        rpc("notifications/initialized", {}, notify=True)
        assert not tool("inspect_design", measure=False, sketches=False)["bodies"]
        out = ROOT / "models/solidcraft"
        out.mkdir(exist_ok=True)
        cmd("doc.open", path=str(ROOT / f"models/step/{name}.step"))
        listing = cmd("component.list", compact=True, bodies=True)
        occ = {i["name"]: i["occurrences"][0]["id"] for i in listing["components"] if i["bodies"]}
        assert len(occ) == 20
        cmd("component.unlock", component=listing["active"])
        cmd("occurrence.ground", occurrence=occ["Shell"], grounded=True)
        stationary = [v for k,v in occ.items() if not k.startswith(("Key","Stem"))]
        cmd("joint.rigid_group", occurrences=stationary)
        for i, x in enumerate((-10.2,10.2)):
            key = occ[f"Key{i}"]
            cmd("joint.rigid_group", occurrences=[key,occ[f"Stem{i}"]])
            cmd("joint.as_built", type="slider", a=occ["Plate"], b=key,
                at=dict(occurrence=occ["Plate"],point=[x,0,21.8],z=[0,0,-1]),
                name=["Next","Previous"][i], limits=[[0,4]])
        assert not cmd("joint.list")["floating"]
        cmd("motion.study", name=STUDY, steps=16, keys=[
            dict(joint="Next", points=[[0,0],[4,4],[8,0],[16,0]]),
            dict(joint="Previous", points=[[0,0],[8,0],[12,4],[16,0]])])
        fit = cmd("inspect.interference")
        assert fit["checked"] == len(occ) and not fit["count"] and not fit["pairs_not_checked"], fit
        motion = cmd("motion.interference", study=STUDY, samples=17, budget_s=180)
        assert motion["clear"] and not motion["truncated"] and motion["samples"] == 17, motion
        strokes = {}
        for step in (0,4,8,12,16):
            poses = cmd("motion.play", study=STUDY, step=step)["positions"]
            xyz = {r["occurrence"]:r["pose"]["origin"] for r in poses}
            for i in (0,1):
                assert xyz[f"Key{i}"] == xyz[f"Stem{i}"] == [0,0,-4 if step==4+8*i else 0]
            strokes[step] = [xyz[k][2] for k in ("Key0","Key1")]
        cmd("file.save_as", path=str(out/f"{target}.scasm"))
        report = dict(solidcraft=info["serverInfo"]["version"], components=list(occ),
                      static_interferences=fit["count"], motion=motion, key_z_mm=strokes)
        (out/f"{target}-checks.json").write_text(json.dumps(report,indent=2)+"\n")
        print(name, motion)


if __name__ == "__main__":
    for variant in sys.argv[1:] or ("tapich","tapich-plain","tapich-bear"):
        if variant not in ("tapich","tapich-plain","tapich-bear"):
            raise ValueError(variant)
        build(variant)
