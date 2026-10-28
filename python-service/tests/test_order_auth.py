import os
import unittest
from copy import deepcopy

from app.main import ORDERS, app


class OrderAuthTests(unittest.TestCase):
    def setUp(self):
        self.orders = deepcopy(ORDERS)
        os.environ["ORDER_AUTH_ALICE"] = "alice-test-credential"
        os.environ["ORDER_AUTH_BOB"] = "bob-test-credential"
        self.client = app.test_client()

    def tearDown(self):
        ORDERS.clear()
        ORDERS.update(self.orders)
        os.environ.pop("ORDER_AUTH_ALICE", None)
        os.environ.pop("ORDER_AUTH_BOB", None)

    def test_caller_supplied_identity_header_is_rejected(self):
        response = self.client.get("/api/orders", headers={"X-User-Id": "alice"})
        self.assertEqual(response.status_code, 401)

        changed = self.client.patch(
            "/api/orders/1001",
            headers={"X-User-Id": "alice"},
            json={"item": "changed", "total": 1},
        )
        self.assertEqual(changed.status_code, 401)
        self.assertEqual(ORDERS["1001"]["item"], "widget")
        self.assertEqual(ORDERS["1001"]["total"], 42.0)

    def test_missing_credential_configuration_fails_closed(self):
        os.environ.pop("ORDER_AUTH_ALICE", None)
        os.environ.pop("ORDER_AUTH_BOB", None)
        response = self.client.get(
            "/api/orders",
            headers={"Authorization": "Bearer alice-test-credential"},
        )
        self.assertEqual(response.status_code, 401)

    def test_verified_user_lists_only_owned_orders(self):
        response = self.client.get(
            "/api/orders",
            headers={"Authorization": "Bearer alice-test-credential"},
        )
        self.assertEqual(response.status_code, 200)
        body = response.get_json()
        self.assertEqual([order["id"] for order in body], ["1001"])

    def test_verified_user_cannot_read_another_users_order(self):
        response = self.client.get(
            "/api/orders/1002",
            headers={"Authorization": "Bearer alice-test-credential"},
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(ORDERS["1002"]["item"], "gadget")

    def test_verified_user_cannot_update_another_users_order(self):
        response = self.client.patch(
            "/api/orders/1002",
            headers={"Authorization": "Bearer alice-test-credential"},
            json={"item": "changed", "total": 1},
        )
        self.assertEqual(response.status_code, 404)
        self.assertEqual(ORDERS["1002"]["item"], "gadget")
        self.assertEqual(ORDERS["1002"]["total"], 18.5)

    def test_owner_can_read_and_update_own_order(self):
        headers = {"Authorization": "Bearer bob-test-credential"}
        read = self.client.get("/api/orders/1002", headers=headers)
        self.assertEqual(read.status_code, 200)
        self.assertEqual(read.get_json()["owner"], "bob")

        updated = self.client.patch(
            "/api/orders/1002",
            headers=headers,
            json={"item": "updated-gadget"},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.get_json()["item"], "updated-gadget")
        self.assertEqual(ORDERS["1001"]["item"], "widget")


if __name__ == "__main__":
    unittest.main()
