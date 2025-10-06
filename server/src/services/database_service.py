from flask import jsonify
from pymongo import MongoClient
import psycopg2
from bson.objectid import ObjectId
import os
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class DatabaseService:
    def __init__(self):
        try:
            # MongoDB connection
            mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
            mongo_db_name = os.getenv('MONGO_DB_NAME', 'RequestBin')
            self.mongo_client = MongoClient(mongo_uri)
            self.mongo_db = self.mongo_client[mongo_db_name]
            logger.info(f"Connected to MongoDB: {mongo_db_name}")

            # PostgreSQL connection
            self.connection = psycopg2.connect(
                host=os.getenv('POSTGRES_HOST', 'localhost'),
                port=os.getenv('POSTGRES_PORT', '5432'),
                dbname=os.getenv('POSTGRES_DB', 'request_bin'),
                user=os.getenv('POSTGRES_USER', 'postgres'),
                password=os.getenv('POSTGRES_PASSWORD', '')
            )
            logger.info("Connected to PostgreSQL")
        except Exception as e:
            logger.error(f"Database connection error: {str(e)}", exc_info=True)
            raise

    def get_all_bins(self):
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

    def create_bin(self, bin_url):
        """Create a new bin in the database."""
        try:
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

    def get_bin_requests(self, bin_url):
        """Get all requests for a specific bin."""
        try:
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

    def delete_bin(self, bin_url):
        """Delete a bin from the database."""
        query = """
        DELETE FROM bins WHERE path = %s;
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query, (bin_url,))
                rows_deleted = cursor.rowcount
        return f"{rows_deleted} bin(s) deleted in this operation."

    def write_req(self, payload):
        """Write a request to both MongoDB and PostgreSQL."""
        try:
            path = payload["bin_url"]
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
      
    def delete_bin_requests(self, bin_url):
        """Delete all requests for a specific bin from PostgreSQL."""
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