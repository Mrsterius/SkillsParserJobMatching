import os
from datetime import datetime, timedelta
from pymongo import MongoClient


def get_mongo_db_conn_parameters():
    """
    Get the MongoDB connection parameters from the environment variables.
    :return: A tuple of (mongo_uri, database_name, collection_name).
    """
    mongo_uri = os.getenv("MONGO_URI")
    database_name = os.getenv("DATABASE_NAME")
    collection_name = os.getenv("COLLECTION_NAME")
    return mongo_uri, database_name, collection_name


def mongo_db_conn(mongo_uri, database_name):
    """
    Get a handle on the database.
    :param mongo_uri: The MongoDB URI.
    :param database_name: The name of the database.
    :return: A handle on the database.
    """
    try:
        # Connect to MongoDB using pyMongo
        client = MongoClient(mongo_uri)

        # Get a handle on the database
        database = client[database_name]
    except Exception as ex:
        print(
            f"Failed to connect Mongo DB. Please check your credentials:and try again. {ex}"
        )
    return client, database


def get_start_end_dates(days):
    """
    Get the start and end dates based on days passed in.
    :param days: The number of days to go back from today.
    :type days: int
    :return: A tuple of (start_date, end_date).
    """
    start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
    end_date = datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")
    return start_date, end_date


def get_mongo_db_data(
    mongo_uri, database_name, collection_name, filter_query, projection
):
    """
    Get data from the database.
    :param mongo_uri: The MongoDB URI.
    :param database_name: The name of the database.
    :param collection_name: The name of the collection.
    :param filter_query: The filter query.
    :param projection: The projection.
    :return: A list of dictionaries.
    """
    try:
        # Get the data from the database
        client, database = mongo_db_conn(mongo_uri, database_name)

        # Get a handle on the collection
        collection = database[collection_name]

        # Fetch data from collection based on query
        data = list(collection.find(filter_query, projection))  # .limit(100))

        # Close the connection
        client.close()
    except Exception as ex:
        print(f"Failed to get data from Mongo DB. Please check your query. {ex}")
        client.close()
        return []
    return data


def generate_filter_query_for_location(job_location, days_data=7):
    """
    Generate the filter query based on the job locations and days passed in.
    :param job_locations: The job locations.
    :param days_data: The number of days to go back from today.
    :type days_data: int
    :return: A filter query.
    """
    start_date, end_date = get_start_end_dates(days_data)
    filter_query = {
        "jobLocation": {
            "$regex": job_location,
            "$options": "i",
        },  # "i" for case-insensitive
        "postedDate": {"$gte": start_date, "$lte": end_date},
    }
    return filter_query


def get_db_data_for_location(collection_name, job_locations, days_data):
    """
    Get data from the database based on job locations and days passed in.
    :param job_locations: The job locations.
    :param days_data: The number of days to go back from today.
    :type days_data: int
    :return: A list of dictionaries.
    """
    # Get the data from the database
    mongo_uri, database_name, _ = get_mongo_db_conn_parameters()
    data_list = []
    # Define the projection to exclude the _id field
    projection = {"_id": 0}
    for job_location in job_locations:
        print(f"job_location: {job_location}")
        filter_query = generate_filter_query_for_location(job_location, days_data)
        data = get_mongo_db_data(
            mongo_uri, database_name, collection_name, filter_query, projection
        )
        data_list += data
    return data_list
