# Node-RED flow

`half-bath-jungle.json` is a reusable export with its Home Assistant server,
motion entity, and toilet-lid entity intentionally left unconfigured. Before
importing it, create a Home Assistant toggle helper named **RoarPi Auto**
(`input_boolean.roarpi_auto`). After importing, select your Home Assistant
server on every Home Assistant node, replace
`binary_sensor.replace_with_bathroom_motion` on both motion nodes, and replace
`binary_sensor.replace_with_toilet_lid` on the toilet-lid node.

The export uses:

- `server-state-changed` version 6
- `api-current-state` version 3
- `api-call-service` version 7

The flow has these branches:

1. Occupancy becomes `on` and, if RoarPi Auto is on, publishes retained `ON`
   to `roarpi/ambient/set` immediately.
2. Occupancy stays `off` continuously for five minutes and publishes retained
   `OFF`. Any new occupancy before five minutes cancels that pending event.
   This branch ignores RoarPi Auto, so a visit always ends cleanly.
3. The toilet lid opens and, if RoarPi Auto is on, publishes a non-retained
   roar. The lid node does not output on startup, so a Node-RED or Home
   Assistant restart with the lid open does not roar.
4. RoarPi Auto turns off and publishes retained `OFF`, stopping any jungle.

RoarPi Auto is a plain `input_boolean`, so Home Assistant restores its last
state after a restart. To control it from Apple Home, add the `input_boolean`
domain and `input_boolean.roarpi_auto` to a HomeKit Bridge include list; it
appears as a switch.

Manual triggers, such as the test inject or a Zigbee button that publishes
`PLAY` to `roarpi/roar/play`, are intentionally not gated by RoarPi Auto.

Both state nodes enable `outputOnlyOnStateChange`, so continued motion while
occupied does not publish another `ON` or reroll the current ambience.

The MQTT publish is performed by Home Assistant's `mqtt.publish` action, so the
flow does not need a second broker credential stored in Node-RED.
