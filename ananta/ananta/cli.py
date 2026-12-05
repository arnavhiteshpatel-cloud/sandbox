"""`ananta` command line. Normally you never need it: the macOS installer runs `ananta setup` and the
background service runs `ananta serve`. It is here for maintenance and troubleshooting.

    ananta setup [--model TAG] [--profile P] [--no-model]  one-shot install/upgrade of data + model
    ananta serve [--port 8765] [--lan] [--lan-port 8766]   run the app (LAN = HTTPS for iPhone, pairing required)
    ananta open [--print]                                  sign this Mac's browser in and open Ananta
    ananta doctor                                          check everything and explain what is missing
    ananta build                                           rebuild library.db from the corpus
    ananta embed [--backend onnx|ollama] [--model …]       build the semantic-search index
    ananta model recommend | pull [TAG] | use TAG          choose / download the local language model
    ananta cert                                            create the local HTTPS certificate for iPhone use
    ananta voice-setup                                     download speech models (for offline voice)
    ananta ingest NAME…                                    re-run ingesters from original sources (needs network)
    ananta catalog-export PATH                             write the master bibliographic catalog as JSONL
    ananta service install|uninstall|status                macOS login item (launchd) for the server
    ananta verify-models                                   check downloaded models against config/model_pins.json
    ananta verify-install [--record]                       check the program files against the installer's record
    ananta hardware [--json]                               chip, memory, GPU, disk, Ollama, and the model plan
    ananta profile [quality|balanced|fast|auto]            model + context size + depth for this Mac
    ananta validate-hardware [--quick]                     measure this Mac; writes a report (sends nothing)
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time
from pathlib import Path

from .paths import REPO_ROOT, ananta_home, corpus_dir, library_db_path, logs_dir, vectors_dir

BUNDLED_CORPUS = REPO_ROOT / "corpus"
LAUNCHD_LABEL = "org.ananta.server"


def _say(msg: str) -> None:
    print(msg, flush=True)


# ------------------------------------------------------------------------------------------------ corpus
def install_corpus(force: bool = False) -> int:
    """Copy the corpus shipped with the app (repo corpus/) into ANANTA_HOME/corpus. Returns editions copied."""
    if not BUNDLED_CORPUS.exists():
        return 0
    dst = corpus_dir()
    n = 0
    for meta in sorted(BUNDLED_CORPUS.glob("*.meta.json")):
        eid = meta.name[:-len(".meta.json")]
        data = BUNDLED_CORPUS / f"{eid}.jsonl.gz"
        if not data.exists():
            continue
        tmeta, tdata = dst / meta.name, dst / data.name
        if not force and tmeta.exists() and tdata.exists() and tdata.stat().st_size == data.stat().st_size \
                and tmeta.read_bytes() == meta.read_bytes():
            continue
        shutil.copy2(data, tdata)
        shutil.copy2(meta, tmeta)
        n += 1
    return n


def corpus_needs_build() -> bool:
    db = library_db_path()
    if not db.exists():
        return True
    newest = max((p.stat().st_mtime for p in corpus_dir().glob("*.meta.json")), default=0)
    return newest > db.stat().st_mtime


# ------------------------------------------------------------------------------------------------ ollama
def ollama_host() -> str:
    return os.environ.get("OLLAMA_HOST_URL", "http://127.0.0.1:11434")


def ollama_up() -> bool:
    import httpx
    try:
        return httpx.get(ollama_host() + "/api/version", timeout=3).status_code == 200
    except Exception:
        return False


def ollama_models() -> list[str]:
    import httpx
    try:
        return [m["name"] for m in httpx.get(ollama_host() + "/api/tags", timeout=5).json().get("models", [])]
    except Exception:
        return []


def ollama_pull(tag: str) -> bool:
    """Stream a model download through the Ollama API with a simple progress line."""
    import httpx
    _say(f"Downloading the language model {tag} (this is large; it happens once)…")
    last = ""
    try:
        with httpx.stream("POST", ollama_host() + "/api/pull", json={"model": tag, "stream": True},
                          timeout=None) as r:
            for line in r.iter_lines():
                if not line:
                    continue
                d = json.loads(line)
                if d.get("error"):
                    _say(f"  error: {d['error']}")
                    return False
                status = d.get("status", "")
                if d.get("total") and d.get("completed"):
                    pct = 100 * d["completed"] / d["total"]
                    msg = f"  {status[:40]:40} {pct:5.1f}%  of {d['total'] / 1e9:.1f} GB"
                else:
                    msg = f"  {status}"
                if msg != last:
                    print("\r" + msg + " " * 10, end="", flush=True)
                    last = msg
        print()
        return True
    except Exception as e:
        _say(f"\n  could not download: {e}")
        return False


# ------------------------------------------------------------------------------------------------ TLS
def tls_dir() -> Path:
    p = ananta_home() / "tls"
    p.mkdir(parents=True, exist_ok=True)
    try:
        p.chmod(0o700)
    except OSError:
        pass
    return p


def _write_private(path: Path, data: bytes) -> None:
    """Write a file that only this account may read, without a moment in which it is world-readable."""
    tmp = path.with_name(path.name + ".tmp")
    tmp.unlink(missing_ok=True)
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    os.replace(tmp, path)
    path.chmod(0o600)


# ------------------------------------------------------------------------------------------------ local network
# iPhone access listens on the Mac's own Wi-Fi/Ethernet addresses only (audit PS2), never on 0.0.0.0: not on a VPN
# or Tailscale interface (unless the Tailscale option is on), not on virtual-machine bridges, and only addresses of
# a private home/office network (RFC 1918). Requests are also accepted only from those interfaces' subnets.
_VIRTUAL_IFACES = ("lo", "utun", "tun", "tap", "ppp", "ipsec", "wg", "tailscale", "zt", "gif", "stf", "awdl",
                   "llw", "anpi", "ap", "bridge", "vmnet", "vboxnet", "docker", "veth", "br-", "virbr", "ifb",
                   "dummy", "nordlynx", "proton", "gpd", "feth")
_LAN_NETS = ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")


def parse_ifconfig(text: str) -> list[dict]:
    """IPv4 addresses from `ifconfig` output (macOS: "inet 192.168.1.20 netmask 0xffffff00 …"; Linux net-tools:
    "inet 192.168.1.20  netmask 255.255.255.0 …"): [{"name", "ip", "prefix", "up"}]."""
    import ipaddress
    out, name, up = [], None, False
    for line in (text or "").splitlines():
        m = re.match(r"^([A-Za-z0-9_.:-]+?):?\s+(?:flags=\S*<([^>]*)>|Link encap)", line)
        if m and not line[:1].isspace():
            name = m.group(1).rstrip(":")
            up = "UP" in (m.group(2) or "UP").split(",")
            continue
        m = re.match(r"^\s+inet\s+(?:addr:)?(\d+\.\d+\.\d+\.\d+).*?(?:netmask|Mask:)\s*(0x[0-9a-fA-F]{8}|\d+\.\d+\.\d+\.\d+)",
                     line)
        if m and name:
            mask = m.group(2)
            if mask.startswith("0x"):
                mask = str(ipaddress.IPv4Address(int(mask, 16)))
            try:
                prefix = ipaddress.IPv4Network(f"0.0.0.0/{mask}").prefixlen
            except ValueError:
                continue
            out.append({"name": name, "ip": m.group(1), "prefix": prefix, "up": up})
    return out


def _ioctl_interfaces() -> list[dict] | None:
    """Linux without ifconfig: the same through ioctl."""
    try:
        import fcntl
        import struct
    except ImportError:
        return None
    out = []
    try:
        names = [n for _, n in socket.if_nameindex()]
    except OSError:
        return None
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        for n in names:
            req = struct.pack("256s", n.encode()[:15])
            try:
                ip = socket.inet_ntoa(fcntl.ioctl(s.fileno(), 0x8915, req)[20:24])        # SIOCGIFADDR
                mask = socket.inet_ntoa(fcntl.ioctl(s.fileno(), 0x891B, req)[20:24])      # SIOCGIFNETMASK
                flags = struct.unpack("H", fcntl.ioctl(s.fileno(), 0x8913, req)[16:18])[0]  # SIOCGIFFLAGS
            except OSError:
                continue
            import ipaddress
            out.append({"name": n, "ip": ip, "prefix": ipaddress.IPv4Network(f"0.0.0.0/{mask}").prefixlen,
                        "up": bool(flags & 1)})
    finally:
        s.close()
    return out


def interface_addresses() -> list[dict] | None:
    """Every IPv4 address of this computer with its interface; None when they cannot be listed."""
    try:
        r = subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=5)
        if r.returncode == 0 and r.stdout.strip():
            return parse_ifconfig(r.stdout)
    except (OSError, subprocess.SubprocessError):
        pass
    return _ioctl_interfaces()


def is_lan_interface(entry: dict) -> bool:
    """A Wi-Fi/Ethernet interface that is up, with an address of a private home/office network."""
    import ipaddress
    name = str(entry.get("name") or "").lower()
    if not entry.get("up") or not name or name.startswith(_VIRTUAL_IFACES):
        return False
    try:
        a = ipaddress.ip_address(entry["ip"])
    except (KeyError, ValueError):
        return False
    return any(a in ipaddress.ip_network(n) for n in _LAN_NETS)


def lan_interfaces(entries: list[dict] | None = None) -> list[dict]:
    entries = interface_addresses() if entries is None else entries
    seen, out = set(), []
    for e in entries or []:
        if is_lan_interface(e) and e["ip"] not in seen:
            seen.add(e["ip"])
            out.append(e)
    return out


def _default_route_ip() -> str | None:
    """Fallback when interfaces cannot be listed: the address of the interface the default route uses, if it is a
    private-network address (it may still be a VPN's; this is only used when nothing better is known)."""
    import ipaddress
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("10.255.255.255", 1))      # no packet is sent; just picks the interface
        ip = s.getsockname()[0]
        s.close()
        a = ipaddress.ip_address(ip)
        return ip if any(a in ipaddress.ip_network(n) for n in _LAN_NETS) else None
    except Exception:
        return None


