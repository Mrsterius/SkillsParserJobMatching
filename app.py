# Import the required packages
import datetime as dt
import os
import time
import pandas as pd
import json
import pytz
import openai
import nltk
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from collections import defaultdict
from pymongo import MongoClient
from datetime import datetime, timedelta
from helper.skills_helper import *
from helper.experience_helper import get_experience
from helper.experience_level_helper import get_experience_level
from helper.salary_helper import get_salary
from helper.employment_type_helper import get_employment_type
from helper.location_helper import get_country
from helper.employer_types_helper import get_employer_type
from helper.job_types_helper import get_job_type
from helper.missing_values_helper import col_function_mapping, get_missing_val_stats
from helper.helper import (
    handle_extraction,
    initialise_column,
    generate_filled_stats,
    get_file_name,
    remove_file_from_local,
    create_folder,
    sanitize_text,
)
from helper.db_helper import get_db_data_for_location
from params.params import columns_to_fill, required_cols
from params.email_content import body, subject
from ast import literal_eval
import numpy as np
import requests


# Extract titles from a job description
nltk.download("stopwords")

# Create an instance of the Flask class
app = Flask(__name__)

# region Skills Extraction


@app.route("/generate_skills_by_db", methods=["POST"])
def run_db():
    load_dotenv()
    data = request.get_json()
    print(data)
    mongo_uri = os.getenv("MONGO_URI")
    database_name = os.getenv("DATABASE_NAME")
    openai.api_key = os.getenv("OPENAI_API_KEY")
    if not data:
        source = os.getenv("SOURCE")
        type_p = os.getenv("TYPE")
        collection_names = os.getenv("COLLECTION_NAMES")
    else:
        source = data.get("source")
        type_p = data.get("type")
        collection_names = data.get("collection_names")
    #     type_p = "daily"
    # Connect to MongoDB using pyMongo
    try:
        client = MongoClient(mongo_uri)
        # Get a handle on the database
        db = client[database_name]

        # Get a handle on the collection
        for col_name in collection_names:
            collection = db[col_name]
            coll_name = f"skills_coll_{col_name}"
            #         collection = db[collection_name]
            skills_collection = db[coll_name]
            # add a sample document to the collection
            end_date = datetime.today()
            if type_p == "hourly":
                start_date = end_date - timedelta(hours=1)

            elif type_p == "daily":
                start_date = end_date - timedelta(days=1)

            elif type_p == "weekly":
                start_date = end_date - timedelta(days=7)

            # Convert them to the desired string format
            end_date_str = end_date.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"
            start_date_str = start_date.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"

            filter_condition = {
                "source": {
                    "$in": [source]  # ["Greenhouse","greenhouse"]#,["lever","Lever"]
                },
                "createdAt": {"$gte": start_date_str, "$lt": end_date_str},
            }
            # Pagination settings
            batch_size = 8000  # Number of documents to fetch per batch
            current_page = 1

            #### Export data in JSON with Pagination

            # Loop for pagination
            while True:
                # Fetch a batch of data using pagination
                mongo_data = (
                    collection.find(filter_condition)
                    .skip((current_page - 1) * batch_size)
                    .limit(batch_size)
                )
                # Convert pymongo cursor to a list of dictionaries
                data_list = list(mongo_data)
                #     print(data_list)
                print("-" * 50)
                print(
                    f"Data collected from page {current_page} with length {len(data_list)}"
                )
                # If no more data, break the loop
                if not data_list:
                    break

                job_data = []

                titles_li = []
                json_li = []
                soft_skills_li = []
                hard_skills_li = []
                len_keys = []
                extracted_keys_li = []
                len_extracted_keys_li = []
                ratio_ext_li = []
                other_keys_li = []
                len_other_keys_li = []
                ratio_oth_li = []
                tt_li = []
                skills_li = []
                # print(jobs.head)
                skills = create_skills()
                for i, job in enumerate(data_list):
                    # For testing, remove for actual use
                    #                 if i == 5:
                    #                     break
                    st_time = time.time()
                    now = dt.datetime.now(pytz.UTC)
                    # Format the 'now' variable as a string in UTC T format
                    formatted_time = now.strftime("%Y-%m-%dT%H:%M:%SZ")

                    created_at = formatted_time
                    updated_at = formatted_time
                    job["createdAt"] = created_at
                    job["updatedAt"] = updated_at
                    titles = extract_titles(job["jobDescription"])
                    #         titles_li.append(titles)
                    job["keywords"] = titles
                    jd_dict = defaultdict(str)
                    for title in titles:
                        jd_dict[title]
                    json_e = get_json(jd_dict, job["jobDescription"])
                    print(json)
                    job["json"] = json_e
                    soft_skills, hard_skills, extracted_keys = get_skills(
                        json_e, skills
                    )
                    #     temp_li = []
                    #     temp_li.extend(extracted_keys)
                    key_len = len(json_e.keys())
                    job["lenKeys"] = key_len
                    job["extractedKeys"] = list(extracted_keys)
                    ext_key_len = len(extracted_keys)

                    job["lenExtractedKeys"] = ext_key_len
                    ratio_extracted = ext_key_len / key_len
                    job["perExtKeys"] = ratio_extracted
                    temp_other = list(
                        set([key for key in json_e.keys() if key not in extracted_keys])
                    )
                    job["otherKeys"] = temp_other
                    other_key_len = len(temp_other)
                    job["lenOtherKeys"] = other_key_len
                    ratio_other = other_key_len / key_len
                    job["perOtherKeys"] = ratio_other
                    job["softSkills"] = list(set(soft_skills))
                    job["hardSkills"] = list(set(hard_skills))
                    #     skills_li.append(soft_skills + hard_skills)
                    end_time = time.time()
                    time_taken = end_time - st_time
                    job["timeTaken"] = time_taken
                    job_data.append(job)
                final_output = []
                for job_input in job_data:
                    final_output.append(
                        {
                            "source": job_input.get("source"),
                            "jobId": job_input.get("jobId"),
                            "jobDescription": job_input.get("jobDescription"),
                            "jobLink": job_input.get("jobLink"),
                            "createdAt": job_input.get("createdAt"),
                            "updatedAt": job_input.get("updatedAt"),
                            "jobTitle": job_input.get("jobTitle"),
                            "lengthKeys": job_input.get("lenKeys"),
                            "lenExtractedKeys": job_input.get("lenExtractedKeys"),
                            "json": job_input.get("json"),
                            "extractedKeys": job_input.get("extractedKeys"),
                            "perExtKeys": job_input.get("perExtKeys"),
                            "otherKeys": job_input.get("otherKeys"),
                            "lenOtherKeys": job_input.get("lenOtherKeys"),
                            "perOtherKeys": job_input.get("perOtherKeys"),
                            "softSkills": job_input.get("softSkills"),
                            "hardSkills": job_input.get("hardSkills"),
                            "timeTaken": job_input.get("timeTaken"),
                        }
                    )
                skills_collection.insert_many(final_output)

                # Move to the next page
                current_page += 1

        # Close the MongoDB connection
        client.close()
    except (
        Exception
    ) as e:  # Catch all exceptions deriving from the base Exception class
        print(e)

    return jsonify({"message": "New collection created and data added!"}), 201


