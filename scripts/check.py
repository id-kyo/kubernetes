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


def main():
    components = ROOT / "kubernetes-components"
    web = load(components / "pods/pod-definition.yml")
    for path in (components / "services").glob("*.yml"):
        selector = load(path)["spec"]["selector"]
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
        ])
        objects = {doc["kind"]: doc for doc in yaml.safe_load_all(result) if doc}
        deploy = objects["Deployment"]
        assert ("replicas" in deploy["spec"]) != enabled
        assert ("HorizontalPodAutoscaler" in objects) == enabled
        if enabled:
            check_target(objects["HorizontalPodAutoscaler"], deploy)
    print("Services, HPAs e chart verificados.")


if __name__ == "__main__":
    main()
