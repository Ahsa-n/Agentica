"""
Knowledge-base retrieval benchmark (no chat model involved).

    python tests/kb_eval.py                 # index the fixture KB, compare configurations, report on TEST
    python tests/kb_eval.py --tune          # sweep the "not found" threshold and margin on DEV only
    python tests/kb_eval.py --rerankers     # compare every reranker in kb.RERANKERS (downloads them)
    python tests/kb_eval.py --reuse         # skip re-indexing if tests/.tmp_kb/kb.db exists

The corpus is tests/fixtures/kb/src (24 IT procedures) built into MD / TXT / HTML / DOCX / PDF files.
Each question is labelled with the (document, section) that answers it; [] = the knowledge base does not
answer it (the system must say so). Questions are written in different words from the documents.
DEV is used for tuning; TEST is never used for tuning, so its numbers are the honest ones.

Metrics (parent = a document section, which is what the model reads)
  R@k        a gold section is among the top k ranked sections
  MRR        mean reciprocal rank of the first gold section
  nDCG@10    ranking quality with every acceptable section counted as relevant
  found      answerable questions for which the pipeline returned passages (not "not found")
  rejected   unanswerable questions for which it correctly returned nothing
  hit        answerable questions whose returned passages contain a gold section
  precision  share of returned passages that are gold
"""
from __future__ import annotations

import argparse
import math
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests" / "fixtures" / "kb"))

import kb as K          # noqa: E402
import build as B       # noqa: E402

TMP = ROOT / "tests" / ".tmp_kb"
DOCS = TMP / "docs"


def G(stem, sec):
    return (stem, sec)


WSR, IIS, NGX = "windows-service-recovery", "iis-web-server-runbook", "nginx-reverse-proxy"
DW, DL, BAK = "disk-space-windows", "disk-space-linux", "backup-and-restore-policy"
ACC, ON, OFF, VPN = "account-lockout-password-reset", "employee-onboarding", "employee-offboarding", "vpn-troubleshooting"
NET, DNS, PAT, SQL = "network-outage-escalation", "dns-dhcp-operations", "patch-management-policy", "sql-server-operations"
CPU, PRN, SEC, SSL = "high-cpu-memory-troubleshooting", "printer-support-guide", "security-incident-response", "ssl-certificate-renewal"
RDP, NTP, SSH, DOC = "remote-desktop-support", "time-synchronisation", "linux-ssh-access", "docker-container-operations"
EML, RAID = "email-support-procedures", "server-hardware-raid"
CON, FW = "it-team-contacts", "firewall-change-procedure"

