"""docker-compose.yml and the recipes agree on what the `monitoring` profile holds."""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OPTIONAL = {"monitoring"}


class MonitoringProfile(unittest.TestCase):
    def setUp(self):
        text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
        text = text.split("\nservices:\n", 1)[1].split("\nvolumes:\n", 1)[0]
        parts = re.split(r"(?m)^  ([\w-]+):\n", text)
        self.services = dict(zip(parts[1::2], parts[2::2]))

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
