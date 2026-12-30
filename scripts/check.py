"""Verifica relações entre os exemplos locais sem consultar um cluster."""
from pathlib import Path
from subprocess import check_output, run

import yaml

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "projects/helm/hpa-deployment"


def load(path):
    return yaml.safe_load(path.read_text())


def check_target(hpa, deployment):
    target = hpa["spec"]["scaleTargetRef"]
    assert hpa["apiVersion"] == "autoscaling/v2"
    assert target["name"] == deployment["metadata"]["name"]
    assert target["kind"] == deployment["kind"] == "Deployment"
    assert target["apiVersion"] == deployment["apiVersion"]
    pod = deployment["spec"]["template"]["spec"]
    for metric in hpa["spec"]["metrics"]:
        resource = metric["resource"]["name"]
        assert all(resource in c["resources"]["requests"] for c in pod["containers"])


def check_routes(mode):
    manifests = check_output(["kubectl", "kustomize", ROOT / "projects/traefik" / mode])
    items = {(x["kind"], x["metadata"]["name"]): x["spec"] for x in yaml.safe_load_all(manifests)}
    route = items["HTTPRoute", "entrega"]
    parent = route["parentRefs"][0]
    gateway = items["Gateway", parent["name"]]
    controller = load(ROOT / "projects/traefik/controller.yaml")
    assert controller["service"]["spec"]["type"] == "ClusterIP"
    assert gateway["gatewayClassName"] == controller["gatewayClass"]["name"]
    listener = gateway["listeners"][0]
    assert listener["name"] == parent["sectionName"]
    assert listener["port"] == controller["ports"][listener["name"]]["port"]
    assert route["hostnames"] == ["entrega.test"]
    rules = route["rules"]
    expected = {"stable-echo": 100}
    if mode == "canary":
        expected = {"stable-echo": 90, "preview-echo": 10}
        assert len(rules) == 2
        assert rules[0]["matches"][0]["headers"] == [
            {"name": "X-Preview", "type": "Exact", "value": "true"}
        ]
        assert [ref["name"] for ref in rules[0]["backendRefs"]] == ["preview-echo"]
    else:
        assert len(rules) == 1
    assert {b["name"]: b["weight"] for b in rules[-1]["backendRefs"]} == expected
    for rule in rules:
        for ref in rule["backendRefs"]:
            svc = items["Service", ref["name"]]
            assert ref["port"] == svc["ports"][0]["port"]
    for name in ("preview-echo", "stable-echo"):
        svc = items["Service", name]
        targets = [n for (kind, n), spec in items.items() if kind == "Deployment"
                   and svc["selector"].items() <= spec["template"]["metadata"]["labels"].items()]
        assert targets == [name], targets
        container = items["Deployment", name]["template"]["spec"]["containers"][0]
        assert svc["ports"][0]["targetPort"] == container["ports"][0]["name"]
    return {k: v for k, v in items.items() if k[0] != "HTTPRoute"}


def main():
    assert check_routes("base") == check_routes("canary")
    components = ROOT / "kubernetes-components"
    probes = load(components / "pods/probe-health-check/probe-definition.yml")
    container = probes["spec"]["containers"][0]
    assert container["readinessProbe"]["httpGet"] == {"path": "/health", "port": "http"}
    assert container["livenessProbe"]["httpGet"] == {"path": "/", "port": "http"}
    port = next(p for p in container["ports"] if p["name"] == "http")
    env = {v["name"]: v["value"] for v in container["env"]}
    assert int(env["WHOAMI_PORT_NUMBER"]) == port["containerPort"] == 8080
    web = load(components / "pods/pod-definition.yml")
    for path in (components / "services").glob("*.yml"):
        selector = load(path)["spec"]["selector"]
        assert load(path)["spec"]["ports"][0]["targetPort"] == web["spec"]["containers"][0]["ports"][0]["name"]
        assert selector.items() <= web["metadata"]["labels"].items(), path

    lab = ROOT / "projects/hpa"
    for path in [*lab.glob("hpa-*.yaml"), components / "deployments/hpa.yaml"]:
        check_target(load(path), load(lab / "deployment.yaml"))

    run(["sh", "-n", ROOT / "projects/external-probe/external-check.sh"], check=True)
    run(["helm", "lint", CHART, "--strict"], check=True)
    for enabled in (False, True):
        result = check_output([
            "helm", "template", "lab", CHART,
            "--set", f"autoscaling.enabled={str(enabled).lower()}",
            "--set", f"ingress.enabled={str(enabled).lower()}",
        ])
        objects = {doc["kind"]: doc for doc in yaml.safe_load_all(result) if doc}
        deploy = objects["Deployment"]
        assert ("replicas" in deploy["spec"]) != enabled
        assert ("HorizontalPodAutoscaler" in objects) == enabled
        if enabled:
            ingress = objects["Ingress"]
            assert ingress["apiVersion"] == "networking.k8s.io/v1"
            assert ingress["spec"]["ingressClassName"] == "lab-traefik"
            backend = ingress["spec"]["rules"][0]["http"]["paths"][0]["backend"]["service"]
            assert backend["name"] == objects["Service"]["metadata"]["name"]
            assert backend["port"]["number"] == objects["Service"]["spec"]["ports"][0]["port"]
            check_target(objects["HorizontalPodAutoscaler"], deploy)
    print("Traefik, Services, HPAs e chart verificados.")


if __name__ == "__main__":
    main()
