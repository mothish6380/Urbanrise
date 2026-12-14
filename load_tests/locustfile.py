from locust import HttpUser, task, between


class UrbanriseLoadUser(HttpUser):
    wait_time = between(0.1, 0.3)

    @task(3)
    def load_login_page(self):
        self.client.get("/")

    @task(2)
    def load_complaint_page(self):
        self.client.get("/complaint.html")

    @task(1)
    def reject_unauthenticated_complaint(self):
        with self.client.post(
            "/api/complaints",
            json={
                "name": "Load Test User",
                "email": "load-test@example.com",
                "apartment_number": "A-1001",
                "category": "Other",
                "complaint_description": "Automated load-test complaint",
            },
            catch_response=True,
        ) as response:
            if response.status_code == 401:
                response.success()
            else:
                response.failure(
                    f"Expected 401 for unauthenticated request, got {response.status_code}"
                )
