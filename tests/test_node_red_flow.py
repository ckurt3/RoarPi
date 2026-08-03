import json
from pathlib import Path
import unittest


FLOW_PATH = Path(__file__).parents[1] / "node_red" / "half-bath-jungle.json"
MOTION_ENTITY = "binary_sensor.replace_with_bathroom_motion"


class NodeRedFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.nodes = json.loads(FLOW_PATH.read_text())

    def test_flow_uses_the_documented_motion_placeholder(self) -> None:
        state_nodes = [
            node for node in self.nodes if node["type"] == "server-state-changed"
        ]

        self.assertEqual(len(state_nodes), 2)
        self.assertTrue(
            all(MOTION_ENTITY in node["entities"]["entity"] for node in state_nodes)
        )
        self.assertTrue(all(node["server"] == "" for node in state_nodes))

        action_nodes = [
            node for node in self.nodes if node["type"] == "api-call-service"
        ]
        self.assertTrue(all(node["server"] == "" for node in action_nodes))

    def test_clear_branch_waits_five_continuous_minutes(self) -> None:
        clear_node = next(node for node in self.nodes if node["id"] == "roarpi_motion_off")

        self.assertEqual(clear_node["ifState"], "off")
        self.assertEqual(clear_node["for"], "5")
        self.assertEqual(clear_node["forUnits"], "minutes")

    def test_mqtt_commands_are_retained_and_opposite(self) -> None:
        action_nodes = [
            node
            for node in self.nodes
            if node["id"] in {"roarpi_mqtt_on", "roarpi_mqtt_off"}
        ]
        payloads = {json.loads(node["data"])["payload"] for node in action_nodes}

        self.assertEqual(payloads, {"ON", "OFF"})
        for node in action_nodes:
            data = json.loads(node["data"])
            self.assertEqual(data["topic"], "roarpi/ambient/set")
            self.assertTrue(data["retain"])
            self.assertEqual(data["qos"], 1)

    def test_dinosaur_roar_is_a_non_retained_one_shot(self) -> None:
        roar = next(node for node in self.nodes if node["id"] == "roarpi_mqtt_roar")
        data = json.loads(roar["data"])

        self.assertEqual(data["topic"], "roarpi/roar/play")
        self.assertEqual(data["payload"], "PLAY")
        self.assertEqual(data["qos"], 1)
        self.assertFalse(data["retain"])

        trigger = next(node for node in self.nodes if node["id"] == "roarpi_roar_test")
        self.assertEqual(trigger["payload"], "PLAY")
        self.assertEqual(trigger["wires"], [["roarpi_mqtt_roar"]])


if __name__ == "__main__":
    unittest.main()