def lan_plan(lan_port: int = 8766, ca_port: int = 8767) -> dict | None:
    """Where iPhone access listens and whom it answers (PS2): the Mac's Wi-Fi/Ethernet addresses and their subnets,
    plus this Mac's Tailscale address and Tailscale's range when that option is on. None when there is no such
    network (then nothing but 127.0.0.1 is opened)."""
    import ipaddress
    entries = interface_addresses()
    lans = lan_interfaces(entries) if entries is not None else []
    if entries is None:
        ip = _default_route_ip()
        lans = [{"name": "?", "ip": ip, "prefix": 24, "up": True}] if ip else []
    ts = tailscale_ips() if tailscale_opted_in() else []
    binds = [e["ip"] for e in lans] + [t for t in ts if t not in [e["ip"] for e in lans]]
    if not binds:
        return None
    names, ips = lan_names()
    nets = [str(ipaddress.ip_network(f"{e['ip']}/{e['prefix']}", strict=False)) for e in lans]
    if ts:
        nets.append("100.64.0.0/10")
    # with the optional Tailscale route on, links and QR codes use the Tailscale address (works at home too)
    host = ts[0] if ts and ts[0] in ips else next((n for n in names if n.endswith(".local")), binds[0])
    return {"host": host, "ips": ips[1:], "app_url": f"https://{host}:{lan_port}",
            "ca_url": f"http://{host}:{ca_port}/ca", "binds": binds, "nets": nets,
            "interfaces": [{"name": e["name"], "ip": e["ip"],
                            "net": str(ipaddress.ip_network(f"{e['ip']}/{e['prefix']}", strict=False))} for e in lans]
            + [{"name": "Tailscale", "ip": t, "net": "100.64.0.0/10"} for t in ts]}


def lan_names() -> tuple[list[str], list[str]]:
    """(DNS names, IP addresses) under which this computer is reachable on the local network."""
    names, ips = ["localhost"], ["127.0.0.1"]
    try:
        if platform.system() == "Darwin":
            lh = subprocess.run(["scutil", "--get", "LocalHostName"], capture_output=True, text=True,
                                timeout=5).stdout.strip()
            if lh:
                names.append(f"{lh}.local")
        hn = socket.gethostname()
        if hn and hn not in names:
            names.append(hn if "." in hn else hn + ".local")
    except Exception:
        pass
    entries = interface_addresses()
    if entries is not None:
        ips += [e["ip"] for e in lan_interfaces(entries) if e["ip"] not in ips]
    else:
        ip = _default_route_ip()
        if ip and ip not in ips:
            ips.append(ip)
    if tailscale_opted_in():      # optional: the person installed Tailscale and asked for it (`ananta cert --tailscale on`)
        ips += [ip for ip in tailscale_ips() if ip not in ips]
    return names, ips


# Optional, user-installed private network (Tailscale) for use away from home. Off unless the person turns it on;
# Ananta never installs or configures Tailscale and adds no relay of its own. When on, this Mac's own Tailscale
# address (one IP in 100.64.0.0/10) is added to the certificate and to the names the server answers to.
TAILSCALE_FLAG = "tailscale-on"


def tailscale_opted_in() -> bool:
    try:
        return (ananta_home() / "tls" / TAILSCALE_FLAG).exists()
    except OSError:
        return False


def parse_tailscale_ips(ifconfig_text: str) -> list[str]:
    """IPv4 addresses in Tailscale's range (100.64.0.0/10) from `ifconfig` output ("inet 100.x.y.z --> …")."""
    import ipaddress
    out = []
    for m in re.finditer(r"^\s*inet\s+(\d+\.\d+\.\d+\.\d+)", ifconfig_text or "", re.M):
        try:
            if ipaddress.ip_address(m.group(1)) in ipaddress.ip_network("100.64.0.0/10") and m.group(1) not in out:
                out.append(m.group(1))
        except ValueError:
            continue
    return out


def tailscale_ips() -> list[str]:
    try:
        return parse_tailscale_ips(subprocess.run(["ifconfig"], capture_output=True, text=True, timeout=5).stdout)
    except Exception:
        return []


def _name_constraints(names: list[str] | None = None, ips: list[str] | None = None):
    """Limit what this private CA can vouch for to this Mac's own names and its current addresses (D15). Even if its
    key leaked, it could not be used to impersonate a public website, the router, a NAS or any other device on the
    network to a phone that trusts it. A name constraint "mac.local" covers that name (and names under it) only.

    Trade-off: when the Mac's network address changes, the new address is not covered, so the server certificate
    leaves it out and the phone uses the .local name (which keeps working). `ananta cert --force` makes a new CA
    for the new address (the phone must then install it again)."""
    import ipaddress

    from cryptography import x509
    if names is None or ips is None:
        names, ips = lan_names()
    dns = {n.strip().rstrip(".").lower() for n in names if n and n.strip()}
    nets = set()
    for ip in ips:
        try:
            a = ipaddress.ip_address(ip)
        except ValueError:
            continue
        nets.add(ipaddress.ip_network(f"{a}/{32 if a.version == 4 else 128}"))
    return x509.NameConstraints(
        permitted_subtrees=[x509.DNSName(d) for d in sorted(dns)] +
                           [x509.IPAddress(n) for n in sorted(nets, key=lambda n: (n.version, str(n)))],
        excluded_subtrees=None)


def ca_permits(ca, name_or_ip: str) -> bool:
    """Whether the CA certificate's name constraints allow this DNS name or IP address."""
    import ipaddress

    from cryptography import x509
    try:
        nc = ca.extensions.get_extension_for_class(x509.NameConstraints).value
    except x509.ExtensionNotFound:
        return True
    permitted = nc.permitted_subtrees or []
    try:
        a = ipaddress.ip_address(name_or_ip)
    except ValueError:
        a = None
    if a is not None:
        nets = [p.value for p in permitted if isinstance(p, x509.IPAddress)]
        return any(a.version == n.version and a in n for n in nets)
    n = name_or_ip.rstrip(".").lower()
    doms = [p.value.lower() for p in permitted if isinstance(p, x509.DNSName)]
    return any(n == d or n.endswith("." + d) for d in doms)


def ca_scope_too_broad(ca_crt_p: Path | None = None) -> bool:
    """True for a CA made by an older version, whose constraints allowed whole private networks (10/8, 192.168/16,
    …) and every .local name (D15)."""
    import ipaddress

    from cryptography import x509
    p = ca_crt_p or (tls_dir() / "ca.crt")
    if not p.exists():
        return False
    ca = x509.load_pem_x509_certificate(p.read_bytes())
    try:
        nc = ca.extensions.get_extension_for_class(x509.NameConstraints).value
    except x509.ExtensionNotFound:
        return True
    for t in nc.permitted_subtrees or []:
        if isinstance(t, x509.IPAddress) and isinstance(t.value, (ipaddress.IPv4Network, ipaddress.IPv6Network)):
            if t.value.num_addresses > 1:
                return True
        if isinstance(t, x509.DNSName) and t.value.lower() in ("local", "lan", "home", "home.arpa"):
            return True
    return False


def ca_fingerprint(ca_crt_p: Path | None = None) -> str | None:
    """SHA-256 fingerprint of the local CA, to compare with what the iPhone shows before trusting it."""
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes
    p = ca_crt_p or (tls_dir() / "ca.crt")
    if not p.exists():
        return None
    fp = x509.load_pem_x509_certificate(p.read_bytes()).fingerprint(hashes.SHA256()).hex().upper()
    return " ".join(fp[i:i + 2] for i in range(0, len(fp), 2))


