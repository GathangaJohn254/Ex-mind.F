"""
Locust load testing file
"""
from locust import HttpUser, task, between
import random

class ExMindUser(HttpUser):
    """Simulated Ex-Mind user"""
    wait_time = between(1, 5)
    
    def on_start(self):
        """Login on start"""
        self.login()
    
    def login(self):
        """Login user"""
        response = self.client.post("/api/v1/auth/login", json={
            "email": "test@example.com",
            "password": "Test123!@#"
        })
        if response.status_code == 200:
            self.token = response.json()['data']['tokens']['access_token']
            self.headers = {"Authorization": f"Bearer {self.token}"}
    
    @task(3)
    def get_profile(self):
        """Get user profile"""
        self.client.get("/api/v1/users/profile", headers=self.headers)
    
    @task(2)
    def get_mood_history(self):
        """Get mood history"""
        self.client.get("/api/v1/mood/history", headers=self.headers)
    
    @task(2)
    def get_journals(self):
        """Get journals"""
        self.client.get("/api/v1/journal", headers=self.headers)
    
    @task(1)
    def create_mood(self):
        """Create mood entry"""
        self.client.post("/api/v1/mood", json={
            "overall_mood": random.randint(1, 10),
            "anxiety_level": random.randint(1, 10),
            "stress_level": random.randint(1, 10)
        }, headers=self.headers)
    
    @task(1)
    def send_chat(self):
        """Send chat message"""
        self.client.post("/api/v1/chat/message", json={
            "message": "How are you feeling today?"
        }, headers=self.headers)
    
    @task(1)
    def get_resources(self):
        """Get learning resources"""
        self.client.get("/api/v1/learn-grow/resources", headers=self.headers)
    
    @task(1)
    def get_donations(self):
        """Get donations"""
        self.client.get("/api/v1/donations", headers=self.headers)
    
    @task(1)
    def get_circle(self):
        """Get circle support"""
        self.client.get("/api/v1/circle", headers=self.headers)