"""Commonsを検索して候補一覧(id 題名)を出す: python ref_search.py 語1 語2 ..."""
import sys, json, subprocess, urllib.parse, concurrent.futures as cf
def q(w):
    u = "https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(dict(action="query", list="search", srsearch=w, srnamespace=6, srlimit=14, format="json"))
    r = subprocess.run(["curl", "-sS", "-m", "25", "--retry", "2", "-A", "hakone-3d-builder/1.0", u], capture_output=True).stdout
    try: return w, [(x["pageid"], x["title"][5:]) for x in json.loads(r)["query"]["search"]]
    except Exception as e: return w, [(0, str(e))]
for w, L in cf.ThreadPoolExecutor(1).map(q, sys.argv[1:]): print("##", w); [print("  ", *x) for x in L]
