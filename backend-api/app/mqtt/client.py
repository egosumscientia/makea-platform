import json
import logging

import paho.mqtt.client as mqtt

from app.core.config import settings
from app.services.telemetry_service import telemetry_service

logger = logging.getLogger(__name__)


class MQTTService:
    def __init__(self) -> None:
        self._client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=settings.mqtt_client_id)
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message
        self._client.on_disconnect = self._on_disconnect
        if settings.mqtt_username:
            self._client.username_pw_set(settings.mqtt_username, settings.mqtt_password)
        self._running = False

    def start(self) -> None:
        if self._running:
            return
        logger.info("Starting MQTT client", extra={"host": settings.mqtt_host, "port": settings.mqtt_port})
        self._client.connect(settings.mqtt_host, settings.mqtt_port, settings.mqtt_keepalive)
        self._client.loop_start()
        self._running = True

    def stop(self) -> None:
        if not self._running:
            return
        self._client.loop_stop()
        self._client.disconnect()
        self._running = False

    def _on_connect(self, client: mqtt.Client, *_args) -> None:
        topic = f"{settings.mqtt_topic_base}/+/+/telemetry"
        client.subscribe(topic)
        logger.info("MQTT connected and subscribed", extra={"topic": topic})

    def _on_disconnect(self, _client: mqtt.Client, *_args) -> None:
        logger.warning("MQTT disconnected")

    def _on_message(self, _client: mqtt.Client, _userdata, msg: mqtt.MQTTMessage) -> None:
        try:
            parts = msg.topic.split("/")
            if len(parts) != 4 or parts[3] != "telemetry":
                return
            _, client_code, device_serial, _ = parts
            payload = json.loads(msg.payload.decode("utf-8"))
            # Persist in async context.
            import asyncio

            asyncio.run(telemetry_service.persist_payload(client_code, device_serial, payload))
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to process MQTT message", exc_info=exc)


mqtt_service = MQTTService()