ANSWERABLE = [
    ("a service set to automatic is stopped on one of our servers, how do we bring it back?", [G(WSR, "Restarting a stopped automatic")]),
    ("the service I started keeps dying again after a minute, what now?", [G(WSR, "crashes repeatedly")]),
    ("wuauserv won't start, it gives access denied 0x80070005", [G(WSR, "Windows Update service will not start")]),
    ("which services am I not allowed to restart without a change ticket?", [G(WSR, "Before you touch")]),
    ("the spooler service on the print server keeps crashing", [G(WSR, "Print Spooler"), G(PRN, "STUCK PRINT QUEUE")]),
    ("users get 'Service Unavailable' when they open the intranet", [G(IIS, "HTTP 503")]),
    ("how do I restart the whole IIS server safely?", [G(IIS, "Restarting IIS completely")]),
    ("the portal app pool stops again right after I recycle it", [G(IIS, "Recycling an application pool"), G(IIS, "HTTP 503")]),
    ("where are the IIS log files kept and for how long?", [G(IIS, "Quick facts")]),
    ("swap the expiring https cert on WEB-01", [G(IIS, "Replacing the HTTPS certificate"), G(SSL, "Installing the new certificate")]),
    ("the proxy is returning 502 errors to users", [G(NGX, "502 Bad Gateway")]),
    ("I changed an nginx site config, how do I apply it without dropping connections?", [G(NGX, "Applying a configuration change")]),
    ("nginx fails to start saying address already in use", [G(NGX, "down or will not start")]),
    ("customers are getting 429 too many requests from the portal", [G(NGX, "Rate limiting")]),
    ("where does nginx keep its tls keys?", [G(NGX, "File locations")]),
    ("the C drive on a windows server is almost full, what can I safely delete?", [G(DW, "Safe things to clean")]),
    ("can I delete pagefile.sys to get some space back?", [G(DW, "Never delete")]),
    ("cleanup didn't help, the data volume is still 90% used", [G(DW, "When cleanup is not enough"), G(DL, "ESCALATION")]),
    ("at what percentage do we alert on disk space for windows servers?", [G(DW, "Overview")]),
    ("df says the disk is full but the du numbers don't add up", [G(DL, "FINDING WHAT IS USING")]),
    ("the systemd journal is eating space on an ubuntu box", [G(DL, "CLEARING LOGS")]),
    ("writes fail with no space left on device but df -h shows free space", [G(DL, "INODES")]),
    ("can I prune docker volumes to free up disk?", [G(DL, "PACKAGE AND CONTAINER")]),
    ("how do I grow an LVM volume without downtime?", [G(DL, "ESCALATION")]),
    ("a user deleted a file from the file share yesterday, how can they get it back?", [G(BAK, "Restoring a file")]),
    ("how long do we keep monthly backups?", [G(BAK, "Retention")]),
    ("the backup job failed with a VSS writer error", [G(BAK, "backup job fails")]),
    ("when do the weekly full backups of the servers run?", [G(BAK, "Backup schedule")]),
    ("what's our recovery time objective for tier-1 systems?", [G(BAK, "Quarterly restore test")]),
    ("someone emailed asking me to reset their password, can I just do it?", [G(ACC, "Verifying the caller")]),
    ("a user keeps getting locked out every few minutes", [G(ACC, "Unlocking")]),
    ("how should I send a temporary password to the user?", [G(ACC, "Resetting a password")]),
    ("can I reset the password of svc-portal?", [G(ACC, "Service accounts")]),
    ("the user got a new phone and can't do MFA anymore", [G(ACC, "multi-factor")]),
    ("a new hire starts next week, when should their account be created?", [G(ON, "Timeline")]),
    ("the username john.smith is already taken for a new starter", [G(ON, "Creating the user account")]),
    ("which licence do warehouse staff get?", [G(ON, "Creating the user account")]),
    ("setting up a laptop for a new employee", [G(ON, "Preparing the laptop")]),
    ("a contractor needs an account for 3 months", [G(ON, "Contractors")]),
    ("an employee leaves on Friday, what do we do with their account?", [G(OFF, "last working day")]),
    ("what happens to a leaver's mailbox?", [G(OFF, "Mailbox and files")]),
    ("how do I remove company data from a departing employee's personal phone?", [G(OFF, "Collecting devices")]),
    ("when can we delete the account of someone who left?", [G(OFF, "After 90 days")]),
    ("vpn error 809 from a hotel", [G(VPN, "error 809")]),
    ("the vpn says certificate error 13801", [G(VPN, "Certificate errors")]),
    ("connected to the vpn but intranet pages won't load", [G(VPN, "internal sites do not open")]),
    ("the user never gets the authenticator push when connecting to vpn", [G(VPN, "MFA prompt")]),
    ("the vpn drops the connection after a long day of work", [G(VPN, "Slow connection")]),
    ("the whole office lost internet, what priority is that and how fast must we respond?", [G(NET, "Severity levels")]),
    ("what's our circuit ID with the internet provider?", [G(NET, "Contacting the internet provider")]),
    ("how often should we update staff during a major outage?", [G(NET, "Communicating with users")]),
    ("when is the post-incident review due?", [G(NET, "After the incident")]),
    ("everything is down at the site, what should I check first?", [G(NET, "First checks during a site outage")]),
    ("clients still resolve the old IP after I changed the DNS record", [G(DNS, "Flushing DNS")]),
    ("laptops are getting 169.254 addresses", [G(DNS, "DHCP scope is full")]),
    ("how do I give the new printer a fixed IP address?", [G(DNS, "DHCP reservations")]),
    ("old computer names still show up in DNS", [G(DNS, "Stale DNS")]),
    ("when do workstations get the monthly windows updates?", [G(PAT, "Monthly cycle")]),
    ("an update broke something, how do I uninstall it?", [G(PAT, "Rolling back")]),
    ("how fast must we patch an actively exploited critical vulnerability?", [G(PAT, "Critical and zero-day")]),
    ("can I patch both domain controllers at the same time?", [G(PAT, "Server reboots")]),
    ("how do I know if an ubuntu server needs a reboot after updates?", [G(PAT, "Linux servers")]),
    ("in what order should I restart the SQL services?", [G(SQL, "restart order")]),
    ("SQL error 9002, the log is full", [G(SQL, "Transaction log full")]),
    ("queries are hanging, I think something is blocking them", [G(SQL, "Blocking")]),
    ("tempdb ran out of space", [G(SQL, "tempdb")]),
    ("when does the nightly full database backup run?", [G(SQL, "Database backups")]),
    ("the server CPU is at 100% and it's an svchost process, how do I find the service?", [G(CPU, "Finding the cause on Windows")]),
    ("sqlservr.exe is using 90% of the memory, is that a problem?", [G(CPU, "Common causes")]),
    ("w3wp memory keeps growing all day", [G(CPU, "Common causes"), G(IIS, "Recycling an application pool")]),
    ("how do I check if the OOM killer killed something on linux?", [G(CPU, "Linux servers")]),
    ("what data should I collect before escalating a performance problem?", [G(CPU, "Collecting evidence")]),
    ("print jobs are stuck and won't delete", [G(PRN, "STUCK PRINT QUEUE")]),
    ("the printer shows offline but I can ping it", [G(PRN, "OFFLINE")]),
    ("how do I add a printer for a user in finance?", [G(PRN, "ADDING A PRINTER")]),
    ("scan to email stopped working after the printer got a new IP", [G(PRN, "SCAN TO EMAIL")]),
    ("a user wants to install the HP driver themselves", [G(PRN, "DRIVERS")]),
    ("I think a laptop has a virus, should I shut it down?", [G(SEC, "Suspected malware")]),
    ("files on the share got encrypted and there is a ransom note", [G(SEC, "Ransomware")]),
    ("a user clicked a link in a phishing email", [G(SEC, "phishing link")]),
    ("who must be told about a security incident and how fast?", [G(SEC, "Who to notify")]),
    ("how do I keep evidence after a breach?", [G(SEC, "Preserving evidence")]),
    ("how do I request a certificate from our internal CA?", [G(SSL, "Requesting an internal certificate")]),
    ("renew the Let's Encrypt cert on the proxy by hand", [G(SSL, "public website certificate")]),
    ("how can I check which certificate a server is presenting?", [G(SSL, "Verifying")]),
    ("how far in advance are we warned about expiring certificates?", [G(SSL, "Expiry monitoring")]),
    ("I can't RDP to a server, the connection fails", [G(RDP, "Connection fails")]),
    ("RDP error about CredSSP encryption oracle", [G(RDP, "NLA errors")]),
    ("the server says too many users are connected via remote desktop", [G(RDP, "Too many sessions")]),
    ("error: no remote desktop license servers available", [G(RDP, "licensing")]),
    ("can I RDP to servers directly from home?", [G(RDP, "Who may use")]),
    ("Kerberos sign-in errors and the clock seems off by several minutes", [G(NTP, "WHY IT MATTERS"), G(NTP, "WINDOWS MACHINE")]),
    ("w32tm shows Local CMOS Clock as the source", [G(NTP, "WINDOWS MACHINE")]),
    ("check the time sync on a linux server", [G(NTP, "CHRONY")]),
    ("which server syncs time with the internet?", [G(NTP, "TIME HIERARCHY")]),
    ("my IP got banned by fail2ban", [G(SSH, "Locked out")]),
    ("how do I get ssh access to the linux servers?", [G(SSH, "Requesting access")]),
    ("I edited sshd_config, what should I check before restarting?", [G(SSH, "sshd security settings")]),
    ("I edited a sudoers file for the automation account", [G(SSH, "Sudo rules")]),
    ("a container exited with code 137", [G(DOC, "keeps restarting")]),
    ("I changed the compose .env file but the container didn't pick it up", [G(DOC, "Restarting a container")]),
    ("roll back an application image update", [G(DOC, "Updating an application image")]),
    ("how do I see the logs of a container?", [G(DOC, "Checking container status")]),
    ("a user's mailbox hit the quota", [G(EML, "Mailbox is full")]),
    ("an important email from a customer never arrived", [G(EML, "not arriving")]),
    ("how do I release a message from quarantine?", [G(EML, "quarantined")]),
    ("does a shared mailbox need a licence?", [G(EML, "Shared mailboxes")]),
    ("how should staff report a suspicious email?", [G(EML, "Reporting phishing"), G(SEC, "phishing link")]),
    ("a disk LED turned amber on SQL-01", [G(RAID, "Recognising a failed disk"), G(RAID, "Replacing a failed disk")]),
    ("do I need to shut down the server to replace a failed drive?", [G(RAID, "Replacing a failed disk")]),
    ("can I reboot while the RAID array is rebuilding?", [G(RAID, "During a rebuild")]),
    ("can we send failed disks back to the vendor?", [G(RAID, "Warranty")]),
    # fact lookups in forms and tables (a different question type: short field values, not procedures)
    ("who is the backup owner?", [G(CON, "Team")]),
    ("who is our infrastructure lead?", [G(CON, "Team"), G(WSR, "Before you touch")]),
    ("what is the service desk email address?", [G(CON, "Service desk")]),
    ("who is the account manager at the internet provider?", [G(CON, "Vendors")]),
    ("which company supplies our server hardware?", [G(CON, "Vendors")]),
    ("what's the security lead's phone extension?", [G(CON, "Team"), G(SEC, "Who to notify")]),
    ("who is the data protection officer?", [G(CON, "Team")]),
    ("what number do I call outside service desk hours?", [G(CON, "Service desk")]),
    ("who must approve a firewall rule that allows inbound internet traffic?", [G(FW, "Requesting a rule change")]),
    ("what is the ISP's NOC phone number?", [G(NET, "Contacting the internet provider"), G(CON, "Vendors")]),
    ("who is the IT manager?", [G(CON, "Team")]),
    ("when is the service desk open?", [G(CON, "Service desk")]),
]

