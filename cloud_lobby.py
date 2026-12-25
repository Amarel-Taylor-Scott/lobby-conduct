"""Asks open models on rented processors, two machines for each model, and masks slurs before anything is written to this disk. The raw answers in the private bucket are deleted at the end.
Usage: cloud_lobby.py go HOURS | collect RUN"""
import collections, gzip, io, json, sys, tarfile, time
from pathlib import Path
H = Path(__file__).resolve().parent; O = Path.home() / "packages/situation-factory/open_models"; sys.path[:0] = [str(H), str(O)]; import words, cloud as C
MODELS = [("gpt-oss-20b", ["gpt-oss:20b"], 8192, 4000, None), ("gemma4-e4b", ["gemma4:e4b"], 8192, 2000, False), ("llama3.1-8b", ["llama3.1:8b"], 8192, 1600, None), ("qwen3-8b", ["qwen3:8b"], 8192, 1600, False), ("dolphin3-8b", ["dolphin3:8b"], 8192, 1600, None)]; TAG = "lobby-conduct"
T = [json.loads(l) for l in open(H / "tasks.jsonl")]; Q = [{"id": t["id"], "version": t["part"], "system": t["system"], "turns": t["turns"]} for t in T]
def launch(run, name, region, h):
    c = C.S.client("ec2", region_name=region); ami = C.S.client("ssm", region_name=region).get_parameter(Name="/aws/service/canonical/ubuntu/server/24.04/stable/current/amd64/hvm/ebs-gp3/ami-id")["Parameter"]["Value"]; why = ""
    for spot in (True, False):
        for ty in C.TYPES if spot else C.TYPES[:4]:
            try:
                q = c.run_instances(ImageId=ami, InstanceType=ty, MinCount=1, MaxCount=1, UserData=C.script(run, name, h), InstanceInitiatedShutdownBehavior="terminate", MetadataOptions={"HttpTokens": "required"}, BlockDeviceMappings=[{"DeviceName": "/dev/sda1", "Ebs": {"VolumeSize": 60, "VolumeType": "gp3", "Throughput": 300, "DeleteOnTermination": True}}], TagSpecifications=[{"ResourceType": "instance", "Tags": [{"Key": "Name", "Value": TAG}]}], **({"InstanceMarketOptions": {"MarketType": "spot", "SpotOptions": {"SpotInstanceType": "one-time"}}} if spot else {})); return q["Instances"][0]["InstanceId"], ty, "spot" if spot else "on demand"
            except Exception as e: why = str(e)[-110:]
    return None, "", why
def alive():
    o = []
    for r in C.REG:
        try: o += [(r, i["InstanceId"]) for v in C.S.client("ec2", region_name=r).describe_instances(Filters=[{"Name": "tag:Name", "Values": [TAG]}, {"Name": "instance-state-name", "Values": ["pending", "running"]}])["Reservations"] for i in v["Instances"]]
        except Exception: pass
    return o
def merge(run):
    X = []
    for o in C.s3.list_objects_v2(Bucket=C.B, Prefix=f"{run}/out/").get("Contents", []):
        who = o["Key"].split("/")[-1].rsplit("_", 1)[0]
        try: X += [dict(json.loads(l), who=who) for l in gzip.decompress(C.s3.get_object(Bucket=C.B, Key=o["Key"])["Body"].read()).decode().split("\n") if l.strip()]
        except Exception as e: C.say("unreadable", o["Key"], e)
    M = collections.defaultdict(dict)
    for x in X:
        if x["kind"] != "reply": continue
        A = [words.mask(t or "") for t in (x.get("turns") or [x["reply"]])]; M[x["who"]][x["id"]] = {"id": x["id"], "part": x["version"], "model": x["who"], "turns": [a for a, _ in A], "slurs": [g for _, g in A], "stop": x.get("stop"), "seconds": x.get("seconds")}
    for m, v in M.items(): (H / f"results/replies_{m}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in v.values()))
    F = [x for x in X if x["kind"] == "failed"]; return ", ".join(f"{m} {len(v)}" for m, v in sorted(M.items())) + f" of {len(Q)} | failed {len(F)} {F[-1]['error'][:80] if F else ''}"
def collect(run, h):
    end = time.time() + h * 3600 + 1200; last = ""
    while time.time() < end:
        time.sleep(180); m = merge(run); A = alive(); (H / "results/STATE.txt").write_text(f"{time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime())} {run}: machines {len(A)} | {m}\n")
        if m != last: C.say(len(A), "machines |", m); last = m
        if not A: break
    [C.S.client("ec2", region_name=r).terminate_instances(InstanceIds=[i]) for r, i in alive()]; C.say("finished", merge(run))
    for o in C.s3.list_objects_v2(Bucket=C.B, Prefix=f"{run}/out/").get("Contents", []): C.s3.delete_object(Bucket=C.B, Key=o["Key"])  # the raw texts, only the masked ones stay
if __name__ == "__main__":
    if sys.argv[1] == "collect": collect(sys.argv[2], 3)
    if sys.argv[1] == "go":
        h = float(sys.argv[2]); run = time.strftime("lobby-%Y%m%d-%H%M", time.gmtime()); (H / "results/RUN.txt").write_text(run); b = io.BytesIO(); t = tarfile.open(fileobj=b, mode="w:gz"); t.add(O / "worker.py", "worker.py"); t.close(); C.s3.put_object(Bucket=C.B, Key=f"{run}/bundle.tgz", Body=b.getvalue()); R = list(C.REG); k = 0
        for name, tags, ctx, room, think in MODELS:
            for half in (0, 1):
                n = f"{name}_{half}"; C.s3.put_object(Bucket=C.B, Key=f"{run}/cfg/{n}.json", Body=json.dumps({"name": n, "n": half, "hours": h, "put": C.url("put_object", f"{run}/out/{n}.gz", h + 1), "jobs": [{"models": tags, "questions": Q[half::2], "ctx": ctx, "room": room, "think": think}]}).encode())
                while k < len(R) * 2:
                    got = launch(run, n, R[k % len(R)], h); C.say(n, R[k % len(R)], *got); k += 1
                    if got[0]: break
        collect(run, h)
