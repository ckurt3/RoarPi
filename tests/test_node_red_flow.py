import json
from pathlib import Path
import unittest


FLOW_PATH = Path(__file__).parents[1] / "node_red" / "half-bath-jungle.json"
MOTION_ENTITY = "binary_sensor.replace_with_bathroom_motion"
TOILET_LID_ENTITY = "binary_sensor.replace_with_toilet_lid"
AUTO_ENTITY = "input_boolean.roarpi_auto"


class NodeRedFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.nodes = json.loads(FLOW_PATH.read_text())

    def test_flow_uses_the_documented_motion_placeholder(self) -> None:
        motion_nodes = [
            node
            for node in self.nodes
            if node["id"] in {"roarpi_motion_on", "roarpi_motion_off"}
        ]

        self.assertEqual(len(motion_nodes), 2)
        self.assertTrue(
            all(MOTION_ENTITY in node["entities"]["entity"] for node in motion_nodes)
        )

        toilet = self._node("roarpi_toilet_open")
        self.assertEqual(toilet["entities"]["entity"], [TOILET_LID_ENTITY])

        ha_nodes = [
            node
            for node in self.nodes
            if node["type"]
            in {"server-state-changed", "api-call-service", "api-current-state"}
        ]
        self.assertTrue(all(node["server"] == "" for node in ha_nodes))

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

    def test_auto_switch_gates_jungle_on_and_toilet_roar(self) -> None:
        for gate_id, source_id, target_id in [
            ("roarpi_auto_gate_jungle", "roarpi_motion_on", "roarpi_mqtt_on"),
            ("roarpi_auto_gate_roar", "roarpi_toilet_open", "roarpi_mqtt_roar"),
        ]:
            gate = self._node(gate_id)
            self.assertEqual(gate["type"], "api-current-state")
            self.assertEqual(gate["entity_id"], AUTO_ENTITY)
            self.assertEqual(gate["halt_if"], "on")
            self.assertEqual(gate["wires"], [[target_id], []])
            self.assertEqual(self._node(source_id)["wires"][0], [gate_id])

    def test_vacancy_off_is_not_gated(self) -> None:
        self.assertEqual(
            self._node("roarpi_motion_off")["wires"][0], ["roarpi_mqtt_off"]
        )

    def test_turning_auto_off_stops_the_jungle(self) -> None:
        auto_off = self._node("roarpi_auto_off")

        self.assertEqual(auto_off["entities"]["entity"], [AUTO_ENTITY])
        self.assertEqual(auto_off["ifState"], "off")
        self.assertFalse(auto_off["outputInitially"])
        self.assertEqual(auto_off["wires"][0], ["roarpi_mqtt_off"])

    def test_toilet_lid_roar_does_not_fire_on_startup(self) -> None:
        toilet = self._node("roarpi_toilet_open")

        self.assertEqual(toilet["ifState"], "on")
        self.assertFalse(toilet["outputInitially"])
        self.assertTrue(toilet["outputOnlyOnStateChange"])

    def _node(self, node_id: str) -> dict:
        return next(node for node in self.nodes if node["id"] == node_id)


if __name__ == "__main__":
    unittest.main()
