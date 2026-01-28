"""Tests for the Mergington High School API"""

import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


class TestActivitiesEndpoint:
    """Tests for the /activities endpoint"""

    def test_get_activities_returns_200(self):
        """Test that getting activities returns 200 status code"""
        response = client.get("/activities")
        assert response.status_code == 200

    def test_get_activities_returns_json(self):
        """Test that getting activities returns JSON with expected structure"""
        response = client.get("/activities")
        activities = response.json()
        
        assert isinstance(activities, dict)
        assert "Chess Club" in activities
        assert "Programming Class" in activities

    def test_activity_has_required_fields(self):
        """Test that each activity has required fields"""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)


class TestSignupEndpoint:
    """Tests for the /activities/{activity_name}/signup endpoint"""

    def test_signup_for_activity_success(self):
        """Test successful signup for an activity"""
        response = client.post(
            "/activities/Chess%20Club/signup?email=test@example.com"
        )
        assert response.status_code == 200
        assert "Signed up" in response.json()["message"]

    def test_signup_duplicate_email_returns_400(self):
        """Test that signing up with duplicate email returns 400"""
        email = "duplicate@example.com"
        
        # First signup
        client.post(f"/activities/Chess%20Club/signup?email={email}")
        
        # Second signup with same email
        response = client.post(f"/activities/Chess%20Club/signup?email={email}")
        assert response.status_code == 400
        assert "already signed up" in response.json()["detail"]

    def test_signup_nonexistent_activity_returns_404(self):
        """Test that signing up for non-existent activity returns 404"""
        response = client.post(
            "/activities/Nonexistent%20Activity/signup?email=test@example.com"
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_signup_adds_participant_to_activity(self):
        """Test that signup actually adds participant to activity"""
        email = "newstudent@example.com"
        activity = "Programming Class"
        
        # Get initial participants count
        response = client.get("/activities")
        initial_count = len(response.json()[activity]["participants"])
        
        # Sign up
        client.post(f"/activities/{activity.replace(' ', '%20')}/signup?email={email}")
        
        # Check updated participants count
        response = client.get("/activities")
        updated_count = len(response.json()[activity]["participants"])
        assert updated_count == initial_count + 1


class TestUnregisterEndpoint:
    """Tests for the /activities/{activity_name}/unregister endpoint"""

    def test_unregister_success(self):
        """Test successful unregistration from an activity"""
        email = "student@example.com"
        activity = "Drama Club"
        
        # Sign up first
        client.post(f"/activities/{activity.replace(' ', '%20')}/signup?email={email}")
        
        # Unregister
        response = client.post(
            f"/activities/{activity.replace(' ', '%20')}/unregister?email={email}"
        )
        assert response.status_code == 200
        assert "Unregistered" in response.json()["message"]

    def test_unregister_nonexistent_activity_returns_404(self):
        """Test that unregistering from non-existent activity returns 404"""
        response = client.post(
            "/activities/Nonexistent%20Activity/unregister?email=test@example.com"
        )
        assert response.status_code == 404

    def test_unregister_not_signed_up_returns_400(self):
        """Test that unregistering a student not signed up returns 400"""
        response = client.post(
            "/activities/Chess%20Club/unregister?email=notsignedup@example.com"
        )
        assert response.status_code == 400
        assert "not signed up" in response.json()["detail"]

    def test_unregister_removes_participant(self):
        """Test that unregister actually removes participant from activity"""
        email = "removeme@example.com"
        activity = "Art Studio"
        
        # Sign up
        client.post(f"/activities/{activity.replace(' ', '%20')}/signup?email={email}")
        
        # Get count before unregister
        response = client.get("/activities")
        count_before = len(response.json()[activity]["participants"])
        
        # Unregister
        client.post(f"/activities/{activity.replace(' ', '%20')}/unregister?email={email}")
        
        # Get count after unregister
        response = client.get("/activities")
        count_after = len(response.json()[activity]["participants"])
        assert count_after == count_before - 1


class TestRootEndpoint:
    """Tests for the root endpoint"""

    def test_root_redirects_to_index(self):
        """Test that root endpoint redirects to index.html"""
        response = client.get("/", follow_redirects=False)
        assert response.status_code == 307
        assert "static/index.html" in response.headers["location"]