def make_cert(force: bool = False) -> tuple[Path, Path, Path]:
    """A private certificate authority (installed once on the iPhone) + a server certificate it signs.

    Why: iPhone Safari only allows microphone access on https pages. A self-signed CA that the user explicitly
    trusts on their own phone is the standard local-network solution; the CA key never leaves this Mac.
    """
    import datetime
    import ipaddress

    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

    d = tls_dir()
    ca_key_p, ca_crt_p, key_p, crt_p = d / "ca.key", d / "ca.crt", d / "server.key", d / "server.crt"
    now = datetime.datetime.now(datetime.timezone.utc)
    if force or not (ca_key_p.exists() and ca_crt_p.exists()):
        ca_key = ec.generate_private_key(ec.SECP256R1())
        # a neutral name: the certificate is served to anyone on the network, and the computer's name often
        # carries its owner's first name (PS2)
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "Ananta local CA"),
                          x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Ananta (this computer only)")])
        ca = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(ca_key.public_key())
              .serial_number(x509.random_serial_number()).not_valid_before(now - datetime.timedelta(days=1))
              .not_valid_after(now + datetime.timedelta(days=3650))
              .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
              .add_extension(_name_constraints(), critical=True)
              .add_extension(x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()), critical=False)
              .add_extension(x509.KeyUsage(digital_signature=True, key_cert_sign=True, crl_sign=True,
                                           content_commitment=False, key_encipherment=False,
                                           data_encipherment=False, key_agreement=False, encipher_only=False,
                                           decipher_only=False), critical=True)
              .sign(ca_key, hashes.SHA256()))
        _write_private(ca_key_p, ca_key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                      serialization.NoEncryption()))
        ca_crt_p.write_bytes(ca.public_bytes(serialization.Encoding.PEM))
        force = True
    ca_key = serialization.load_pem_private_key(ca_key_p.read_bytes(), None)
    ca = x509.load_pem_x509_certificate(ca_crt_p.read_bytes())
    all_names, all_ips = lan_names()
    # only names the CA may vouch for: a certificate with any name outside the CA's constraints is rejected whole
    names = [n for n in all_names if ca_permits(ca, n)] or all_names[:1]
    ips = [i for i in all_ips if ca_permits(ca, i)]
    left_out = [x for x in all_names + all_ips if x not in names + ips]
    if left_out:
        _say(f"Note: {', '.join(left_out)} is not covered by the iPhone certificate made earlier (this Mac's name or "
             "address changed). Use the .local address, or run `ananta cert --force` and install the new "
             "certificate on the iPhone.")
    want = sorted(names) + sorted(ips)
    if not force and crt_p.exists():
        cur = x509.load_pem_x509_certificate(crt_p.read_bytes())
        try:
            san = cur.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
            have = sorted(san.get_values_for_type(x509.DNSName)) + sorted(
                str(i) for i in san.get_values_for_type(x509.IPAddress))
        except Exception:
            have = []
        if have == want and cur.not_valid_after_utc > now + datetime.timedelta(days=30):
            return ca_crt_p, crt_p, key_p
    key = ec.generate_private_key(ec.SECP256R1())
    # iOS requires server certificates of at most 825 days with serverAuth EKU and SANs
    crt = (x509.CertificateBuilder()
           .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, names[-1])]))
           .issuer_name(ca.subject).public_key(key.public_key()).serial_number(x509.random_serial_number())
           .not_valid_before(now - datetime.timedelta(days=1)).not_valid_after(now + datetime.timedelta(days=800))
           .add_extension(x509.SubjectAlternativeName([x509.DNSName(n) for n in names] +
                                                      [x509.IPAddress(ipaddress.ip_address(i)) for i in ips]),
                          critical=False)
           .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
           .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
           .add_extension(x509.KeyUsage(digital_signature=True, key_encipherment=False, content_commitment=False,
                                        data_encipherment=False, key_agreement=False, key_cert_sign=False,
                                        crl_sign=False, encipher_only=False, decipher_only=False), critical=True)
           .add_extension(x509.SubjectKeyIdentifier.from_public_key(key.public_key()), critical=False)
           .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca.public_key()), critical=False)
           .sign(ca_key, hashes.SHA256()))
    _write_private(key_p, key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                            serialization.NoEncryption()))
    crt_p.write_bytes(crt.public_bytes(serialization.Encoding.PEM))
    return ca_crt_p, crt_p, key_p


# ------------------------------------------------------------------------------------------------ commands
def cmd_build(_a=None) -> None:
    from .library import build
    build()


def cmd_embed(a) -> None:
    from .library import connect
    from .search.embed import EmbedConfig, Embedder, build_index
    backend = getattr(a, "backend", None) or "onnx"
    model = getattr(a, "model", None) or ("intfloat/multilingual-e5-base" if backend == "onnx" else "bge-m3")
    emb = Embedder(EmbedConfig(backend=backend, model=model))
    _say(f"Building the meaning-search index with {model} ({backend})…")
    seeds = [p.with_suffix("").with_suffix("") for p in (REPO_ROOT / "vectors").glob(f"{emb.slug}.keys.npy")]
    idx = build_index(connect(), emb, progress=lambda m: _say("  " + m), seeds=seeds)
    _say(f"  done: {idx.meta.get('count', '?')} passages indexed" if idx.meta else "  done")
    embed_knowledge(emb)


def embed_knowledge(emb) -> None:
    """Vectors for the curated story and concept notes (a few hundred entries; cached, incremental)."""
    from .guide.knowledge import Knowledge
    k = Knowledge()
    if k.attach_embedder(emb, build=False):
        _say("Story and concept notes: index up to date.")
    else:
        _say("Indexing story and concept notes…")
        k.attach_embedder(emb, build=True, progress=_say)
    # Phase II retrieval: situations, reading notes and single verses (docs/phase2/changes/retrieval.md)
    from .library import connect
    from .search.core import Library
    from .search.guide_retrieval import build_vectors
    _say("Indexing situations, reading notes and verses…")
    build_vectors(Library(connect()), emb, progress=lambda m: _say("  " + m))


def cmd_model(a) -> None:
    from . import hardware as H
    from .userdata import UserData
    if a.action == "recommend":
        hw = H.detect()
        _say(f"{hw.get('chip') or '?'}, {hw.get('ram_gb') or 0:.0f} GB memory")
        for prof in H.PROFILES:
            p = H.plan(hw, prof)
            _say(f"  {prof:9} {p['model'] or 'nothing fits'}" + (f"  (context {p['num_ctx']}, depth {p['depth']})"
                                                                  if p["model"] else ""))
        r = H.recommended_llm(hw.get("ram_gb"))
        _say(f"Tier default: {r.get('ollama_tag')}  (fallbacks: {', '.join(r.get('alternates', [])) or 'none'})")
        return
    if a.action == "pull":
        tag = a.tag or H.recommended_llm().get("ollama_tag")
        from .llm.client import CLOUD_REFUSED, is_cloud_model_name
        if is_cloud_model_name(tag):
            sys.exit(CLOUD_REFUSED.format(model=tag))
        if not ollama_up():
            sys.exit("Ollama is not running. Start the Ollama app, then try again.")
        if not model_fits_or_explain(tag):
            sys.exit(2)
        sys.exit(0 if ollama_pull(tag) else 1)
    if a.action == "use":
        if not a.tag:
            sys.exit("usage: ananta model use TAG")
        refuse_remote_model(a.tag)
        model_fits_or_explain(tag=a.tag, download=False)
        UserData().set_settings({"llm_model": a.tag})
        _say(f"Ananta will now use {a.tag}. (Restart the app if it is running.)")


def refuse_remote_model(tag: str) -> None:
    """Stop if Ollama would run this model on ollama.com rather than on this Mac (PS3): by name, and by asking the
    local Ollama when it is running (an alias of a cloud model has no "cloud" in its name)."""
    from .llm.client import CLOUD_REFUSED, LLMError, is_cloud_model_name, ollama_remote_info
    if is_cloud_model_name(tag):
        sys.exit(CLOUD_REFUSED.format(model=tag))
    if ollama_up():
        try:
            info = ollama_remote_info(ollama_host(), tag)
        except LLMError as ex:
            _say(f"Note: {ex}.")
            return
        if info["remote"]:
            sys.exit(CLOUD_REFUSED.format(model=tag) + f" (Ollama runs it at {info['remote_host'] or 'ollama.com'}.)")


def model_fits_or_explain(tag: str, num_ctx: int | None = None, download: bool = True) -> bool:
    """Check a model against this Mac before downloading it (D: hardware fit). Prints why when it does not fit."""
    from . import hardware as H
    from .config import Settings
    from .userdata import UserData
    hw = H.detect(ollama=lambda: None)
    ctx = int(num_ctx or Settings.load(UserData().get_settings()).llm_num_ctx or 16384)
    have = ollama_models() if download else []
    fit = H.check_fit(tag, ctx, hw, H.tiers_config(), need_download=download and tag not in have)
    if fit["level"] == "no":
        _say(f"Not downloading {tag}: {fit['reason']}.\nChoose a smaller model (see `ananta model recommend`).")
        return False
    if fit["level"] in ("tight", "unknown"):
        _say(f"Note: {fit['reason']}.")
    return True


