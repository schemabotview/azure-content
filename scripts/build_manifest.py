#!/usr/bin/env python3
"""Generate azure-content/manifest.json — wire each module's notebook `## ` sections
to its scene + per-section overlay (spine / role / highlight / focus).

The notebook is the source of truth for prose; this only *wires*. Headings are read
straight from the notebooks so the manifest can never drift from the actual `## `
text. Re-run after editing a heading. Three modules have a dedicated scene and a real
overlay (01 fundamentals · 02 identity/governance · 06 networking); the other eleven
ride the most topically related scene as a full-strength BACKDROP.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NB = os.path.join(ROOT, "notebooks")
TTS = os.path.join(ROOT, "tts")


def audio_for(module_id, n):
    """Wire a section's narration: return ``audio/<stem>.wav`` for the section at
    1-based notebook order ``n``, or ``None`` when its ``.tts`` is silent / not yet
    authored. Matched by the ``NN-SS`` prefix only — never by the slug — so a heading
    edit can't break the audio wiring. The ``.wav`` itself is generated separately
    (``scripts/colab_generate_audio.ipynb``)."""
    if not os.path.isdir(TTS):
        return None
    prefix = f"{module_id[:2]}-{n:02d}-"
    for f in sorted(os.listdir(TTS)):
        if f.startswith(prefix) and f.endswith(".tts"):
            return f"audio/{f[:-4]}.wav"
    return None


# Outro sections to drop from the slide list. The app turns each `## ` section into
# a slide; per the request, intro/outro sections are NOT slides. The consolidated
# Azure notebooks open straight on real content (no intro section to drop), so this
# only removes the trailing pure-recap closers. The "Choosing the right X" decision
# guides (modules 01/04/08) are kept — they teach real selection criteria, not a recap.
OUTROS = {"Putting it together", "Closing"}


def headings(nb_file):
    nb = json.load(open(os.path.join(NB, nb_file)))
    out = []
    for c in nb["cells"]:
        if c["cell_type"] != "markdown":
            continue
        src = "".join(c["source"]) if isinstance(c["source"], list) else c["source"]
        for line in src.splitlines():
            if line.startswith("## "):
                out.append(line[3:].strip())
    return out


# overlay[heading] = dict(spine?, role?, highlight=[...], focus=str|[...])
MODULES = [
    dict(
        id="01-cloud-and-azure-foundations",
        title="Cloud & Azure Foundations",
        notebook="notebooks/01-cloud-and-azure-foundations.ipynb",
        scene="azure-fundamentals",
        overlay={
            "Cloud service models": dict(spine=True, role="hook", focus="azf-service-models", highlight=["azf-svc-saas", "azf-svc-paas", "azf-svc-iaas"]),
            "Shared responsibility": dict(spine=True, focus="azf-service-models", highlight=["azf-svc-you", "azf-service-models"]),
            "Azure Resource Manager — the control plane": dict(spine=True, focus="azf-connecting", highlight=["azf-connecting", "azf-conn-apis"]),
            "The resource hierarchy": dict(focus="azf-connecting", highlight=["azf-conn-apis"]),
            "Regions, geographies, and availability zones": dict(spine=True, focus="azf-global-infra", highlight=["azf-geography", "azf-region", "azf-az-a", "azf-az-b", "azf-az-c"]),
            "Sovereign clouds": dict(focus="azf-global-infra", highlight=["azf-global-infra"]),
            "Edge and hybrid extensions": dict(spine=True, focus="azf-deployment-models", highlight=["azf-dep-hybrid", "azf-dep-private"]),
            "Choosing a region": dict(spine=True, focus="azf-region", highlight=["azf-region"]),
        },
    ),
    dict(
        id="02-identity-governance-and-access",
        title="Identity, Governance & Access",
        notebook="notebooks/02-identity-governance-and-access.ipynb",
        scene="azure-identity-governance",
        overlay={
            "Microsoft Entra ID": dict(spine=True, role="hook", focus="azid-entra-col", highlight=["azid-entra-col"]),
            "Users and groups": dict(spine=True, focus="azid-human-principals", highlight=["azid-users", "azid-groups", "azid-guests"]),
            "App registrations, service principals & managed identities": dict(spine=True, focus="azid-workload-principals", highlight=["azid-app-reg", "azid-sp", "azid-sys-mi", "azid-ua-mi"]),
            "Conditional Access and MFA": dict(spine=True, focus="azid-signin-plane", highlight=["azid-cond-access", "azid-pim"]),
            "External identities — B2B and B2C": dict(focus="azid-hybrid-sources", highlight=["azid-b2b"]),
            "Hybrid identity — Entra Connect": dict(focus="azid-hybrid-sources", highlight=["azid-entra-connect"]),
            "RBAC — the authorization model": dict(spine=True, focus="azid-rbac-assign", highlight=["azid-rbac-role", "azid-rbac-principal", "azid-rbac-scope"]),
            "Built-in roles and custom roles": dict(focus="azid-rbac-assign", highlight=["azid-rbac-role"]),
            "Azure Policy — declarative guardrails": dict(spine=True, focus="azid-policy", highlight=["azid-policy"]),
            "Policy effects": dict(spine=True, focus="azid-policy", highlight=["azid-pol-deny", "azid-pol-audit", "azid-pol-modify", "azid-pol-dine"]),
            "Management groups, Blueprints & tags": dict(spine=True, focus="azid-arm-col", highlight=["azid-tenant-root", "azid-mg-platform", "azid-mg-workloads"]),
            "Resource locks": dict(focus="azid-lock", highlight=["azid-lock-del", "azid-lock-ro"]),
            "Putting it together": dict(spine=True, focus="azid-handshake", highlight=["azid-handshake"]),
        },
    ),
    dict(
        id="06-networking-vnets-peering-vpn-and-expressroute",
        title="Networking — VNets, Peering, VPN & ExpressRoute",
        notebook="notebooks/06-networking-vnets-peering-vpn-and-expressroute.ipynb",
        scene="azure-network-traffic",
        overlay={
            "Virtual Networks and subnets": dict(spine=True, role="hook", focus="aznet-vnet", highlight=["aznet-vnet", "aznet-agw-subnet", "aznet-private-1", "aznet-private-2"]),
            "NSGs and Application Security Groups": dict(spine=True, focus="aznet-private-1", highlight=["aznet-nsg-agw", "aznet-nsg-1", "aznet-asg-1", "aznet-asg-2"]),
            "Routes — system, user-defined, and BGP": dict(spine=True, focus="aznet-vnet", highlight=["aznet-vnet"]),
            "Egress — Azure Firewall, NVA, NAT Gateway": dict(spine=True, focus="aznet-azure-cloud", highlight=["aznet-front-door"]),
            "VNet peering": dict(spine=True, focus="aznet-vnet", highlight=["aznet-vnet"]),
            "VPN Gateway": dict(spine=True, focus="aznet-azure-cloud", highlight=["aznet-azure-cloud"]),
            "ExpressRoute": dict(spine=True, focus="aznet-azure-cloud", highlight=["aznet-azure-cloud"]),
            "Virtual WAN": dict(focus="aznet-azure-cloud", highlight=["aznet-azure-cloud"]),
            "Service endpoints vs Private Link": dict(spine=True, focus="aznet-vnet", highlight=["aznet-vnet"]),
            "Putting it together": dict(spine=True, focus="aznet-agw", highlight=["aznet-agw", "aznet-vmss-1", "aznet-vmss-2"]),
        },
    ),
    # Modules 03–05, 07–14 have no dedicated scene yet, so each rides the most
    # topically related existing scene as a BACKDROP: full-strength (no highlight/
    # focus, since the scene's node ids don't match this module's content), every
    # section on the spine, the first section the hook. `backdrop=True` drives that
    # default in the section loop below. Give a module its own scene later by adding
    # the scene in graphl-ux and replacing the entry here with a real overlay map.
    dict(
        id="03-compute-core-vms-scale-sets-and-availability",
        title="Compute Core — VMs, Scale Sets & Availability",
        notebook="notebooks/03-compute-core-vms-scale-sets-and-availability.ipynb",
        scene="azure-network-traffic",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="04-app-service-functions-and-containers",
        title="App Service, Functions & Containers",
        notebook="notebooks/04-app-service-functions-and-containers.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="05-storage-blob-files-disks-and-tiers",
        title="Storage — Blob, Files, Disks & Tiers",
        notebook="notebooks/05-storage-blob-files-disks-and-tiers.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="07-traffic-load-balancer-app-gateway-front-door-dns",
        title="Traffic — Load Balancer, App Gateway, Front Door & DNS",
        notebook="notebooks/07-traffic-load-balancer-app-gateway-front-door-dns.ipynb",
        scene="azure-network-traffic",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="08-relational-databases-and-caching",
        title="Relational Databases & Caching",
        notebook="notebooks/08-relational-databases-and-caching.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="09-nosql-and-analytics",
        title="NoSQL & Analytics",
        notebook="notebooks/09-nosql-and-analytics.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="10-integration-and-messaging",
        title="Integration & Messaging",
        notebook="notebooks/10-integration-and-messaging.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="11-security-services",
        title="Security Services",
        notebook="notebooks/11-security-services.ipynb",
        scene="azure-identity-governance",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="12-observability-and-governance",
        title="Observability & Governance",
        notebook="notebooks/12-observability-and-governance.ipynb",
        scene="azure-identity-governance",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="13-devops-ha-dr-and-migration",
        title="DevOps, HA/DR & Migration",
        notebook="notebooks/13-devops-ha-dr-and-migration.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
    dict(
        id="14-well-architected-cost-and-az-104-exam-prep",
        title="Well-Architected, Cost & AZ-104 Exam Prep",
        notebook="notebooks/14-well-architected-cost-and-az-104-exam-prep.ipynb",
        scene="azure-fundamentals",
        backdrop=True,
        overlay={},
    ),
]

presentations = []
for m in MODULES:
    secs = []
    backdrop = m.get("backdrop", False)
    for i, h in enumerate(headings(os.path.basename(m["notebook"]))):
        if h in OUTROS:
            continue  # outro recap — not a slide
        o = m["overlay"].get(h, {})
        # A backdrop module defaults every section onto the spine and makes the
        # first section the hook; an overlaid module takes its flags from the map.
        spine = True if backdrop else bool(o.get("spine", False))
        sec = {"heading": h, "scene": m["scene"], "spine": spine}
        role = o.get("role") or ("hook" if backdrop and i == 0 else None)
        if role:
            sec["role"] = role
        if o.get("highlight"):
            sec["highlight"] = o["highlight"]
        if o.get("focus"):
            sec["focus"] = o["focus"]
        audio = audio_for(m["id"], i + 1)
        if audio:
            sec["audio"] = audio
        secs.append(sec)
    presentations.append({
        "id": m["id"],
        "title": m["title"],
        "notebook": m["notebook"],
        "defaultScene": m["scene"],
        "sections": secs,
    })

# Keep the course in module order regardless of how MODULES is listed, since the
# app flattens presentations into one continuous page list in array order.
presentations.sort(key=lambda p: p["id"])

manifest = {
    "concept": "Azure",
    "design": "DESIGN.md",
    "scenes": [
        {"id": "azure-fundamentals", "title": "Azure Foundations — the cloud, end to end", "status": "built"},
        {"id": "azure-identity-governance", "title": "Azure Identity & Governance — Entra, scope & RBAC", "status": "built"},
        {"id": "azure-network-traffic", "title": "Azure Network Traffic — Front Door → VNet (NSG vs ASG)", "status": "built"},
    ],
    "presentations": presentations,
}

out = os.path.join(ROOT, "manifest.json")
with open(out, "w") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False)
    f.write("\n")
print(f"wrote {out}: {len(presentations)} modules, {sum(len(p['sections']) for p in presentations)} sections")