UNANSWERABLE = [
    "how do I configure VLAN trunking on the core switch?",
    "what's the guest wifi password?",
    "how do I set up a new SharePoint site for a team?",
    "how do I restart the apache web server?",
    "what are the steps to decommission an old server?",
    "how do I expand a Hyper-V virtual machine disk?",
    "what is our policy on personal USB drives?",
    "how do I order toner for the printers?",
    "MySQL replication lag on the reporting database",
    "kubernetes pod is stuck in CrashLoopBackOff",
    "how do I reset a Cisco IP phone?",
    "what's the process to buy new software licences?",
    "how do I restore a deleted Teams channel?",
    "configure BGP with the ISP",
    "how do I set up a new Wi-Fi access point?",
    "the CEO wants a new iPhone set up with email",
    "how do I install Office on a Mac?",
    "an AWS EC2 instance is unreachable",
    "what is the capital of France?",
    "hi there",
    "thanks, that fixed it",
    "what's the CPU usage right now?",
    "how much free space is on C: at the moment?",
    "show me the top processes by memory",
    "what's my IP address?",
    "explain what DNS is",
    "write a powershell script to list large files",
    "how do I create a GPO to map a network drive?",
    "what's the Oracle database backup procedure?",
    "is the spooler service running?",
    "who is the CEO of the company?",
    "what is the HR manager's phone number?",
    "who is the supervisor of the project?",
    "who is the account manager at our antivirus vendor?",
]