def cmd_cert(a) -> None:
    ts = getattr(a, "tailscale", None)
    if ts:
        flag = tls_dir() / TAILSCALE_FLAG
        if ts == "on":
            if not tailscale_ips():
                sys.exit("No Tailscale address found on this Mac. Install Tailscale, sign in, connect, then try again.")
            flag.write_text("on\n")
        else:
            flag.unlink(missing_ok=True)
        a.force = True            # the certificate authority's scope changes, so make a new one
        _say(f"Tailscale access turned {ts}. A new certificate is made now: on the iPhone, remove the old Ananta "
             "profile and install the new one, then pair again (see docs/IPHONE.md).")
    ca, crt, _ = make_cert(force=getattr(a, "force", False))
    names, ips = lan_names()
    _say(f"Certificate authority: {ca}\nSHA-256 fingerprint: {ca_fingerprint(ca)}\n"
         f"Server certificate for: {', '.join(names + ips)}")


def cmd_setup(a) -> None:
    t0 = time.time()
    _say(f"Ananta data folder: {ananta_home()}")
    n = install_corpus(force=a.force)
    eds = len(list(corpus_dir().glob("*.meta.json")))
    _say(f"Scripture corpus: {eds} editions installed ({n} new or updated).")
    if eds == 0:
        sys.exit("No corpus found. The app folder seems incomplete — re-download it.")
    if a.force or corpus_needs_build():
        _say("Building the library database (about a minute)…")
        from .library import build
        build(verbose=False)
    else:
        _say("Library database is up to date.")
    if not a.no_embed:
        from .library import connect
        from .search.embed import EmbedConfig, Embedder, VectorIndex, library_build_id
        emb = Embedder(EmbedConfig())
        db = connect()
        if VectorIndex(emb.slug).matches(library_build_id(db)):
            _say("Meaning-search index is up to date.")
            embed_knowledge(emb)
        else:
            cmd_embed(argparse.Namespace(backend="onnx", model=None))
        _setup_nli()
    if not a.no_model:
        choose_model(model=a.model, profile=getattr(a, "profile", None))
    _say(f"Setup finished in {time.time() - t0:.0f}s.")


def _setup_nli() -> None:
    """The small local model that checks a reply's claims against the passages it cites (guide/faithfulness.py).
    Optional: without it the checker falls back to word overlap, so a failed download never stops setup."""
    try:
        from .guide.faithfulness import NLIChecker, download, model_dir
        if NLIChecker(model_dir()).available():
            _say("Citation checker is installed.")
            return
        _say("Downloading the citation checker (about 245 MB, once)…")
        download(progress=_say)
        _say("Citation checker installed.")
    except Exception as e:  # offline, disk full, hub error: keep the lexical fallback
        _say(f"  the citation checker could not be downloaded ({type(e).__name__}); replies are still checked, "
             "by word overlap. Run setup again later to add it.")


def choose_model(model: str | None = None, profile: str | None = None, pull: bool = True) -> dict | None:
    """Pick the model for this Mac (config/model_tiers.json via hardware.plan), download it if needed, and save
    the profile's settings. Models that would not fit (memory or disk) are skipped with the reason, never pulled.

    Order: the profile's model, then the tier default, then its fallback chain; the first one that is installed or
    downloads successfully is used. An explicit `model` or `profile` always updates the settings. Otherwise (a
    plain `ananta setup`) a model the person chose themselves (an installed tag that is not in the catalog) is kept
    and nothing is downloaded, and depth is set only when none is stored yet."""
    from . import hardware as H
    from .userdata import UserData
    ud = UserData()
    cur = ud.get_settings()
    hw = H.detect()
    cfg = H.tiers_config()
    up = hw.get("ollama_version") is not None
    have = ollama_models() if up else []
    p = H.plan(hw, profile=profile or cur.get("hw_profile"), cfg=cfg, model=model, installed=have)
    _say(f"This Mac: {hw.get('chip') or '?'}, {hw.get('ram_gb') or 0:.0f} GB memory → tier {p['tier']}, "
         f"profile {p['profile']}.")
    for r in p["rejected"]:
        _say(f"  skipped {r['tag']}: {r['reason']}")
    for w in p["warnings"]:
        _say(f"  note: {w}")
    if not p["chain"]:
        _say("No language model fits this Mac (see above), so none was downloaded.")
        return None
    if not up:
        _say("Ollama is not running, so the language model was not downloaded yet. Start Ollama and run setup "
             "again (the installer does this for you).")
        return None
    need = H.min_ollama_version(cfg)
    if not H.version_at_least(hw["ollama_version"], need):
        _say(f"Ollama {hw['ollama_version']} is older than {need}, which Ananta's models need. Update Ollama (its "
             "menu-bar icon › Check for Updates, or run Install Ananta.command again), then run setup again.")
        return None
    cur_model = str(cur.get("llm_model") or "")
    if not (model or profile) and cur_model and cur_model not in (cfg.get("models") or {}) and cur_model in have:
        _say(f"Keeping the model you chose, {cur_model} (the recommendation for this Mac is {p['model']}; "
             f"switch with `ananta profile {p['profile']}`).")
        return dict(p, model=cur_model)
    chosen = None
    for c in p["chain"]:
        if c["tag"] in have:
            chosen = c
            _say(f"Language model {c['tag']} is already installed.")
            break
        if pull and ollama_pull(c["tag"]):
            chosen = c
            break
        _say(f"  {c['tag']} could not be downloaded; trying the next option…")
    if not chosen:
        _say("No language model could be downloaded. Check the internet connection and run setup again.")
        return None
    final = dict(p, model=chosen["tag"], num_ctx=chosen["num_ctx"])
    if model or profile:
        ud.set_settings(H.profile_settings(final))
    else:
        upd = H.profile_settings(final)
        if cur.get("hw_profile") or "depth" in cur:
            upd.pop("depth")        # depth can be changed in Settings; setup never overrides a stored choice
        ud.set_settings(upd)
    _say(f"Ananta will use {chosen['tag']} with a {chosen['num_ctx']}-token context ({p['profile']} profile).")
    return final


def cmd_doctor(_a=None) -> int:
    from .config import Settings, chip, ram_gb
    from .userdata import UserData
    ok = True

    def line(good: bool | None, what: str, detail: str = "") -> None:
        nonlocal ok
        mark = {True: "ok ", False: "!! ", None: " - "}[good]
        if good is False:
            ok = False
        _say(f"  [{mark}] {what}" + (f" — {detail}" if detail else ""))

    _say(f"Ananta doctor   ({platform.system()} {platform.machine()}, {chip()}, {ram_gb():.0f} GB RAM, Python "
         f"{platform.python_version()})")
    line(True, "data folder", str(ananta_home()))
    eds = len(list(corpus_dir().glob("*.meta.json")))
    line(eds > 0, "scripture corpus", f"{eds} editions")
    db = library_db_path()
    if db.exists():
        from .library import connect
        c = connect()
        st = json.loads((c.execute("SELECT value FROM meta WHERE key='stats'").fetchone() or ["{}"])[0])
        line(True, "library database", f"{st.get('passages', '?')} passages, {st.get('works', '?')} works"
             + (" (older than corpus — run setup)" if corpus_needs_build() else ""))
    else:
        line(False, "library database", "missing — run: ananta setup")
    from .search.embed import EmbedConfig, Embedder, VectorIndex, library_build_id
    idx = VectorIndex(Embedder(EmbedConfig()).slug)
    cur = False
    if db.exists():
        from .library import connect
        cur = idx.matches(library_build_id(connect()))
    line(cur or None, "meaning-search index", f"{idx.meta.get('count')} passages" if cur else
         ("out of date — run: ananta setup" if idx.exists() else
          "not built (search still works by words; run: ananta embed)"))
    try:
        from .guide.faithfulness import NLIChecker, model_dir
        line(NLIChecker(model_dir()).available() or None, "citation checker",
             "installed" if NLIChecker(model_dir()).available() else "not installed (word-overlap fallback; run: ananta setup)")
    except Exception as e:
        line(None, "citation checker", f"unavailable ({type(e).__name__})")
    s = Settings.load(UserData().get_settings())
    from .llm.client import is_cloud_model_name
    if s.llm_provider == "ollama" and is_cloud_model_name(s.effective_model()):
        line(False, "language model", f"{s.effective_model()} is an Ollama cloud model (runs on ollama.com); Ananta "
             "refuses to use it" + (" — it comes from ANANTA_LLM_MODEL" if os.environ.get("ANANTA_LLM_MODEL") else
                                    " — choose a local one: ananta model use <tag>"))
    if s.llm_provider == "ollama":
        up = ollama_up()
        line(up, "Ollama", ollama_host() if up else "not running — open the Ollama app")
        if up:
            tag = s.effective_model()
            have = ollama_models()
            line(any(m == tag or m.split(":")[0] == tag for m in have), "language model",
                 f"{tag}" + ("" if any(m == tag for m in have) else f" not downloaded (installed: {', '.join(have) or 'none'})"))
    else:
        line(bool(s.external_consent and s.external_api_key), "external model",
             f"{s.llm_provider} — consent {'given' if s.external_consent else 'NOT given'}")
    _doctor_hardware(line, s)
    try:
        from .voice import stt as _stt  # noqa: F401
        from .voice import tts as _tts  # noqa: F401
        line(True, "voice modules", "importable")
    except Exception as e:
        line(None, "voice modules", f"unavailable ({e.__class__.__name__}) — text conversation still works")
    ca = tls_dir() / "ca.crt"
    line(None, "iPhone access (HTTPS)", "certificate ready" if ca.exists() else "not set up (ananta cert)")
    if ca.exists():
        _say(f"        certificate fingerprint (SHA-256): {ca_fingerprint(ca)}")
        if ca_scope_too_broad(ca):
            line(False, "iPhone certificate scope",
                 "made by an older version: it could vouch for any device on a private network. Run "
                 "`ananta cert --force`, then remove the old certificate from the iPhone and install the new one")
    _doctor_privacy(line)
    _doctor_supply_chain(line)
    if platform.system() == "Darwin":
        plist = Path.home() / "Library" / "LaunchAgents" / f"{LAUNCHD_LABEL}.plist"
        line(plist.exists() or None, "starts automatically at login", "yes" if plist.exists() else "no")
    _say("All essential checks passed." if ok else "Some checks failed — see the lines marked !!")
    return 0 if ok else 1


