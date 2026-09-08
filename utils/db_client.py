"""
Database client utility for PickPro 2.0 API Automation Framework.

Provides a reusable SQL Server connection helper used to fetch
reference data (e.g. DeviceModel, DeviceController) from the QA database
at runtime, ensuring tests always use valid, up-to-date IDs.

Connection string is read from the DB_CONNECTION_STRING environment variable.
Requires: pyodbc, ODBC Driver 18 for SQL Server installed on the host machine.
"""

from typing import Any, List, Optional

import pyodbc

from config.settings import config
from utils.logger import get_logger

logger = get_logger(__name__)


class DBClient:
    """
    Reusable SQL Server database client.

    Usage:
        with DBClient() as db:
            rows = db.fetch_all("SELECT id FROM settings.DeviceModel")
    """

    def __init__(self, connection_string: Optional[str] = None):
        """
        Initialise the DB client.

        Args:
            connection_string: Optional override. Defaults to
                               config.db_connection_string from environment.
        """
        self._connection_string = connection_string or config.db_connection_string

        if not self._connection_string:
            raise ValueError(
                "DB_CONNECTION_STRING is not set in environment variables or .env file. "
                "Add it to your .env file to enable database-backed test data fetching."
            )

        self._connection: Optional[pyodbc.Connection] = None

    def connect(self) -> None:
        """Open a connection to the SQL Server database."""
        logger.info("Opening DB connection to QA SQL Server...")

        self._connection = pyodbc.connect(self._connection_string, timeout=30)

        logger.info("DB connection established.")

    def close(self) -> None:
        """Close the database connection if open."""
        if self._connection:
            self._connection.close()
            self._connection = None
            logger.info("DB connection closed.")

    def __enter__(self) -> "DBClient":
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def fetch_all(self, query: str, params: Optional[tuple] = None) -> List[Any]:
        """
        Execute a SELECT query and return all rows.

        Args:
            query:  SQL query string.
            params: Optional tuple of query parameters (parameterised queries).

        Returns:
            List of pyodbc.Row objects.

        Raises:
            RuntimeError: If called before connect().
        """
        if not self._connection:
            raise RuntimeError(
                "DBClient is not connected. Call connect() or use as a context manager."
            )

        logger.info(f"Executing DB query: {query}")

        cursor = self._connection.cursor()

        try:
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)

            rows = cursor.fetchall()

            logger.info(f"DB query returned {len(rows)} row(s).")

            return rows

        finally:
            cursor.close()

    def fetch_one(self, query: str, params: Optional[tuple] = None) -> Optional[Any]:
        """
        Execute a SELECT query and return the first row only.

        Args:
            query:  SQL query string.
            params: Optional tuple of query parameters.

        Returns:
            First pyodbc.Row or None if no rows found.
        """
        rows = self.fetch_all(query, params)
        return rows[0] if rows else None

    def fetch_scalar(self, query: str, params: Optional[tuple] = None) -> Optional[Any]:
        """
        Execute a SELECT query and return the first column of the first row.

        Useful for queries like: SELECT TOP 1 id FROM settings.DeviceModel

        Args:
            query:  SQL query string.
            params: Optional tuple of query parameters.

        Returns:
            Scalar value or None if no rows found.
        """
        row = self.fetch_one(query, params)
        return row[0] if row is not None else None
