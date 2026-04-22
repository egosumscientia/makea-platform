import json
import logging
import queue
import threading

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
        self._messages: queue.Queue[tuple[str, str, dict] | None] = queue.Queue(maxsize=10000)
        self._worker: threading.Thread | None = None

    def start(self) -> None:
        if self._running:
            return
        logger.info("Starting MQTT client", extra={"host": settings.mqtt_host, "port": settings.mqtt_port})
        self._client.connect(settings.mqtt_host, settings.mqtt_port, settings.mqtt_keepalive)
        self._worker = threading.Thread(target=self._process_messages, name="mqtt-telemetry-worker", daemon=True)
        self._worker.start()
        self._client.loop_start()
        self._running = True

    def stop(self) -> None:
        if not self._running:
            return
        self._client.loop_stop()
        self._client.disconnect()
        self._messages.put(None)
        if self._worker:
            self._worker.join(timeout=5)
            self._worker = None
        self._running = False

    def publish_command(self, device_serial: str, command_id: str, command_type: str, payload: dict) -> bool:
        topic = f"{settings.mqtt_topic_base}/devices/{device_serial}/commands"
        message = {"id": command_id, "type": command_type, "payload": payload}
        result = self._client.publish(topic, json.dumps(message), qos=1)
        if result.rc != mqtt.MQTT_ERR_SUCCESS:
            raise RuntimeError(f"MQTT publish failed with code {result.rc}")
        logger.info("MQTT command published", extra={"topic": topic, "command_id": command_id})
        return True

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
            self._messages.put_nowait((client_code, device_serial, payload))
        except queue.Full:
            logger.exception("MQTT telemetry queue is full")
        except Exception as exc:  # noqa: BLE001
            logger.exception("Failed to process MQTT message", exc_info=exc)

    def _process_messages(self) -> None:
        import asyncio

        while True:
            item = self._messages.get()
            if item is None:
                return
            client_code, device_serial, payload = item
            try:
                asyncio.run(telemetry_service.persist_payload(client_code, device_serial, payload))
            except Exception as exc:  # noqa: BLE001
                logger.exception("Failed to persist MQTT telemetry", exc_info=exc)


class DisabledMQTTService:
    def start(self) -> None:
        return

    def stop(self) -> None:
        return

    def publish_command(self, device_serial: str, command_id: str, command_type: str, payload: dict) -> bool:
        logger.info(
            "MQTT disabled; command queued without publish",
            extra={"serial": device_serial, "command_id": command_id, "command_type": command_type},
        )
        return False


mqtt_service: MQTTService | DisabledMQTTService = MQTTService() if settings.mqtt_enabled else DisabledMQTTService()