def _doctor_hardware(line, s) -> None:
    """This Mac, the Ollama version, and whether the model in use fits (hardware.py)."""
    from . import hardware as H
    from .userdata import UserData
    cfg = H.tiers_config()
    hw = H.detect()
    if hw.get("system") == "Darwin":
        v = H.parse_version(hw.get("os_version"))
        line(not v or v >= H.MIN_MACOS, "macOS", f"{hw.get('os_version') or '?'}" + (
            "" if not v or v >= H.MIN_MACOS else " — Ollama needs macOS 14 Sonoma or newer"))
        line(True if hw.get("apple_silicon") else None, "chip",
             f"{hw.get('chip') or '?'}, {hw.get('perf_cores') or '?'} performance + {hw.get('eff_cores') or '?'} "
             f"efficiency cores, {hw.get('gpu_cores') or '?'} GPU cores" + (
                 "" if hw.get("apple_silicon") else " — Intel Mac: the model runs on the CPU, replies are slow"))
    free = hw.get("free_disk_gb")
    if free is not None:
        line(free >= 10 or None, "free disk space", f"{free:.0f} GB" + ("" if free >= 10 else
                                                                         " — low; downloads and updates may fail"))
    if s.llm_provider != "ollama":
        return
    need = H.min_ollama_version(cfg)
    if hw.get("ollama_version"):
        good = H.version_at_least(hw["ollama_version"], need)
        line(good, "Ollama version", f"{hw['ollama_version']}" + ("" if good else
             f" — {need} or newer is needed for Gemma 4; update Ollama, then run Install Ananta.command again"))
    stored = UserData().get_settings().get("hw_profile")
    tag, ctx = s.effective_model(), int(s.llm_num_ctx or 16384)
    p = H.plan(hw, profile=stored, cfg=cfg)
    line(None, "recommended for this Mac", f"{p['model'] or 'nothing fits'} (tier {p['tier']}, profile "
         f"{p['profile']}{'' if stored else ', default'}; change with: ananta profile quality|balanced|fast)")
    fit = H.check_fit(tag, ctx, hw, cfg, need_download=False)
    detail = f"{tag} at {ctx} tokens: estimated peak {fit['peak_gb_est'] or '?'} GB"
    if fit.get("gpu_budget_gb"):
        detail += f" of about {fit['gpu_budget_gb']} GB GPU budget"
    line({"ok": True, "tight": None, "unknown": None, "no": False}[fit["level"]], "model fits this Mac",
         detail + (f" — {fit['reason']}" if fit["reason"] else "") + " (estimate; measure with: ananta "
         "validate-hardware)")
    if hw.get("ollama_version"):
        try:
            import httpx
            g = H.gpu_share(httpx.get(ollama_host() + "/api/ps", timeout=3).json(), tag)
        except Exception:
            g = None
        if g and g.get("gpu_fraction") is not None:
            full = g["gpu_fraction"] >= 0.999
            line(full or None, "model loaded on the GPU", "100% GPU" if full else
                 f"only {g['gpu_fraction']:.0%} on the GPU, the rest on the CPU (slow): choose the 'fast' profile or a "
                 "smaller model, and close large apps")


def _mode(p: Path) -> int | None:
    try:
        return p.stat().st_mode & 0o777
    except OSError:
        return None


def _doctor_privacy(line) -> None:
    """Data at rest (D11): owner-only files, where the API key is kept."""
    from .paths import user_db_path
    from .userdata import UserData
    db = user_db_path()
    loose = [p for p in [db.parent, db, db.with_name(db.name + "-wal"), logs_dir(), *logs_dir().glob("*.log"),
                         tls_dir() / "ca.key", tls_dir() / "server.key"]
             if p.exists() and (_mode(p) or 0) & 0o077]
    line(not loose, "private files readable only by you",
         "yes" if not loose else "readable by other accounts: " + ", ".join(str(p) for p in loose)
         + f" (restarting Ananta fixes this, or run: chmod -R go-rwx '{ananta_home()}')")
    where = UserData().secret_storage()
    if where != "none":
        from . import keychain
        line(where == "keychain" or not keychain.available() or None, "external model API key",
             {"keychain": "in the macOS Keychain", "user.db": "in user.db (owner-only file)"}[where])


def _doctor_supply_chain(line) -> None:
    """Pinned models and the installed program (D13)."""
    from .integrity import check_install, verify_models
    from .config import VERSION
    for m in verify_models():
        if m["status"] == "not downloaded":
            continue
        line(True if m["status"] == "ok" else (None if m["status"] == "other revision" else False),
             f"model files: {m['repo']}", m["status"] + (f" ({m['detail']})" if m["detail"] else ""))
    rec = check_install()
    if rec is None:
        line(None, "program files", f"version {VERSION}; no install record (not installed by the installer)")
    else:
        bad = rec["changed"] + rec["removed"]
        line(not bad, "program files", f"version {VERSION}, as installed on {rec['recorded_at']}" if not bad else
             f"{len(bad)} changed or missing since installation (e.g. {', '.join(bad[:3])}); re-run the installer")


