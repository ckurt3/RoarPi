# Node-RED flow

`half-bath-jungle.json` targets the existing Node-RED Home Assistant server
configuration named `Home Assistant` (`eece7e7f.6b09e`). It uses the same
Home Assistant node versions already present in the UBE flow:

- `server-state-changed` version 6
- `api-call-service` version 7

The flow has two explicit branches:

1. Occupancy becomes `on` and publishes retained `ON` to
   `roarpi/ambient/set` immediately.
2. Occupancy stays `off` continuously for five minutes and publishes retained
   `OFF`. Any new occupancy before five minutes cancels that pending event.

The MQTT publish is performed by Home Assistant's `mqtt.publish` action, so the
flow does not need a second broker credential stored in Node-RED.