DEV = [q for i, q in enumerate(ANSWERABLE) if i % 2 == 0] + [(q, []) for i, q in enumerate(UNANSWERABLE) if i % 2 == 0]
TEST = [q for i, q in enumerate(ANSWERABLE) if i % 2 == 1] + [(q, []) for i, q in enumerate(UNANSWERABLE) if i % 2 == 1]


def is_gold(item: dict, gold) -> bool:
    stem = Path(item["file"]).stem
    return any(stem == g[0] and g[1].lower() in item["heading"].lower() for g in gold)


# ---------------------------------------------------------------------------- setup

def make_kb(reuse: bool, reranker) -> tuple[K.KnowledgeBase, float]:
    db = TMP / "kb.db"
    if not reuse:
        import shutil
        shutil.rmtree(TMP, ignore_errors=True)
    fresh = not db.exists()
    if fresh:
        B.build(DOCS)
    kb = K.KnowledgeBase(db, builtin_folder=DOCS, reranker=reranker, watch=False)
    t0 = time.time()
    kb.rescan()
    kb.drain()
    secs = time.time() - t0
    docs = kb.documents()
    bad = [d for d in docs if d["status"] != "indexed"]
    if bad:
        print("NOT INDEXED:", [(Path(d["path"]).name, d["status"], d["error"]) for d in bad])
    s = kb.summary()
    if fresh:
        print(f"indexed {s['indexed']} documents -> {s['sections']} sections, {s['chunks']} chunks in {secs:.1f}s")
    return kb, secs