def cmd_hardware(a) -> None:
    """Show this Mac's hardware and the model plan for it. Installer checks: --preflight (exit 2 = cannot install
    here), --check-ollama (exit 3 = Ollama too old, 4 = not running)."""
    from . import hardware as H
    cfg = H.tiers_config()
    hw = H.detect()
    if a.check_ollama:
        need = H.min_ollama_version(cfg)
        if not hw.get("ollama_version"):
            _say("Ollama is not running.")
            sys.exit(4)
        if not H.version_at_least(hw["ollama_version"], need):
            _say(f"The installed Ollama is version {hw['ollama_version']}; Ananta needs {need} or newer (for Gemma 4).\n"
                 "Update it: click the Ollama icon in the menu bar › Check for Updates (or download it from "
                 "ollama.com), or quit Ollama, delete it from Applications and run this installer again (it then "
                 "installs a checked copy).")
            sys.exit(3)
        _say(f"Ollama {hw['ollama_version']} (needs {need} or newer): ok.")
        return
    if a.preflight:
        pf = H.preflight(hw, cfg, installed=ollama_models() if hw.get("ollama_version") else [],
                         fresh=not library_db_path().exists())
        _say(f"This Mac: {hw.get('chip') or '?'} · {hw.get('ram_gb') or 0:.0f} GB memory · "
             f"{hw.get('gpu_cores') or '?'} GPU cores · macOS {hw.get('os_version') or '?'} · "
             f"{hw.get('free_disk_gb') or 0:.0f} GB free disk")
        p = pf["plan"]
        if p["model"]:
            _say(f"Language model for this Mac: {p['model']} ({p['profile']} profile, {p['num_ctx']}-token context, "
                 f"about {H.model_info(p['model'], cfg).get('download_gb')} GB download).")
        for n in pf["notes"]:
            _say(f"Note: {n}")
        for pr in pf["problems"]:
            _say(f"Problem: {pr}")
        sys.exit(0 if pf["ok"] else 2)
    stored = None
    try:
        from .userdata import UserData
        stored = UserData().get_settings().get("hw_profile")
    except Exception:
        pass
    plans = {prof: H.plan(hw, prof, cfg) for prof in H.PROFILES}
    if a.json:
        print(json.dumps({"hardware": hw, "profile": stored, "plans": plans,
                          "min_ollama_version": H.min_ollama_version(cfg)}, indent=1))
        return
    _say(f"Chip:        {hw.get('chip') or '?'} ({hw.get('arch')}{', Apple Silicon' if hw.get('apple_silicon') else ''})")
    _say(f"CPU cores:   {hw.get('cpu_cores') or '?'} ({hw.get('perf_cores') or '?'} performance, "
         f"{hw.get('eff_cores') or '?'} efficiency)")
    _say(f"GPU:         {hw.get('gpu_name') or '?'}, {hw.get('gpu_cores') or '?'} cores")
    _say(f"Memory:      {hw.get('ram_gb') or 0:.0f} GB (GPU budget about "
         f"{H.gpu_budget_gb(float(hw.get('ram_gb') or 0), cfg):.1f} GB, estimate)")
    _say(f"OS:          {hw.get('system')} {hw.get('os_version') or ''}")
    _say(f"Free disk:   {hw.get('free_disk_gb') or 0:.0f} GB")
    _say(f"Ollama:      {hw.get('ollama_version') or 'not running'} (needs {H.min_ollama_version(cfg)} or newer)")
    _say(f"Tier:        {plans['balanced']['tier']}; saved profile: {stored or 'none (the tier default is used)'}")
    for prof, p in plans.items():
        if p["model"]:
            _say(f"  {prof:9} {p['model']:28} context {p['num_ctx']:>6}  depth {p['depth']:8} "
                 f"est. peak {p['fit']['peak_gb_est']} GB  {p['fit']['level']}")
        else:
            _say(f"  {prof:9} nothing fits: " + "; ".join(r["reason"] for r in p["rejected"]))
    _say("All memory figures are estimates from config/model_tiers.json; `ananta validate-hardware` measures them.")


def cmd_profile(a) -> None:
    """Show or set the profile: quality | balanced | fast (model + context size + depth), or auto (tier default)."""
    from . import hardware as H
    from .config import Settings
    from .userdata import UserData
    cur = UserData().get_settings()
    if not a.name:
        s = Settings.load(cur)
        _say(f"Profile: {cur.get('hw_profile') or 'none saved (the tier default is used)'}; model "
             f"{s.effective_model()}, context {s.llm_num_ctx}, depth {s.depth}.")
        _say("Set with: ananta profile quality | balanced | fast | auto")
        return
    prof = None if a.name == "auto" else a.name
    if a.no_pull:
        hw = H.detect()
        p = H.plan(hw, profile=prof, installed=ollama_models() if hw.get("ollama_version") else [])
        for r in p["rejected"]:
            _say(f"  skipped {r['tag']}: {r['reason']}")
        if not p["model"]:
            sys.exit("No model fits this Mac for that profile.")
        UserData().set_settings(H.profile_settings(p))
        _say(f"Saved: {p['profile']} → {p['model']}, context {p['num_ctx']}, depth {p['depth']}. "
             "Download the model with `ananta model pull " + p["model"] + "` if it is not installed.")
        return
    r = choose_model(profile=prof or H.plan(H.detect(ollama=lambda: None))["profile"])
    if not r:
        sys.exit(1)
    _say("Restart Ananta to apply: ananta service install (or log out and in).")


def cmd_validate_hardware(a) -> None:
    """Measure this Mac and write a report you can send back. Nothing is sent anywhere."""
    from . import hardware as H
    _say("Ananta hardware validation. This measures this Mac only and sends nothing anywhere; it takes 2–15 minutes "
         "and uses the language model heavily (the fans may run).")
    rep, j, m = H.run_validation(model=a.model, quick=a.quick, turn=not a.no_turn, voice=not a.no_voice,
                                 out_dir=Path(a.out).expanduser() if a.out else None, progress=_say)
    _say("")
    _say(m.read_text(encoding="utf-8"))
    _say(f"Report written to:\n  {m}\n  {j}")


def cmd_verify_models(a) -> None:
    from .integrity import verify_models
    bad = 0
    for m in verify_models(force=True):
        _say(f"  {m['status']:15} {m['repo']}" + (f" — {m['detail']}" if m["detail"] else ""))
        bad += m["status"] in ("modified", "incomplete")
    sys.exit(1 if bad else 0)


def cmd_verify_install(a) -> None:
    from .integrity import check_install, write_install_record
    if a.record:
        _say(f"Recorded the installed program files in {write_install_record()}")
        return
    rec = check_install()
    if rec is None:
        sys.exit("No install record (this copy was not installed by the installer).")
    for k in ("changed", "added", "removed"):
        for f in rec[k]:
            _say(f"  {k:8} {f}")
    sys.exit(1 if rec["changed"] or rec["removed"] else 0)


def cmd_serve(a) -> None:
    import asyncio

    import uvicorn

    from .server.app import create_app
    from .config import Settings
    from .userdata import UserData
    os.umask(0o077)          # every file the server creates (logs, user data, certificates) is owner-only
    _secure_logs()
    from .owner import load_secret
    load_secret(create=True)  # the owner's sign-in secret (PS1), 0600, read by `ananta open`
    a.lan = a.lan or Settings.load(UserData().get_settings()).lan_enabled
    first = lan_plan(a.lan_port, a.ca_port) if a.lan else None
    if a.lan and first is None:
        _say("iPhone access is on, but this Mac has no Wi-Fi or Ethernet address on a private network right now, so "
             "nothing but this Mac can reach Ananta. It opens by itself when the Mac joins one.")
    # one dict, updated in place when the network changes (the app reads its URLs from it)
    lan_info = dict(first) if first else {"nets": []}
    app = create_app(lan=a.lan, lan_info=lan_info if a.lan else None)

    class Server(uvicorn.Server):
        """uvicorn's own signal handling stops only the last server started; Ctrl-C/SIGTERM are handled below."""
        def capture_signals(self):
            import contextlib
            return contextlib.nullcontext()

    def config(asgi, host, port, **kw):
        # proxy_headers off: otherwise uvicorn believes X-Forwarded-For from 127.0.0.1, and a local program could
        # claim any client address (PS1)
        return uvicorn.Config(asgi, host=host, port=port, log_level="warning", proxy_headers=False,
                              forwarded_allow_ips="", server_header=False, **kw)

    main = Server(config(app, "127.0.0.1", a.port, timeout_keep_alive=30))
    _say(f"Ananta is running at http://127.0.0.1:{a.port} (open it with: ananta open)")

    def lan_servers(info: dict) -> list:
        ca, crt, key = make_cert()
        out = []
        for ip in info["binds"]:
            out.append(Server(config(app, ip, a.lan_port, ssl_certfile=str(crt), ssl_keyfile=str(key))))
            # The certificate must be downloadable over plain http before the phone trusts our CA. Serve ONLY that
            # public file (and its instruction page), from a tiny separate listener, and only while the Mac shows
            # its code in Settings › Use on iPhone (and 15 minutes after).
            out.append(Server(config(_ca_app(ca, window=app.state.ananta.ca_window, nets=app.state.lan_nets),
                                     ip, a.ca_port)))
        # the pairing link is not printed: this output goes to the server log. It is shown on the Mac only.
        where = ", ".join(f"{i['name']} {i['ip']}" for i in info["interfaces"])
        _say(f"iPhone access on {where} only (fingerprint {ca_fingerprint(ca)}): open Ananta's Settings › Use on "
             "iPhone on this Mac.")
        return out

    async def run():
        import signal
        loop = asyncio.get_running_loop()
        current: list = []
        tasks: list = []
        stopping = asyncio.Event()

        def stop(*_):
            stopping.set()
            main.should_exit = True
            for s in current:
                s.should_exit = True
        for sig in (signal.SIGINT, signal.SIGTERM):
            try:
                loop.add_signal_handler(sig, stop)
            except (NotImplementedError, RuntimeError):
                pass
        main_task = asyncio.create_task(main.serve())
        info = first
        if info:
            current = lan_servers(info)
            tasks = [asyncio.create_task(s.serve()) for s in current]
        while not main_task.done():
            await asyncio.wait([main_task], timeout=30)
            if main_task.done() or stopping.is_set() or not a.lan:
                continue
            # the Mac changed network (another Wi-Fi, a VPN came up, the address changed): listen on the new
            # addresses only, and answer only the new subnets
            new = lan_plan(a.lan_port, a.ca_port)
            if (new or {}).get("binds") == (info or {}).get("binds") and (new or {}).get("nets") == (info or {}).get("nets"):
                continue
            for s in current:
                s.should_exit = True
            if tasks:
                await asyncio.gather(*tasks, return_exceptions=True)
            current, tasks = [], []
            app.state.lan_nets[:] = [__import__("ipaddress").ip_network(n) for n in (new or {}).get("nets", [])]
            if new:
                app.state.allowed_hosts.update(h.lower() for h in [new["host"], *new["ips"]])
                lan_info.clear()
                lan_info.update(new)
                current = lan_servers(new)
                tasks = [asyncio.create_task(s.serve()) for s in current]
            else:
                lan_info.clear()
                lan_info["nets"] = []
                _say("This Mac left its local network: iPhone access is closed until it joins one again.")
            info = new
        for s in current:
            s.should_exit = True
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)
    asyncio.run(run())


