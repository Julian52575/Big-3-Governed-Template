"""docker-compose.yml: what each environment holds, and what each service may do."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPTIONAL = {"monitoring"}


def read_services():
    text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    text = text.split("\nservices:\n", 1)[1].split("\nnetworks:\n", 1)[0]
    parts = re.split(r"(?m)^  ([\w-]+):\n", text)
    return dict(zip(parts[1::2], parts[2::2]))


class Privileges(unittest.TestCase):
    def setUp(self):
        self.services = read_services()

    def test_every_service_is_locked_down(self):
        for name, body in self.services.items():
            self.assertRegex(body, r"(?m)^    <<: \*(locked-down|dev-service)$", name)
            self.assertNotIn("privileged:", body, name)

    def test_only_the_filter_holds_the_docker_socket(self):
        self.assertEqual([n for n, body in self.services.items() if "docker.sock" in body], ["docker-api"])

    def test_only_the_proxy_and_monitoring_reach_the_filter(self):
        reach = {n for n, body in self.services.items() if re.search(r"(?m)^    networks: .*docker-api", body)}
        self.assertEqual(reach, {"docker-api", "proxy", "monitoring"})

    def test_the_filter_only_lets_reads_through(self):
        body = self.services["docker-api"]
        self.assertEqual(set(re.findall(r"-allow(GET|HEAD|[A-Z]+)=", body)), {"GET", "HEAD"})
        allow = re.compile(re.search(r"-allowGET=(\S+)", body).group(1))
        for path in ("version", "events", "containers/json", "containers/ab12/json", "containers/ab12/stats"):
            self.assertTrue(allow.fullmatch(f"/v1.47/{path}"), path)
        for path in ("containers/ab12/archive", "containers/ab12/logs", "images/json", "containers/json/../../images/json"):
            self.assertFalse(allow.fullmatch(f"/v1.47/{path}"), path)


class MonitoringProfile(unittest.TestCase):
    def setUp(self):
        self.services = read_services()

    def test_base_is_everything_but_the_monitoring(self):
        optional = {name for name, body in self.services.items() if "    profiles:" in body}
        self.assertEqual(optional, OPTIONAL)
        self.assertIn("profiles: [monitoring]", self.services["monitoring"])

    def test_base_needs_no_grafana_password(self):
        # compose resolves variables of services it does not start
        self.assertNotIn("${GRAFANA_ADMIN_PASSWORD:?", self.services["monitoring"])

    def test_base_does_not_depend_on_the_monitoring(self):
        # compose refuses to start a service whose dependency is not in the profile
        for name in set(self.services) - OPTIONAL:
            depends = re.search(r"(?m)^    depends_on:\n((?:      .+\n)+)", self.services[name])
            if depends:
                self.assertEqual(set(re.findall(r"(?m)^      ([\w-]+):", depends.group(1))) & OPTIONAL, set(), name)

    def test_only_dev_up_leaves_the_monitoring_out(self):
        justfile = (ROOT / "justfile").read_text(encoding="utf-8")
        recipes = re.findall(r"(?m)^([\w-]+)[^\n:]*:(?: [\w -]+)?\n((?:    .*\n|\n)+)", justfile)
        self.assertEqual([name for name, body in recipes if "{{compose-base}}" in body], ["dev_up"])
        self.assertIn('--profile monitoring"', justfile)

    def test_mount_points_exist_before_docker_creates_them(self):
        # Docker creates a missing one as root, and npm on the host then fails
        justfile = (ROOT / "justfile").read_text(encoding="utf-8")
        mounted = set(re.findall(r"(?m)^      - ([\w-]+)-node-modules:/app/node_modules", "".join(self.services.values())))
        self.assertTrue(mounted)
        for service in mounted:
            self.assertIn(f"{service}/node_modules", justfile)
        self.assertEqual(len(re.findall(r"(?m)^dev_up\S* \*args: _mount-points$", justfile)), 2)

    def test_cpu_is_read_from_the_counter(self):
        # the ready-made ratio is an average since the container started
        dashboard = (ROOT / "monitoring/dashboard.json").read_text(encoding="utf-8")
        self.assertIn("rate(container_cpu_usage_nanoseconds_total", dashboard)
        self.assertNotIn("container_cpu_utilization", dashboard)

    def test_monitoring_knows_the_project_name(self):
        # the container metrics are filtered by it; compose fills it in
        self.assertIn("COMPOSE_PROJECT: ${COMPOSE_PROJECT_NAME}", self.services["monitoring"])


class Dashboard(unittest.TestCase):
    def test_panels_are_valid(self):
        dashboard = json.loads((ROOT / "monitoring/dashboard.json").read_text(encoding="utf-8"))
        ids = [p["id"] for p in dashboard["panels"]]
        self.assertEqual(len(ids), len(set(ids)))
        for panel in dashboard["panels"]:
            self.assertTrue(all(t["expr"] for t in panel["targets"]), panel["title"])


if __name__ == "__main__":
    unittest.main()
