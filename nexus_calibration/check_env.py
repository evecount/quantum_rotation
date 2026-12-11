"""Report local SDK versions. Never reads credential values.

Live workspace backend IDs and quotas require the account owner's
authenticated Nexus session and a verified qnexus devices API call;
that adapter is intentionally not guessed here.
"""
import importlib.metadata as m, json, os, sys
PACKAGES=["qnexus","pytket","guppylang","selene-sim","aqora","scipy","numpy"]
def versions():
    out={}
    for p in PACKAGES:
        try: out[p]=m.version(p)
        except m.PackageNotFoundError: out[p]=None
    return out
if __name__=="__main__":
    print(json.dumps({"sdk_versions":versions(),"backend_id":None,"quotas":None},indent=2))
    if "--live" in sys.argv:
        print("BLOCKED: live backend/quota check needs the account owner's authenticated Nexus session; no credentials were read and no backend is claimed.",file=sys.stderr); raise SystemExit(2)
