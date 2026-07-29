"""
Tests for the Mergington High School Activities API
Using Arrange-Act-Assert (AAA) pattern
"""

import pytest
from fastapi.testclient import TestClient
from src.app import app

client = TestClient(app)


class TestActivitiesEndpoint:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_success(self):
        """Test retrieving all activities"""
        # Arrange
        # No setup needed - activities are pre-loaded in the app
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, dict)
        assert len(data) > 0
        
        # Verify structure of an activity
        activity = list(data.values())[0]
        assert "description" in activity
        assert "schedule" in activity
        assert "max_participants" in activity
        assert "participants" in activity
        assert isinstance(activity["participants"], list)


class TestSignupEndpoint:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_success(self):
        """Test successful signup for an activity"""
        # Arrange
        activity_name = "Chess Club"
        email = "newsignup@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        assert activity_name in data["message"]
    
    def test_signup_duplicate(self):
        """Test that duplicate signup returns error"""
        # Arrange
        activity_name = "Programming Class"
        email = "duplicate@mergington.edu"
        
        # Act - First signup
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert - First signup succeeds
        assert response1.status_code == 200
        
        # Act - Second signup with same email
        response2 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert - Second signup fails
        assert response2.status_code == 400
        data = response2.json()
        assert "already signed up" in data["detail"]
    
    def test_signup_activity_not_found(self):
        """Test signup for non-existent activity"""
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "test@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]


class TestRemoveEndpoint:
    """Tests for DELETE /activities/{activity_name}/remove endpoint"""
    
    def test_remove_participant_success(self):
        """Test successful removal of a participant"""
        # Arrange
        activity_name = "Gym Class"
        email = "toremove@mergington.edu"
        
        # First, add the participant
        client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Act - Remove the participant
        response = client.delete(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "Removed" in data["message"]
        assert email in data["message"]
        assert activity_name in data["message"]
    
    def test_remove_not_signed_up(self):
        """Test removal of someone not signed up returns error"""
        # Arrange
        activity_name = "Track and Field"
        email = "notregistered@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "not signed up" in data["detail"]
    
    def test_remove_activity_not_found(self):
        """Test removal from non-existent activity"""
        # Arrange
        activity_name = "Nonexistent Activity"
        email = "test@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"]


class TestIntegration:
    """Integration tests for complete workflows"""
    
    def test_signup_and_remove_workflow(self):
        """Test complete workflow: signup, verify, then remove"""
        # Arrange
        activity_name = "Art Club"
        email = "workflow@mergington.edu"
        
        # Act - Signup
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert - Signup succeeds
        assert signup_response.status_code == 200
        
        # Act - Get activities to verify participant was added
        activities_response = client.get("/activities")
        activities = activities_response.json()
        
        # Assert - Participant is in the list
        assert email in activities[activity_name]["participants"]
        
        # Act - Remove the participant
        remove_response = client.delete(
            f"/activities/{activity_name}/remove",
            params={"email": email}
        )
        
        # Assert - Removal succeeds
        assert remove_response.status_code == 200
        
        # Act - Get activities again to verify participant was removed
        activities_response = client.get("/activities")
        activities = activities_response.json()
        
        # Assert - Participant is no longer in the list
        assert email not in activities[activity_name]["participants"]
