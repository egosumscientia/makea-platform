from types import SimpleNamespace

import pytest
import paho.mqtt.client as mqtt

from app.mqtt.client import MQTTService


class PublishResult:
    rc = mqtt.MQTT_ERR_SUCCESS


class FakeClient:
    def __init__(self) -> None:
        self.published: list[tuple[str, str, int]] = []
        self.subscriptions: list[str] = []

    def publish(self, topic: str, payload: str, qos: int = 0) -> PublishResult:
        self.published.append((topic, payload, qos))
        return PublishResult()

    def subscribe(self, topic: str) -> None:
        self.subscriptions.append(topic)


def test_publish_command_uses_device_command_topic() -> None:
    service = MQTTService()
    fake_client = FakeClient()
    service._client = fake_client

    published = service.publish_command("SN-001", "cmd-1", "restart", {"delay": 1})

    assert published is True
    assert fake_client.published == [
        ("ma/devices/SN-001/commands", '{"id": "cmd-1", "type": "restart", "payload": {"delay": 1}}', 1)
    ]


def test_on_message_queues_valid_telemetry() -> None:
    service = MQTTService()
    msg = SimpleNamespace(topic="ma/client-a/SN-001/telemetry", payload=b'{"status":"OK","metrics":{"v":24.0}}')

    service._on_message(None, None, msg)

    assert service._messages.get_nowait() == ("client-a", "SN-001", {"status": "OK", "metrics": {"v": 24.0}})


@pytest.mark.parametrize("topic", ["ma/client-a/SN-001/state", "ma/client-a/telemetry"])
def test_on_message_ignores_unexpected_topics(topic: str) -> None:
    service = MQTTService()
    msg = SimpleNamespace(topic=topic, payload=b'{"status":"OK"}')

    service._on_message(None, None, msg)

    assert service._messages.empty()
