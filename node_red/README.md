# Node-RED flow

`half-bath-jungle.json` is a reusable export with its Home Assistant server and
motion entity intentionally left unconfigured. After importing it, select your
Home Assistant server on all five Home Assistant nodes and replace
`binary_sensor.replace_with_bathroom_motion` on both state-change nodes.

The export uses:

- `server-state-changed` version 6
- `api-call-service` version 7

The flow has two explicit branches:

1. Occupancy becomes `on` and publishes retained `ON` to
   `roarpi/ambient/set` immediately.
2. Occupancy stays `off` continuously for five minutes and publishes retained
   `OFF`. Any new occupancy before five minutes cancels that pending event.

Both state nodes enable `outputOnlyOnStateChange`, so continued motion while
occupied does not publish another `ON` or reroll the current ambience.

The MQTT publish is performed by Home Assistant's `mqtt.publish` action, so the
flow does not need a second broker credential stored in Node-RED.