@app.route("/generate_skills_by_jd", methods=["POST"])
def run():
    load_dotenv()
    mongo_uri = os.getenv("MONGO_URI")
    database_name = os.getenv("DATABASE_NAME")
    source = os.getenv("SOURCE")
    openai.api_key = os.getenv("OPENAI_API_KEY")
    # Connect to MongoDB using pyMongo
    try:
        client = MongoClient(mongo_uri)
        # Get a handle on the database
        db = client[database_name]
        coll_name = "jd_skills"
        skills_collection = db[coll_name]
        jobs = request.json

        print(len(jobs))
        job_data = []

        titles_li = []
        json_li = []
        soft_skills_li = []
        hard_skills_li = []
        len_keys = []
        extracted_keys_li = []
        len_extracted_keys_li = []
        ratio_ext_li = []
        other_keys_li = []
        len_other_keys_li = []
        ratio_oth_li = []
        tt_li = []
        skills_li = []
        # print(jobs.head)
        skills = create_skills()
        for i, job in enumerate(jobs):
            # For testing, remove for actual use
            # if i == 1:
            #     break
            st_time = time.time()
            now = dt.datetime.now(pytz.UTC)
            # Format the 'now' variable as a string in UTC T format
            formatted_time = now.strftime("%Y-%m-%dT%H:%M:%SZ")

            created_at = formatted_time
            updated_at = formatted_time
            job["createdAt"] = created_at
            job["updatedAt"] = updated_at
            titles = extract_titles(job["jobDescription"])
            #         titles_li.append(titles)
            job["keywords"] = titles
            jd_dict = defaultdict(str)
            for title in titles:
                jd_dict[title]
            json_e = get_json(jd_dict, job["jobDescription"])
            print(json)
            job["json"] = json_e
            soft_skills, hard_skills, extracted_keys = get_skills(json_e, skills)
            #     temp_li = []
            #     temp_li.extend(extracted_keys)
            key_len = len(json_e.keys())
            job["lenKeys"] = key_len
            job["extractedKeys"] = list(extracted_keys)
            ext_key_len = len(extracted_keys)

            job["lenExtractedKeys"] = ext_key_len
            ratio_extracted = ext_key_len / key_len
            job["perExtKeys"] = ratio_extracted
            temp_other = set(
                [key for key in json_e.keys() if key not in extracted_keys]
            )
            job["otherKeys"] = temp_other
            other_key_len = len(temp_other)
            job["lenOtherKeys"] = other_key_len
            ratio_other = other_key_len / key_len
            job["perOtherKeys"] = ratio_other
            job["softSkills"] = list(set(soft_skills))
            job["hardSkills"] = list(set(hard_skills))
            #         job['skills_key'] = job['softSkills'].union(job['hard_skills'])

            #     skills_li.append(softSkills + hard_skills)
            end_time = time.time()
            time_taken = end_time - st_time
            job["timeTaken"] = time_taken
            job_data.append(job)

        #     with open('./data/raw/17-08-2023/skills.json', 'w') as f:
        #         json.dump(job_data, f, default=set_default)
        final_output = []
        for job_input in job_data:
            final_output.append(
                {
                    "source": job_input.get("source"),
                    "jobId": job_input.get("jobId"),
                    "jobLink": job_input.get("jobLink"),
                    "jobTitle": job_input.get("jobTitle"),
                    "createdAt": job_input.get("createdAt"),
                    "updatedAt": job_input.get("updatedAt"),
                    "applyLink": job_input.get("applyLink"),
                    "softSkills": job_input.get("softSkills"),
                    "hardSkills": job_input.get("hardSkills"),
                    "timeTaken": job_input.get("timeTaken"),
                }
            )
        # skills_collection.insert_many(final_output)
        client.close()
        #     return_output = []
        for job in final_output:
            del job["_id"]
    except Exception as e:
        print(e)
    return jsonify(final_output)


