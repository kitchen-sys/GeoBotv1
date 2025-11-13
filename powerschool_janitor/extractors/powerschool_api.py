"""
PowerSchool API extractor.
Uses PowerSchool's REST API to pull data directly.
"""

import requests
from typing import Optional, Dict, List
from datetime import datetime
import pandas as pd


class PowerSchoolAPI:
    """
    PowerSchool API client.

    Note: This is a basic implementation. PowerSchool API setup requires:
    1. Plugin installation in PowerSchool
    2. OAuth credentials (client_id, client_secret)
    3. Proper permissions configured

    See: https://support.powerschool.com/developer/
    """

    def __init__(
        self,
        base_url: str,
        client_id: str,
        client_secret: str,
        verify_ssl: bool = True,
    ):
        """
        Initialize PowerSchool API client.

        Args:
            base_url: PowerSchool server URL (e.g., https://your-school.powerschool.com)
            client_id: OAuth client ID
            client_secret: OAuth client secret
            verify_ssl: Verify SSL certificates (default: True)
        """
        self.base_url = base_url.rstrip("/")
        self.client_id = client_id
        self.client_secret = client_secret
        self.verify_ssl = verify_ssl
        self.access_token: Optional[str] = None
        self.token_expires: Optional[datetime] = None

    def authenticate(self) -> bool:
        """
        Authenticate with PowerSchool API using OAuth.

        Returns:
            True if successful, False otherwise
        """
        url = f"{self.base_url}/oauth/access_token"

        data = {
            "grant_type": "client_credentials",
            "client_id": self.client_id,
            "client_secret": self.client_secret,
        }

        try:
            response = requests.post(
                url,
                data=data,
                verify=self.verify_ssl,
                timeout=30,
            )
            response.raise_for_status()

            token_data = response.json()
            self.access_token = token_data.get("access_token")
            expires_in = token_data.get("expires_in", 3600)
            self.token_expires = datetime.now() + pd.Timedelta(seconds=expires_in)

            return True

        except requests.RequestException as e:
            print(f"Authentication failed: {e}")
            return False

    def _ensure_authenticated(self):
        """Ensure we have a valid access token."""
        if not self.access_token or (
            self.token_expires and datetime.now() >= self.token_expires
        ):
            if not self.authenticate():
                raise RuntimeError("Failed to authenticate with PowerSchool API")

    def _get(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Make authenticated GET request to PowerSchool API."""
        self._ensure_authenticated()

        url = f"{self.base_url}/ws/v1/{endpoint}"
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }

        response = requests.get(
            url,
            headers=headers,
            params=params or {},
            verify=self.verify_ssl,
            timeout=60,
        )
        response.raise_for_status()

        return response.json()

    def get_students(
        self,
        query: Optional[str] = None,
        page_size: int = 100,
    ) -> pd.DataFrame:
        """
        Fetch student data from PowerSchool API.

        Args:
            query: PowerQuery filter (optional)
            page_size: Number of records per page

        Returns:
            DataFrame with student data
        """
        params = {"pagesize": page_size}
        if query:
            params["q"] = query

        try:
            data = self._get("student", params=params)
            students = data.get("students", {}).get("student", [])

            if not students:
                return pd.DataFrame()

            # Flatten nested structures
            records = []
            for student in students:
                # Extract basic fields
                record = {
                    "student_number": student.get("student_number"),
                    "state_studentnumber": student.get("state_studentnumber"),
                    "last_name": student.get("name", {}).get("last_name"),
                    "first_name": student.get("name", {}).get("first_name"),
                    "middle_name": student.get("name", {}).get("middle_name"),
                    "dob": student.get("dob"),
                    "grade_level": student.get("grade_level"),
                    "gender": student.get("gender"),
                    "home_phone": student.get("contact", {}).get("phone", {}).get("home"),
                    "student_email": student.get("contact_info", {}).get("email"),
                    "street": student.get("addresses", {}).get("physical", {}).get("street"),
                    "city": student.get("addresses", {}).get("physical", {}).get("city"),
                    "state": student.get("addresses", {}).get("physical", {}).get("state_province"),
                    "zip": student.get("addresses", {}).get("physical", {}).get("postal_code"),
                    "enroll_status": student.get("enroll_status"),
                }
                records.append(record)

            return pd.DataFrame(records)

        except requests.RequestException as e:
            print(f"Failed to fetch students: {e}")
            return pd.DataFrame()

    def get_staff(self, page_size: int = 100) -> pd.DataFrame:
        """
        Fetch staff data from PowerSchool API.

        Args:
            page_size: Number of records per page

        Returns:
            DataFrame with staff data
        """
        params = {"pagesize": page_size}

        try:
            data = self._get("staff", params=params)
            staff_list = data.get("staff", {}).get("teacher", [])

            if not staff_list:
                return pd.DataFrame()

            records = []
            for staff in staff_list:
                record = {
                    "teachernumber": staff.get("teachernumber"),
                    "last_name": staff.get("name", {}).get("last_name"),
                    "first_name": staff.get("name", {}).get("first_name"),
                    "email_addr": staff.get("email_addr"),
                    "status": staff.get("status"),
                    "schoolid": staff.get("schoolid"),
                }
                records.append(record)

            return pd.DataFrame(records)

        except requests.RequestException as e:
            print(f"Failed to fetch staff: {e}")
            return pd.DataFrame()