def cmd_open(a) -> None:
    """Open Ananta in this Mac's browser, signed in (PS1): a one-time link, valid for two minutes, signed with the
    secret only this account can read. The link never appears on a command line (other accounts can list those):
    on macOS it is handed to the browser through osascript's standard input."""
    import httpx

    from .owner import launch_url
    if a.print:
        print(launch_url(a.port))
        return
    base = f"http://127.0.0.1:{a.port}"
    up = False
    for _ in range(40):
        try:
            up = httpx.get(base + "/api/health", timeout=2).status_code == 200
        except httpx.HTTPError:
            up = False
        if up:
            break
        time.sleep(0.5)
    if not up:
        sys.exit("Ananta is not running on this Mac. Start it with `ananta service install` (or `ananta serve`), "
                 "then open it again.")
    url = launch_url(a.port)
    if platform.system() == "Darwin":
        r = subprocess.run(["osascript", "-"], input=f'open location "{url}"', text=True, capture_output=True)
        if r.returncode != 0:
            sys.exit(f"Could not open the browser: {r.stderr.strip()}")
        return
    import webbrowser
    if not webbrowser.open(url):
        _say(f"Open this link in your browser within two minutes (it works once):\n{url}")


def _secure_logs() -> None:
    """Logs can hold error details from a conversation: owner-only, like user.db."""
    d = logs_dir()
    try:
        d.chmod(0o700)
        for p in d.iterdir():
            if p.is_file():
                p.chmod(0o600)
    except OSError:
        pass


def _ca_app(ca_path: Path, window: dict | None = None, nets: list | None = None):
    """Minimal app that serves only the public CA certificate (and a short instruction page).

    This listener is plain http (the phone does not trust anything yet), so someone on the same network could swap
    the certificate on the way. The page therefore shows the fingerprint, to compare with the one shown on the Mac
    (Settings › Use on iPhone) and on the iPhone (Settings › General › About › Certificate Trust Settings › the
    certificate › More Details › SHA-256) before turning trust on (D15)."""
    import html as _html

    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse, Response
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

    closed_page = ("""<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ananta</title><body style="font:17px -apple-system,sans-serif;max-width:34em;margin:2em auto;padding:0 1em;line-height:1.5">
<h2 style="font-weight:500">Open Ananta on your Mac first</h2>
<p>On your Mac, open Ananta's <b>Settings › Use on iPhone</b>, then reload this page. The certificate is offered only
while that page shows its code, and for 15 minutes after.</p></body>""")

    @app.middleware("http")
    async def headers(request, call_next):
        import ipaddress
        ip = request.client.host if request.client else ""
        try:
            peer_ok = nets is None or any(ipaddress.ip_address(ip) in n for n in nets)
        except ValueError:
            peer_ok = False
        if not peer_ok:
            resp = HTMLResponse("forbidden", status_code=403)
        elif window is not None and window.get("until", 0) < time.time():
            resp = HTMLResponse(closed_page, status_code=403)
        else:
            resp = await call_next(request)
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Content-Security-Policy"] = "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    @app.get("/")
    @app.get("/ca")
    def page():
        fp = _html.escape(ca_fingerprint(ca_path) or "")
        return HTMLResponse("""<!doctype html><meta name=viewport content="width=device-width,initial-scale=1">
<title>Ananta — trust this computer</title><body style="font:17px -apple-system,sans-serif;max-width:34em;margin:2em auto;padding:0 1em;line-height:1.5">
<h2 style="font-weight:500">Use Ananta on this iPhone</h2>
<ol><li><a href="/ca.crt">Download the certificate</a> and tap <b>Allow</b>.</li>
<li>Open <b>Settings › General › VPN &amp; Device Management</b>, tap <b>Ananta local CA</b>, then <b>Install</b>.</li>
<li>Open <b>Settings › General › About › Certificate Trust Settings</b> and turn on <b>Ananta local CA</b>.</li>
<li>Go back to your Mac's Ananta Settings › Use on iPhone and scan or open the pairing link.</li></ol>
<p><b>Before step 3</b>, check that the certificate's SHA-256 fingerprint (on the iPhone: tap the certificate, then
<b>More Details</b>) matches the one shown in Ananta on your Mac. It should be:</p>
<p style="font:13px ui-monospace,monospace;word-break:break-all">""" + fp + """</p>
<p style="color:#666">If they differ, do not trust it: someone on this network may have replaced it.</p>
<p style="color:#666">This certificate only lets your phone recognise your own Mac on its local network. It is not sent anywhere.</p></body>""")

    @app.get("/ca.crt")
    def crt():
        return Response(ca_path.read_bytes(), media_type="application/x-x509-ca-cert",
                        headers={"Content-Disposition": "attachment; filename=Ananta-local-CA.crt"})
    return app


def cmd_service(a) -> None:
    if platform.system() != "Darwin":
        sys.exit("The login service is for macOS. On other systems run `ananta serve` from your init system.")
    la = Path.home() / "Library" / "LaunchAgents"
    la.mkdir(parents=True, exist_ok=True)
    plist = la / f"{LAUNCHD_LABEL}.plist"
    uid = os.getuid()
    if a.action == "uninstall":
        subprocess.run(["launchctl", "bootout", f"gui/{uid}/{LAUNCHD_LABEL}"], capture_output=True)
        plist.unlink(missing_ok=True)
        _say("Ananta will no longer start automatically.")
        return
    if a.action == "status":
        r = subprocess.run(["launchctl", "print", f"gui/{uid}/{LAUNCHD_LABEL}"], capture_output=True, text=True)
        _say("running" if r.returncode == 0 and "state = running" in r.stdout else
             ("installed" if plist.exists() else "not installed"))
        return
    args = [sys.executable, "-m", "ananta.cli", "serve", "--port", str(a.port)]
    if a.lan:
        args.append("--lan")
    log = logs_dir() / "server.log"
    if not log.exists():
        os.close(os.open(log, os.O_CREAT | os.O_WRONLY, 0o600))
    _secure_logs()
    env = {"PYTHONPATH": str(REPO_ROOT), "ANANTA_HOME": str(ananta_home()),
           "PATH": "/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin"}
    # the service never downloads anything by itself: models are fetched only by explicit commands
    # (setup, voice-setup, model pull), which run outside this environment
    env["ANANTA_OFFLINE"] = "1"
    env["HF_HUB_OFFLINE"] = "1"
    import plistlib     # proper XML escaping: a folder path containing "&" or "<" must not break auto-start
    with open(plist, "wb") as f:
        plistlib.dump({
            "Label": LAUNCHD_LABEL, "ProgramArguments": [str(x) for x in args], "EnvironmentVariables": env,
            "WorkingDirectory": str(REPO_ROOT), "RunAtLoad": True, "KeepAlive": {"SuccessfulExit": False},
            "ProcessType": "Interactive", "StandardOutPath": str(log), "StandardErrorPath": str(log),
            # owner-only files (user.db, logs, certificates): 0o077 masks group and other permissions
            "Umask": 0o077}, f)
    subprocess.run(["launchctl", "bootout", f"gui/{uid}/{LAUNCHD_LABEL}"], capture_output=True)
    # bootout returns before the old job is gone; bootstrapping too early fails with "5: Input/output error"
    for _ in range(40):
        if subprocess.run(["launchctl", "print", f"gui/{uid}/{LAUNCHD_LABEL}"], capture_output=True).returncode != 0:
            break
        time.sleep(0.25)
    for attempt in range(3):
        r = subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(plist)], capture_output=True, text=True)
        if r.returncode == 0:
            break
        time.sleep(1 + attempt)
    else:
        _say(f"launchctl could not start the service: {r.stderr.strip()}")
        sys.exit(1)
    _say(f"Ananta will start automatically at login (log: {log}).")


def cmd_voice_setup(_a=None) -> None:
    """Download speech models now, so voice works offline later. Failure here never blocks text use."""
    ok = True
    for name in ("stt", "tts"):
        try:
            import importlib
            mod = importlib.import_module(f"ananta.voice.{name}")
            fn = getattr(mod, "prefetch", None)
            if fn is None:
                _say(f"  {name}: nothing to prepare")
                continue
            _say(f"Preparing {'speech recognition' if name == 'stt' else 'speech synthesis'} model…")
            r = fn(progress=lambda m: _say("  " + str(m)))
            if isinstance(r, dict) and not r.get("ok", True):
                ok = False
                _say(f"  {name}: not available — {r.get('reason', 'unknown reason')}")
        except Exception as e:
            ok = False
            _say(f"  {name}: could not prepare ({e.__class__.__name__}: {e})")
    if not ok:
        sys.exit(1)


