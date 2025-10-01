#!/usr/bin/env python3
"""
Login module for Pencil API automation
Handles authentication and login functionality
"""

import requests
import json
from typing import Dict, Optional, Tuple


class LoginManager:
    """Manages login functionality for the Pencil API"""
    
    def __init__(self, base_url: str):
        """
        Initialize the LoginManager
        
        Args:
            base_url (str): Base URL of the API
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        self.auth_token = None
    
    def login(self, username: str, password: str) -> Tuple[bool, Optional[str]]:
        """
        Perform login with username and password
        
        Args:
            username (str): Username for authentication
            password (str): Password for authentication
            
        Returns:
            Tuple[bool, Optional[str]]: (success_status, error_message)
        """
        login_url = f"{self.base_url}/auth/login"
        
        payload = {
            "username": username,
            "password": password
        }
        
        try:
            response = self.session.post(
                login_url,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get('token')
                return True, None
            else:
                error_msg = f"Login failed with status {response.status_code}: {response.text}"
                return False, error_msg
                
        except requests.exceptions.RequestException as e:
            return False, f"Request failed: {str(e)}"
    
    def logout(self) -> bool:
        """
        Logout and clear authentication token
        
        Returns:
            bool: True if logout successful, False otherwise
        """
        if not self.auth_token:
            return True
        
        logout_url = f"{self.base_url}/auth/logout"
        
        try:
            response = self.session.post(
                logout_url,
                headers={"Authorization": f"Bearer {self.auth_token}"}
            )
            
            self.auth_token = None
            return response.status_code == 200
            
        except requests.exceptions.RequestException:
            self.auth_token = None
            return False
    
    def is_authenticated(self) -> bool:
        """
        Check if user is currently authenticated
        
        Returns:
            bool: True if authenticated, False otherwise
        """
        return self.auth_token is not None
    
    def get_auth_headers(self) -> Dict[str, str]:
        """
        Get authentication headers for API requests
        
        Returns:
            Dict[str, str]: Headers with authentication token
        """
        if self.auth_token:
            return {"Authorization": f"Bearer {self.auth_token}"}
        return {}
    
    def refresh_token(self) -> Tuple[bool, Optional[str]]:
        """
        Refresh the authentication token
        
        Returns:
            Tuple[bool, Optional[str]]: (success_status, error_message)
        """
        if not self.auth_token:
            return False, "No token to refresh"
        
        refresh_url = f"{self.base_url}/auth/refresh"
        
        try:
            response = self.session.post(
                refresh_url,
                headers={"Authorization": f"Bearer {self.auth_token}"}
            )
            
            if response.status_code == 200:
                data = response.json()
                self.auth_token = data.get('token')
                return True, None
            else:
                return False, f"Token refresh failed: {response.text}"
                
        except requests.exceptions.RequestException as e:
            return False, f"Request failed: {str(e)}"


def main():
    """Example usage of the LoginManager"""
    # Example usage
    login_manager = LoginManager("https://api.pencil.com")
    
    # Login
    success, error = login_manager.login("test_user", "test_password")
    if success:
        print("Login successful!")
        print(f"Authentication headers: {login_manager.get_auth_headers()}")
    else:
        print(f"Login failed: {error}")
    
    # Logout
    if login_manager.logout():
        print("Logout successful!")
    else:
        print("Logout failed!")


if __name__ == "__main__":
    main()