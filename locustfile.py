"""Locust load testing script for Voice-First Multilingual Agricultural Assistant.

Run locally against the API server:
    locust -f locustfile.py --host=http://localhost:8000
Headless benchmark example:
    locust -f locustfile.py --host=http://localhost:8000 --headless -u 20 -r 5 -t 30s
"""

import random

from locust import HttpUser, between, task

SAMPLE_QUERIES = [
    ("कापूस पिकात पाने पिवळी का पडतात आणि काय उपाय करावा?", "mr"),
    ("अकोला मार्केट मध्ये कापूस चा काय भाव आहे?", "mr"),
    ("नागपूर में मौसम कैसा रहेगा क्या बारिश होगी?", "hi"),
    ("गेहूं की बुवाई के लिए सही समय और खाद की मात्रा बताएं?", "hi"),
    ("मंगळ ग्रहावर शेती कशी करावी?", "mr"),
]


class FarmerSimulatorUser(HttpUser):
    """Simulates concurrent rural farmers querying the assistant."""

    wait_time = between(1.0, 3.0)

    @task(1)
    def check_health(self) -> None:
        self.client.get("/api/v1/health", name="/api/v1/health")

    @task(5)
    def send_simulator_query(self) -> None:
        query, lang = random.choice(SAMPLE_QUERIES)
        phone = f"+9198220{random.randint(10000, 99999)}"
        self.client.post(
            "/api/v1/simulator/message",
            data={
                "text": query,
                "phone": phone,
                "language": lang,
            },
            name="/api/v1/simulator/message",
        )

    @task(1)
    def check_metrics(self) -> None:
        self.client.get("/metrics", name="/metrics")