# run()
@app.route("/generate_skills_by_job_ids")
def run_ids():
    load_dotenv()
    mongo_uri = os.getenv("MONGO_URI")
    database_name = os.getenv("DATABASE_NAME")
    source = os.getenv("SOURCE")
    col_name = os.getenv("COLLECTION_NAME")
    FILEPATH = "./job_data_for_skills.csv"
    # Connect to MongoDB using pyMongo
    data = pd.read_csv(FILEPATH)
    try:
        client = MongoClient(mongo_uri)
        # Get a handle on the database
        db = client[database_name]
        coll_name = "jd_skills_parser"
        skills_collection = db[coll_name]
        # Get a handle on the collection

        collection = db[col_name]
        # print(collection)
        #         batch_size = 2  # Number of documents to fetch per batch
        start_idx = 19706
        for idx in range(start_idx, len(data)):
            # print(data.iloc[idx]['job_ids'][1:-1].replace("'","").strip().split(','))
            # For testing, remove for actual use
            # if idx >= 2:
            #     break
            if data.iloc[idx]["count"] <= 9:
                continue
            print(f"Currently at index {idx}")
            li = []
            #             for i in range(idx, idx+batch_size):
            li.extend(
                data.iloc[idx]["listing_id"][1:-1].replace("'", "").strip().split(",")
            )
            li = [e.strip() for e in li]
            filter_condition = {
                "source": {
                    "$in": [source]  # ["Greenhouse","greenhouse"]#,["lever","Lever"]
                },
                "listing_id": {"$in": li},
            }

            # Fetch a batch of data using pagination
            mongo_data = collection.find(filter_condition)
            print(filter_condition)
            # Convert pymongo cursor to a list of dictionaries
            data_list = list(mongo_data)
            #     print(data_list)
            print("-" * 50)
            print(f"Data collected with length {len(data_list)}")
            print(data_list)
            # If no more data, break the loop
            if not data_list:
                continue

            job_data = []

            titles_li = []
            json_li = []
            soft_skills_li = []
            hard_skills_li = []
            len_keys = []
            extracted_keys_li = []
            len_extracted_keys_li = []
            ratio_ext_li = []
            other_keys_li = []
            len_other_keys_li = []
            ratio_oth_li = []
            tt_li = []
            skills_li = []
            # print(jobs.head)
            skills = create_skills()
            for i, job in enumerate(data_list):
                st_time = time.time()
                now = dt.datetime.now(pytz.UTC)
                # Format the 'now' variable as a string in UTC T format
                formatted_time = now.strftime("%Y-%m-%dT%H:%M:%SZ")

                created_at = formatted_time
                updated_at = formatted_time
                job["createdAt"] = created_at
                job["updatedAt"] = updated_at
                if isinstance(job["description"], list):
                    string = ""
                    for e in job["description"]:
                        for key in e.keys():
                            string = string + key + "\n".join(e[key])
                        string += "\n"
                    job["description"] = string
                titles = extract_titles(job["description"])
                #         titles_li.append(titles)
                job["keywords"] = titles
                jd_dict = defaultdict(str)
                for title in titles:
                    jd_dict[title]
                json_e = get_json(jd_dict, job["description"])
                print(json_e)
                job["json"] = json_e
                soft_skills, hard_skills, extracted_keys = get_skills(json_e, skills)
                #     temp_li = []
                #     temp_li.extend(extracted_keys)
                key_len = len(json_e.keys())
                job["lenKeys"] = key_len
                job["extractedKeys"] = list(extracted_keys)
                ext_key_len = len(extracted_keys)

                job["lenExtractedKeys"] = ext_key_len
                ratio_extracted = ext_key_len / key_len
                job["perExtKeys"] = ratio_extracted
                temp_other = list(
                    set([key for key in json_e.keys() if key not in extracted_keys])
                )
                job["otherKeys"] = temp_other
                other_key_len = len(temp_other)
                job["lenOtherKeys"] = other_key_len
                ratio_other = other_key_len / key_len
                job["perOtherKeys"] = ratio_other
                job["softSkills"] = list(set(soft_skills))
                job["hardSkills"] = list(set(hard_skills))
                #     skills_li.append(soft_skills + hard_skills)
                end_time = time.time()
                time_taken = end_time - st_time
                job["timeTaken"] = time_taken
                job_data.append(job)
            final_output = []
            for job_input in job_data:
                final_output.append(
                    {
                        "source": job_input.get("source"),
                        "jobId": job_input.get("listing_id"),
                        "jobDescription": job_input.get("description"),
                        "jobLink": job_input.get("url"),
                        "jobTitle": job_input.get("job_title").strip(),
                        "createdAt": job_input.get("createdAt"),
                        "updatedAt": job_input.get("updatedAt"),
                        "lengthKeys": job_input.get("lenKeys"),
                        "lenExtractedKeys": job_input.get("lenExtractedKeys"),
                        "json": job_input.get("json"),
                        "extractedKeys": job_input.get("extractedKeys"),
                        "perExtKeys": job_input.get("perExtKeys"),
                        "otherKeys": job_input.get("otherKeys"),
                        "lenOtherKeys": job_input.get("lenOtherKeys"),
                        "perOtherKeys": job_input.get("perOtherKeys"),
                        "softSkills": job_input.get("softSkills"),
                        "hardSkills": job_input.get("hardSkills"),
                        "timeTaken": job_input.get("timeTaken"),
                    }
                )
            #         return jsonify(final_output)
            skills_collection.insert_many(final_output)
        # Close the MongoDB connection
        client.close()

    except Exception as ex:
        print(ex)
    return jsonify({"message": "New collection created and data added!"}), 201


