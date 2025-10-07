from flask import jsonify
from pymongo import MongoClient
from pymongo.database import Database
from pymongo.results import InsertOneResult
import psycopg2
from psycopg2.extensions import connection as PgConnection
from bson.objectid import ObjectId
import os
import logging
from dotenv import load_dotenv
from typing import List, Tuple, Dict, Any

load_dotenv()

logger = logging.getLogger(__name__)

class DatabaseService:
    mongo_client: MongoClient
    mongo_db: Database
    connection: PgConnection

    def __init__(self) -> None:
        try:
            # MongoDB connection
            mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
            mongo_db_name = os.getenv('MONGO_DB_NAME', 'RequestBin')
            self.mongo_client = MongoClient(mongo_uri)
            self.mongo_db = self.mongo_client[mongo_db_name]
            logger.info(f"Connected to MongoDB: {mongo_db_name}")

            # PostgreSQL connection using Unix socket (peer authentication)
            postgres_password = os.getenv('POSTGRES_PASSWORD', '')
            if postgres_password:
                # Use TCP connection with password
                self.connection = psycopg2.connect(
                    host=os.getenv('POSTGRES_HOST', 'localhost'),
                    port=os.getenv('POSTGRES_PORT', '5432'),
                    dbname=os.getenv('POSTGRES_DB', 'request_bin'),
                    user=os.getenv('POSTGRES_USER', 'postgres'),
                    password=postgres_password
                )
            else:
                # Use Unix socket connection (peer authentication, no password needed)
                self.connection = psycopg2.connect(
                    dbname=os.getenv('POSTGRES_DB', 'request_bin'),
                    user=os.getenv('POSTGRES_USER', 'postgres')
                )
            logger.info("Connected to PostgreSQL")
        except Exception as e:
            logger.error(f"Database connection error: {str(e)}", exc_info=True)
            raise

    def get_all_bins(self) -> List[Tuple[str]]:
        """Get all bin URLs from the database."""
        try:
            query = """
            SELECT path FROM bins;
            """

            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(query)
                    result = cursor.fetchall()

            return result
        except Exception as e:
            logger.error(f"Error fetching bins: {str(e)}", exc_info=True)
            raise

    def create_bin(self, bin_url: str) -> str:
        """Create a new bin in the database."""
        try:
            # Validate input
            if not bin_url or not isinstance(bin_url, str):
                raise ValueError("bin_url must be a non-empty string")

            if len(bin_url) > 255:
                raise ValueError("bin_url is too long (max 255 characters)")

            query = """
            INSERT INTO Bins (path) VALUES (%s);
            """

            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(query, (bin_url,))

            logger.info(f"Created bin: {bin_url}")
            return bin_url
        except Exception as e:
            logger.error(f"Error creating bin {bin_url}: {str(e)}", exc_info=True)
            raise

    def get_bin_requests(self, bin_url: str) -> List[Dict[str, Any]]:
        """Get all requests for a specific bin."""
        try:
            # Validate input
            if not bin_url or not isinstance(bin_url, str):
                raise ValueError("bin_url must be a non-empty string")

            query = """
            SELECT requests.mongodb_doc_id
            FROM requests
            LEFT JOIN bins ON requests.bin_id = bins.id
            WHERE bins.path = %s;
            """
            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(query, (bin_url,))
                    result = cursor.fetchall()

            # Extract MongoDB IDs and fetch all at once
            mongo_ids = [ObjectId(row[0]) for row in result]

            # Fetch all documents in one query instead of N queries
            requests_list = list(self.mongo_db.Requests.find({"_id": {"$in": mongo_ids}}))

            # Remove _id from each document
            for request in requests_list:
                del request["_id"]

            return requests_list
        except Exception as e:
            logger.error(f"Error fetching requests for bin {bin_url}: {str(e)}", exc_info=True)
            raise

    def delete_bin(self, bin_url: str) -> str:
        """Delete a bin from the database."""
        # Validate input
        if not bin_url or not isinstance(bin_url, str):
            raise ValueError("bin_url must be a non-empty string")

        query = """
        DELETE FROM bins WHERE path = %s;
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query, (bin_url,))
                rows_deleted = cursor.rowcount
        return f"{rows_deleted} bin(s) deleted in this operation."

    def write_req(self, payload: Dict[str, Any]) -> ObjectId:
        """Write a request to both MongoDB and PostgreSQL."""
        try:
            # Validate payload
            if not payload or not isinstance(payload, dict):
                raise ValueError("payload must be a non-empty dictionary")

            if "bin_url" not in payload:
                raise ValueError("payload must contain 'bin_url' field")

            path = payload["bin_url"]

            if not path or not isinstance(path, str):
                raise ValueError("bin_url must be a non-empty string")

            mongo_db_object_id = self.mongo_db.Requests.insert_one(payload)

            query1 = """
            SELECT id FROM bins WHERE path = %s;
            """

            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(query1, (path,))
                    result = cursor.fetchall()

            if not result:
                logger.error(f"Bin not found: {path}")
                raise ValueError(f"Bin not found: {path}")

            query2 = """
            INSERT INTO requests (bin_id, mongodb_doc_id)
            VALUES (%s, %s);
            """

            with self.connection:
                with self.connection.cursor() as cursor:
                    cursor.execute(query2, (result[0][0], str(mongo_db_object_id.inserted_id)))

            return mongo_db_object_id.inserted_id
        except Exception as e:
            logger.error(f"Error writing request: {str(e)}", exc_info=True)
            raise
      
    def delete_bin_requests(self, bin_url: str) -> str:
        """Delete all requests for a specific bin from PostgreSQL."""
        # Validate input
        if not bin_url or not isinstance(bin_url, str):
            raise ValueError("bin_url must be a non-empty string")

        query = """
        DELETE FROM requests
        WHERE bin_id IN (
          SELECT id FROM bins
          WHERE path = %s
        );
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query, (bin_url,))
                rows_deleted = cursor.rowcount

        return f"{rows_deleted} request(s) deleted in this operation."