# ---------------------------------------------------------------------------- metrics

def ranking_metrics(results: list[tuple[list[dict], list]]) -> dict:
    r1 = r3 = r5 = mrr = ndcg = 0.0
    n = 0
    for ranked, gold in results:
        if not gold:
            continue
        n += 1
        ranks = [i for i, it in enumerate(ranked) if is_gold(it, gold)]
        first = ranks[0] + 1 if ranks else None
        r1 += bool(first and first <= 1)
        r3 += bool(first and first <= 3)
        r5 += bool(first and first <= 5)
        mrr += 1 / first if first else 0
        dcg = sum(1 / math.log2(i + 2) for i in ranks if i < 10)
        ideal = sum(1 / math.log2(i + 2) for i in range(min(len(gold), 10)))
        ndcg += dcg / ideal if ideal else 0
    return {"R@1": r1 / n, "R@3": r3 / n, "R@5": r5 / n, "MRR": mrr / n, "nDCG@10": ndcg / n, "n": n}


def pipeline_metrics(runs: list[tuple[dict, list]], level: str = "any") -> dict:
    """level 'high': only high-confidence results count as found (what the agent injects on its own);
    'any': low-confidence results count too (what an explicit knowledge-base search returns)."""
    def got(r):
        return r["found"] and (level == "any" or r.get("level") == "high")
    ans = [(r, g) for r, g in runs if g]
    una = [(r, g) for r, g in runs if not g]
    found = sum(got(r) for r, _ in ans)
    hit = sum(got(r) and any(is_gold(x, g) for x in r["results"]) for r, g in ans)
    returned = [(x, g) for r, g in ans if got(r) for x in r["results"]]
    precision = sum(is_gold(x, g) for x, g in returned) / len(returned) if returned else 0
    rejected = sum(not got(r) for r, _ in una)
    lat = [r["timings"].get("total_ms", 0) for r, _ in runs]
    passages = [len(r["results"]) for r, _ in ans if got(r)]
    tokens = [sum(x["tokens"] for x in r["results"]) for r, _ in ans if got(r)]
    return {"found": found / len(ans), "hit": hit / len(ans), "precision": precision,
            "rejected": rejected / len(una) if una else 0, "passages": statistics.mean(passages) if passages else 0,
            "tokens": statistics.mean(tokens) if tokens else 0, "p50_ms": statistics.median(lat),
            "p95_ms": sorted(lat)[int(0.95 * (len(lat) - 1))]}


