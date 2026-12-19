from fastapi.testclient import TestClient
import main

client = TestClient(main.app)


def test_new_payment():
    response = client.post(
        "/payments",
        json={"amount": 100},
        headers={"Idempotency-Key": "key1"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    print("Test 1 Passed")


def test_duplicate_payment():
    first = client.post(
        "/payments",
        json={"amount": 200},
        headers={"Idempotency-Key": "key2"}
    )

    second = client.post(
        "/payments",
        json={"amount": 200},
        headers={"Idempotency-Key": "key2"}
    )

    assert first.json() == second.json()
    print("Test 2 Passed")


def test_different_keys():
    first = client.post(
        "/payments",
        json={"amount": 300},
        headers={"Idempotency-Key": "key3"}
    )

    second = client.post(
        "/payments",
        json={"amount": 400},
        headers={"Idempotency-Key": "key4"}
    )

    assert first.json()["amount"] == 300
    assert second.json()["amount"] == 400
    print("Test 3 Passed")


if __name__ == "__main__":
    test_new_payment()
    test_duplicate_payment()
    test_different_keys()
    print("All tests passed!")