# endregion

# region Extractors


@app.route("/experience_extraction", methods=["POST"])
def experience_extraction():
    return handle_extraction(get_experience, request, jsonify)()


@app.route("/experience_level_extraction", methods=["POST"])
def experience_level_extraction():
    return handle_extraction(get_experience_level, request, jsonify)()


@app.route("/salary_extraction", methods=["POST"])
def salary_extraction():
    return handle_extraction(get_salary, request, jsonify)()


@app.route("/employment_type_extraction", methods=["POST"])
def employment_type_extraction():
    return handle_extraction(get_employment_type, request, jsonify)()


# route for employer type extraction
@app.route("/employer_type_extraction", methods=["POST"])
def employer_type_extraction():
    return handle_extraction(get_employer_type, request, jsonify)()


# route for job type extraction
@app.route("/job_type_extraction", methods=["POST"])
def job_type_extraction():
    return handle_extraction(get_job_type, request, jsonify)()


# route for location extraction
@app.route("/country_extraction", methods=["POST"])
def country_extraction():
    return handle_extraction(get_country, request, jsonify)()


# route for job location data extraction based on jobLocations and days data input information
@app.route("/job_data_extraction", methods=["POST"])
def job_data_extraction():
    try:
        input_data = request.get_json()
    except Exception as ex:
        input_data = {}
    days = (
        input_data["days"]
        if "days" in input_data
        else int(os.getenv("JOB_LOCATION_DAYS"))
    )
    job_locations = (
        input_data["jobLocations"]
        if "jobLocations" in input_data
        else literal_eval(os.getenv("JOB_LOCATIONS"))
    )
    collection_name = (
        input_data["collectionName"]
        if "collectionName" in input_data
        else os.getenv("COLLECTION_NAME")
    )
    receiver_email = (
        input_data["receiverEmail"]
        if "receiverEmail" in input_data
        else os.getenv("RECEIVER_EMAIL")
    )
    data = get_db_data_for_location(collection_name, job_locations, days)
    if type(data) == str:
        return {"message": "Invalid data"}, 400
    if data == []:
        return {"message": "No data found"}, 200
    if isinstance(data, list) and len(data) > 0:
        # original data from MongoDb
        df = pd.DataFrame(data)

        missing_df = []
        for column, col_type in columns_to_fill.items():
            print(column, col_type)
            # Initialise column if not present
            df = initialise_column(df, column, col_type)
            # Filled job description null values
            missing_values, df = generate_filled_stats(
                df, column, col_type, col_function_mapping(column)
            )
            missing_df += missing_values

        file_name = get_file_name(days, prefix="job_data")
        folder_path = "data/processed/"
        create_folder(folder_path)
        file_full_path = folder_path + file_name + ".xlsx"

        if "jobDescription" in df.columns:
            df["jobDescription"] = df["jobDescription"].apply(
                lambda x: sanitize_text(str(x))
            )

        # Create an Excel writer object
        with pd.ExcelWriter(file_full_path) as writer:
            # Get all the columns which are present in the existing df
            existing_cols = [col for col in required_cols if col in df.columns]
            # Write each DataFrame to a different sheet in the Excel file
            df[existing_cols].to_excel(writer, sheet_name="jobs_data", index=False)
            temp = get_missing_val_stats(df, missing_df)
            temp.to_excel(writer, sheet_name="missing_data", index=False)
            for key, val in columns_to_fill.items():
                if val == "list":
                    df[f"{key}_exploded"] = df[key].explode().reset_index(drop=True)
                    test = df[f"{key}_exploded"].value_counts().reset_index()
                    test.columns = [f"{key}", "count"]
                    test.to_excel(writer, sheet_name=f"{key}_data", index=False)

        url = os.getenv("EMAIL_API")
        current_date = file_name.split("_")[1]
        # Convert DataFrame to HTML table with CSS classes for styling
        temp_html = temp.to_html(classes="table", index=False, justify="center")

        data = {
            "receiver_email": receiver_email
            if receiver_email is not None
            else os.getenv("RECEIVER_EMAIL"),
            "subject": subject.format(date=current_date),
            "body": body.format(
                date=current_date, jobs_count=df.shape[0], observations_html=temp_html
            ),
            "html_body": True,
        }

        # print(data)
        # Create a dictionary with the file attachment
        files = {
            "attachment": (file_full_path.split("/")[-1], open(file_full_path, "rb"))
        }

        # Send the POST request with parameters and attachment
        response = requests.post(url, data=data, files=files)
        print(response)
        print(response.status_code)
        if response.status_code != 200:
            return (
                jsonify({"message": "Error sending email"}),
                500,
            )
        else:
            remove_file_from_local(file_full_path)
        return (
            jsonify({"message": "Generated report and send on email"}),
            200,
        )


# endregion


if __name__ == "__main__":
    # Run the Flask app with debug mode enabled
    app.run(host="0.0.0.0", port=5001, debug=True)