def separation(res) -> dict:
    """How well the best score separates answerable questions (top-1 correct) from unanswerable ones:
    ROC AUC, and the best balanced accuracy over thresholds."""
    pos = [r.get("best_score", -99) for r, g in res if g]
    neg = [r.get("best_score", -99) for r, g in res if not g]
    auc = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg)) if pos and neg else 0
    best = (0, 0)
    for th in sorted(set(pos + neg)):
        bal = (sum(p >= th for p in pos) / len(pos) + sum(n < th for n in neg) / len(neg)) / 2
        if bal > best[0]:
            best = (bal, th)
    return {"auc": auc, "balanced": best[0], "threshold": best[1]}


def run(kb, split, **kw):
    return [(kb.search(q, **kw), g) for q, g in split]


def fmt(d: dict, keys) -> str:
    return "  ".join(f"{k} {d[k]:.3f}" if isinstance(d[k], float) and d[k] <= 1.0001 else f"{k} {d[k]:.0f}" for k in keys)


# ---------------------------------------------------------------------------- main

def tune(kb, split_name="DEV"):
    """Sweep the confidence thresholds (best dense cosine) and the extra-passage margin on DEV."""
    split = DEV if split_name == "DEV" else TEST
    raw = run(kb, split, min_score=0, weak_score=0, margin=99, max_parents=10, budget=10_000)
    sep = separation(raw)
    print(f"\n-- confidence (best cosine) on {split_name}: AUC {sep['auc']:.3f}, best balanced {sep['balanced']:.3f} "
          f"at {sep['threshold']:.3f}")
    ans = [(r["best_score"], r, g) for r, g in raw if g]
    una = [(r["best_score"], r, g) for r, g in raw if not g]
    for th in [x / 100 for x in range(40, 64)]:
        kept = sum(s >= th for s, _, _ in ans) / len(ans)
        hit1 = sum(s >= th and is_gold(r["ranked"][0], g) for s, r, g in ans) / len(ans)
        rej = sum(s < th for s, _, _ in una) / len(una)
        print(f"  th {th:.2f}  found {kept:.3f}  found+top1-correct {hit1:.3f}  rejected {rej:.3f}  "
              f"balanced {(kept + rej) / 2:.3f}")
    print(f"\n-- extra-passage margin (reranker logits), thresholds {K.DENSE_MIN}/{K.DENSE_WEAK}")
    for m in [0.5, 1, 2, 3, 4, 5, 6, 8, 99]:
        pm = pipeline_metrics(run(kb, split, margin=m), "any")
        print(f"  margin {m:>4}  " + fmt(pm, ["hit", "precision", "passages", "tokens"]))
    print("\n-- fusion (ranking without / with the reranker)")
    for fusion, alpha in [("rrf", None)] + [("convex", a / 10) for a in range(3, 10)]:
        line = f"  {fusion:6} {'' if alpha is None else alpha:>4}  "
        for rr in (False, True):
            res = run(kb, split, min_score=0, weak_score=0, margin=99, max_parents=10, budget=10_000,
                      fusion=fusion, alpha=alpha, rerank=rr)
            m = ranking_metrics([(x["ranked"], g) for x, g in res])
            line += ("rerank " if rr else "fused  ") + fmt(m, ["R@1", "MRR"]) + "   "
        print(line)
    print("\n-- reranker override: a top logit >= R also counts as found (high)")
    for rh in [3, 4, 5, 6, 7, 99]:
        pm = pipeline_metrics(run(kb, split, rerank_high=rh), "high")
        print(f"  R {rh:>3}  " + fmt(pm, ["found", "hit", "precision", "rejected"]))
    print("\n-- reranker depth")
    for n in [0, 6, 12, 20, 30]:
        res = run(kb, split, min_score=0, weak_score=0, margin=99, max_parents=10, budget=10_000,
                  rerank=n > 0, n_rerank=max(n, 1))
        m = ranking_metrics([(x["ranked"], g) for x, g in res])
        lat = statistics.median([x["timings"].get("rerank_ms", 0) for x, _ in res])
        print(f"  n_rerank {n:>2}  " + fmt(m, ["R@1", "R@3", "MRR"]) + f"  rerank p50 {lat:.0f} ms")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tune", action="store_true")
    ap.add_argument("--rerankers", action="store_true")
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--split", default="TEST", choices=["DEV", "TEST", "ALL"])
    a = ap.parse_args()

    rr = K.Reranker()
    if not rr.load():
        print("reranker unavailable:", rr.error)
    kb, _ = make_kb(a.reuse, rr)
    split = {"DEV": DEV, "TEST": TEST, "ALL": DEV + TEST}[a.split]
    n_a = sum(1 for _, g in split if g)
    print(f"\n{a.split}: {n_a} answerable + {len(split) - n_a} unanswerable questions")

    if a.tune:
        tune(kb, "DEV")
        return

    if a.rerankers:
        print("\n-- rerankers (hybrid candidates, then cross-encoder) --")
        for name in K.RERANKERS:
            r = K.Reranker(name)
            if not r.load():
                print(f"  {name:28} unavailable: {r.error}")
                continue
            kb.reranker = r
            res = run(kb, split, min_score=0, weak_score=0, margin=99, max_parents=10, budget=10_000)
            m = ranking_metrics([(x["ranked"], g) for x, g in res])
            lat = statistics.median([x["timings"].get("rerank_ms", 0) for x, _ in res])
            print(f"  {name:28} " + fmt(m, ["R@1", "R@3", "MRR", "nDCG@10"]) + f"  rerank p50 {lat:.0f} ms")
        return

    print("\n-- ranking quality (all candidates, before the not-found cut) --")
    configs = [("dense only", dict(mode="dense", rerank=False)),
               ("BM25 only", dict(mode="bm25", rerank=False)),
               ("hybrid (RRF)", dict(mode="hybrid", rerank=False)),
               ("hybrid, no aliases", dict(mode="hybrid", rerank=False, use_aliases=False)),
               (f"hybrid + rerank ({rr.name})", dict(mode="hybrid", rerank=True))]
    for name, kw in configs:
        res = run(kb, split, min_score=0, weak_score=0, margin=99, max_parents=10, budget=10_000, **kw)
        m = ranking_metrics([(x["ranked"], g) for x, g in res])
        print(f"  {name:38} " + fmt(m, ["R@1", "R@3", "R@5", "MRR", "nDCG@10"]))

    sep = separation(run(kb, split, min_score=0, weak_score=0))
    print(f"\n-- not-found decision: best-cosine AUC {sep['auc']:.3f} (threshold-free)")
    print(f"\n-- full pipeline (high >= {K.DENSE_MIN}, low >= {K.DENSE_WEAK}, margin {K.RERANK_MARGIN} logits, "
          f"max {K.MAX_PARENTS} passages, {K.CONTEXT_BUDGET} tokens) --")
    res = run(kb, split)
    for level, label in (("high", "auto-injected (high only)"), ("any", "explicit search (high + low)")):
        pm = pipeline_metrics(res, level)
        print(f"  {label:30} " + fmt(pm, ["found", "hit", "precision", "rejected", "passages", "tokens"]))
    pm = pipeline_metrics(res, "any")
    print(f"  latency p50 {pm['p50_ms']:.0f} ms  p95 {pm['p95_ms']:.0f} ms (embedding + BM25 + rerank, CPU)")
    for (q, g), (r, _) in zip(split, res):
        if g and not any(is_gold(x, g) for x in r["results"]):
            top = r["ranked"][0] if r["ranked"] else {}
            print(f"  MISS  {q!r}  -> {top.get('file')} › {top.get('heading')} (cos {r.get('best_score')})"
                  + ("" if r["found"] else "  [not found]"))
        elif g and r.get("level") == "low":
            print(f"  LOW   {q!r}  (cos {r.get('best_score')}) correct passage returned with a caution")
        elif not g and r["found"]:
            print(f"  FALSE {r['level'].upper():4}  {q!r}  -> {r['results'][0]['file']} › {r['results'][0]['heading']}"
                  f" (cos {r.get('best_score')})")


if __name__ == "__main__":
    main()
