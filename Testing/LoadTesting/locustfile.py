from locust import HttpUser, between, task


class UrbanriseUser(HttpUser):
    wait_time = between(0.3, 0.7)

    @task(4)
    def open_login(self):
        self.client.get("/", name="GET / (login)")

    @task(3)
    def open_complaint_page(self):
        self.client.get("/complaint.html", name="GET /complaint.html")

    @task(2)
    def open_dashboard_document(self):
        self.client.get("/index.html", name="GET /index.html")

    @task(1)
    def probe_protected_api(self):
        with self.client.get(
            "/api/blocks",
            name="GET /api/blocks (expected 401)",
            catch_response=True,
        ) as response:
            if response.status_code == 401:
                response.success()
            else:
                response.failure(
                    f"Expected unauthenticated API response 401, got {response.status_code}"
                )
