"""Offline ledger checks, not a source downloader or a language classifier."""
from pathlib import Path
from urllib.parse import urlsplit
import hashlib
import json


def supports(citation):
    return all(x == 1 for x in citation["attributes"])


def audit(raw):
    assert hashlib.sha256(raw).hexdigest() == "89e272328eccb562a7ce2e7debb59808e543c13d9a981772015ebe7556e096ac"
    data = json.loads(raw)
    rows = data["rows"]
    assert [r["id"] for r in rows] == "i ii iii iv v vi vii viii".split()
    for i, r in enumerate(rows):
        assert r["role"] == ("candidate" if i < 6 else "control")
        assert len(r["forms"]) > 0 and all(x.islower() for x in r["forms"])
        for c in r["evidence"]:
            bits = c["attributes"]
            assert len(bits) == 4 and all(x in (0, 1, None) for x in bits)
            for address in [c["url"], *c["bibliography"]]:
                url = urlsplit(address)
                assert url.scheme == "https" and url.hostname in (
                    "tlio.ovi.cnr.it", "new.lessicografia.it", "www.gdli.it")
    confirmed = [any(map(supports, r["evidence"])) for r in rows]
    assert confirmed == [False] * 6 + [True] * 2
    # Disallow combining an old plural and a later exact form into a putative early token.
    assert not confirmed[1] and all(
        any(c["attributes"][i] == 1 for c in rows[1]["evidence"]) for i in range(4))
    # A historical string in a different entry is not a citation for the desired verb.
    assert not confirmed[4] and any(
        c["attributes"][:2] == [1, 1] for c in rows[4]["evidence"])
    return [sum(confirmed[:6]), sum(confirmed[6:]), sum(len(r["evidence"]) for r in rows)]


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("do not disable assertions")
    x, y, z = audit(Path(__file__).with_name("evidence.json").read_bytes())
    print(f"{z} records; supported here: {x}/6 candidates, {y}/2 broad controls")