def cmd_ingest(a) -> None:
    import importlib
    for name in a.names:
        mod = importlib.import_module(f"ananta.ingest.{name}")
        _say(f"== {name}")
        out = mod.run()
        if isinstance(out, list):
            _say(f"   {len(out)} editions")


# Sources whose terms allow personal use but not public redistribution: the app does not ship them; this command
# downloads them from their publishers onto this computer (see docs/research/SOURCES_AND_LICENSING.md).
PERSONAL_SOURCES = [
    ("gita_dataset", "Bhagavad Gītā: Sanskrit text, transliteration and classical Sanskrit commentaries", True),
    ("gretil", "Sanskrit texts and commentaries from GRETIL (CC BY-NC-SA 4.0)", False),
    ("regional_ta", "Tamil devotional texts from Project Madurai", False),
    ("dcs", "Digital Corpus of Sanskrit (epics, Purāṇas, Vedic texts; about 1.2 GB download)", True),
]


def cmd_fetch_texts(a) -> None:
    """Download personal-use texts directly from their publishers (idempotent; skips sources already fetched)."""
    import importlib
    marker_dir = ananta_home() / "fetched"
    marker_dir.mkdir(parents=True, exist_ok=True)
    have_git = shutil.which("git") is not None and (sys.platform != "darwin" or subprocess.run(
        ["xcode-select", "-p"], capture_output=True).returncode == 0)
    wanted = set(a.only.split(",")) if getattr(a, "only", None) else None
    if getattr(a, "include_modern", False):
        # opt-in: modern Gītā translations whose authors' works may be public domain in India (see gita_dataset.py)
        os.environ["ANANTA_INCLUDE_MODERN"] = "1"
    changed = False
    for name, label, needs_git in PERSONAL_SOURCES:
        if wanted and name not in wanted:
            continue
        marker = marker_dir / f"{name}.done"
        if marker.exists() and not a.force:
            _say(f"  {label}: already downloaded")
            continue
        if needs_git and not have_git:
            _say(f"  {label}: skipped (needs git: on a Mac, run `xcode-select --install` in Terminal, then open "
                 f"the Ananta installer again; it picks up where it left off)")
            continue
        _say(f"  {label}: downloading and preparing…")
        try:
            mod = importlib.import_module(f"ananta.ingest.{name}")
            out = mod.run()
            marker.write_text(json.dumps({"editions": out if isinstance(out, list) else None,
                                          "at": time.strftime("%Y-%m-%dT%H:%M:%S")}))
            _say(f"    {len(out) if isinstance(out, list) else '?'} editions")
            changed = True
        except Exception as ex:   # one failing source must not block the others
            _say(f"    failed: {ex.__class__.__name__}: {str(ex)[:200]} (the app works without it; retry later)")
    if changed and not getattr(a, "no_build", False):
        cmd_build(argparse.Namespace())
        cmd_embed(argparse.Namespace(backend="onnx", model=None))


def cmd_corpus_export(a) -> None:
    """Maintainers: copy redistributable editions from ANANTA_HOME/corpus into the repo's corpus/ folder."""
    dst = BUNDLED_CORPUS
    dst.mkdir(parents=True, exist_ok=True)
    keep = set(a.rights.split(","))
    n = skipped = 0
    for meta in sorted(corpus_dir().glob("*.meta.json")):
        m = json.loads(meta.read_text(encoding="utf-8"))
        data = meta.with_name(meta.name[:-len(".meta.json")] + ".jsonl.gz")
        if m.get("rights_class") not in keep or not data.exists():
            skipped += 1
            continue
        shutil.copy2(meta, dst / meta.name)
        shutil.copy2(data, dst / data.name)
        n += 1
    _say(f"exported {n} editions to {dst} ({skipped} not redistributable or missing)")


def cmd_catalog_export(a) -> None:
    from .catalog import Catalog
    c = Catalog()
    c.export(Path(a.path))
    _say(json.dumps(c.summary(), indent=1))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="ananta", description="Ananta — scripture library and reflective companion")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("--model")
    s.add_argument("--no-model", action="store_true")
    s.add_argument("--no-embed", action="store_true")
    s.add_argument("--force", action="store_true")
    s.add_argument("--profile", choices=["quality", "balanced", "fast"])
    s.set_defaults(fn=cmd_setup)
    s = sub.add_parser("serve")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--lan", action="store_true")
    s.add_argument("--lan-port", type=int, default=8766)
    s.add_argument("--ca-port", type=int, default=8767)
    s.set_defaults(fn=cmd_serve)
    s = sub.add_parser("open", help="open Ananta in this Mac's browser, signed in")
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--print", action="store_true", help="print the one-time link instead of opening it")
    s.set_defaults(fn=cmd_open)
    sub.add_parser("doctor").set_defaults(fn=lambda a: sys.exit(cmd_doctor(a)))
    sub.add_parser("build").set_defaults(fn=cmd_build)
    s = sub.add_parser("embed")
    s.add_argument("--backend", choices=["onnx", "ollama", "openai"], default="onnx")
    s.add_argument("--model")
    s.set_defaults(fn=cmd_embed)
    s = sub.add_parser("model")
    s.add_argument("action", choices=["recommend", "pull", "use"])
    s.add_argument("tag", nargs="?")
    s.set_defaults(fn=cmd_model)
    s = sub.add_parser("cert")
    s.add_argument("--force", action="store_true")
    s.add_argument("--tailscale", choices=["on", "off"],
                   help="optional: also accept this Mac's Tailscale address (for use away from home)")
    s.set_defaults(fn=cmd_cert)
    sub.add_parser("voice-setup").set_defaults(fn=cmd_voice_setup)
    s = sub.add_parser("ingest")
    s.add_argument("names", nargs="+")
    s.set_defaults(fn=cmd_ingest)
    s = sub.add_parser("fetch-texts", help="download personal-use texts from their publishers")
    s.add_argument("--only")
    s.add_argument("--force", action="store_true")
    s.add_argument("--no-build", action="store_true")
    s.add_argument("--include-modern", action="store_true",
                   help="also fetch Sivananda's and Purohit Swami's Gītā translations and the modern chapter summaries "
                        "(possibly public domain in India; check your own country's law)")
    s.set_defaults(fn=cmd_fetch_texts)
    s = sub.add_parser("corpus-export", help="maintainers: copy redistributable editions into the repo")
    s.add_argument("--rights", default="redistributable")
    s.set_defaults(fn=cmd_corpus_export)
    s = sub.add_parser("catalog-export")
    s.add_argument("path")
    s.set_defaults(fn=cmd_catalog_export)
    s = sub.add_parser("hardware", help="this Mac's chip, memory, GPU, disk, Ollama, and the model plan for it")
    s.add_argument("--json", action="store_true")
    s.add_argument("--preflight", action="store_true", help="(installer) stop if this Mac cannot run Ananta")
    s.add_argument("--check-ollama", action="store_true", help="(installer) stop if Ollama is too old")
    s.set_defaults(fn=cmd_hardware)
    s = sub.add_parser("profile", help="quality | balanced | fast | auto: model, context size and depth")
    s.add_argument("name", nargs="?", choices=["quality", "balanced", "fast", "auto"])
    s.add_argument("--no-pull", action="store_true", help="save the settings without downloading")
    s.set_defaults(fn=cmd_profile)
    s = sub.add_parser("validate-hardware", help="measure this Mac and write a report (sends nothing)")
    s.add_argument("--model", help="model to measure (default: the one in use)")
    s.add_argument("--quick", action="store_true", help="fewer and shorter runs")
    s.add_argument("--no-turn", action="store_true", help="skip the standard guide turn")
    s.add_argument("--no-voice", action="store_true", help="skip speech timing")
    s.add_argument("--out", help="folder for the report (default: <data folder>/reports)")
    s.set_defaults(fn=cmd_validate_hardware)
    sub.add_parser("verify-models", help="check downloaded models against the pinned hashes").set_defaults(
        fn=cmd_verify_models)
    s = sub.add_parser("verify-install", help="check the program files against the installer's record")
    s.add_argument("--record", action="store_true", help="(installer) record the files as installed")
    s.set_defaults(fn=cmd_verify_install)
    s = sub.add_parser("service")
    s.add_argument("action", choices=["install", "uninstall", "status"])
    s.add_argument("--port", type=int, default=8765)
    s.add_argument("--lan", action="store_true")
    s.set_defaults(fn=cmd_service)
    a = p.parse_args(argv)
    a.fn(a)


if __name__ == "__main__":
    main()
