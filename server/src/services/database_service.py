from flask import jsonify
from pymongo import MongoClient
import psycopg2
from bson.objectid import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

class DatabaseService:
    def __init__(self):
        # MongoDB connection
        mongo_uri = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
        mongo_db_name = os.getenv('MONGO_DB_NAME', 'RequestBin')
        self.mongo_client = MongoClient(mongo_uri)
        self.mongo_db = self.mongo_client[mongo_db_name]

        # PostgreSQL connection
        self.connection = psycopg2.connect(
            host=os.getenv('POSTGRES_HOST', 'localhost'),
            port=os.getenv('POSTGRES_PORT', '5432'),
            dbname=os.getenv('POSTGRES_DB', 'request_bin'),
            user=os.getenv('POSTGRES_USER', 'postgres'),
            password=os.getenv('POSTGRES_PASSWORD', '')
        )

    def get_paths(self):
        query = """
        SELECT path FROM bins;
        """
    
        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchall()
    
        return result

    def get_all_bins(self):
        query = f"""
        SELECT path FROM bins;
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query)
                result = cursor.fetchall()

        return result

    def create_bin(self, bin_url):
        query = """
        INSERT INTO Bins (path) VALUES (%s);
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query, (bin_url,))

        return bin_url

    def get_bin_requests(self, bin_url):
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

        flattened_list = [mongodb_doc_id_arr[0] for mongodb_doc_id_arr in result]
        requests_list = [self.mongo_db.Requests.find_one({"_id": ObjectId(mongo_id)}) for mongo_id in flattened_list]
        for request in requests_list:
            del request["_id"]

        return requests_list

    def delete_bin(self, bin_url):
        query = """
        DELETE FROM bins WHERE path = %s;
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query, (bin_url,))
                rows_deleted = cursor.rowcount
        return f"{rows_deleted} bin(s) deleted in this operation."

    def get_collection(self, collection_name):
        return self.mongo_db[collection_name]

    def write_req(self, payload):
        path = payload["bin_url"]
        mongo_db_object_id = self.get_collection("Requests").insert_one(payload)

        query1 = """
        SELECT id FROM bins WHERE path = %s;
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query1, (path,))
                result = cursor.fetchall()

        query2 = """
        INSERT INTO requests (bin_id, mongodb_doc_id)
        VALUES (%s, %s);
        """

        with self.connection:
            with self.connection.cursor() as cursor:
                cursor.execute(query2, (result[0][0], str(mongo_db_object_id.inserted_id)))


        return mongo_db_object_id.inserted_id
      
    def delete_bin_requests(self, bin_url):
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