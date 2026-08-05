"""
BulkPro Employee Service

Handles all Employee-related APIs:
    - Get Applications by Username
    - Get Menus by Username
"""

from services.api_client import APIClient
from services.bulkpro_auth_service import BulkProAuthService
from config.settings import config


class BulkProEmployeeService:
    """Service for BulkPro Employee APIs."""

    APPLICATIONS_ENDPOINT = "/api/v1/employee/applications/by-username"
    MENUS_ENDPOINT = "/api/v1/employee/menus/by-username"

    def __init__(self):
        self.client = APIClient(
            base_url=config.bulkpro_auth_url,
        )

        self.auth_service = BulkProAuthService()

    def _get_headers(self):
        """
        Generate Authorization header using dynamic token.
        """

        token = self.auth_service.generate_token()

        return {
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
        }

    #######################################################################
    # Applications
    #######################################################################

    def get_user_applications(self, username=None):
        """
        Get BulkPro applications assigned to a user.

        Args:
            username (str): Username (optional)

        Returns:
            requests.Response
        """

        if username is None:
            username = config.bulkpro_username

        response = self.client.get(
            f"{self.APPLICATIONS_ENDPOINT}/{username}",
            headers=self._get_headers(),
        )

        response.raise_for_status()

        return response

    #######################################################################
    # Menus
    #######################################################################

    def get_user_menus(self, username=None):
        """
        Get BulkPro menus assigned to a user.

        Args:
            username (str): Username (optional)

        Returns:
            requests.Response
        """

        if username is None:
            username = config.bulkpro_username

        response = self.client.get(
            f"{self.MENUS_ENDPOINT}/{username}",
            headers=self._get_headers(),
        )

        response.raise_for_status()

        return response

    #######################################################################
    # Cleanup
    #######################################################################

    def close(self):
        self.client.close()