from datetime import datetime, timedelta
from unidecode import unidecode
import re
import numpy as np
import os


# Function to identify job types in the job description text
def identify_types(text, types):
    """
    Identify job types in the job description text. These job types can be employmentType, employerType etc.
    :param text: job description text
    :param types: job types
    :return: job types in the job description text
    """
    found_job_types = []
    for job_type, pattern in types.items():
        if re.search(pattern, text, re.IGNORECASE):
            found_job_types.append(job_type)
    return found_job_types


def handle_extraction(extract_function, request, jsonify):
    """
    Wrapper function to handle the extraction of data.
    :param extract_function: function to extract data
    :param request: request object
    :param jsonify: function to jsonify
    :return:
    """

    def wrapper():
        """
        Wrapper function to handle the extraction of data.
        :return:
        """
        try:
            input_data_list = request.get_json()

            # Check if input data is empty
            if len(input_data_list) == 0:
                return jsonify({"message": "Input data is empty!"}), 400

            result_list = []

            for data in input_data_list:
                # Check if job description is missing
                if "jobDescription" not in data:
                    return jsonify({"message": "Job description is missing!"}), 400

                # Extract data
                extracted_data = extract_function(data["jobDescription"])
                result_list.append(extracted_data)

            return jsonify(result_list)
        except Exception as ex:
            print(ex)
            return (
                jsonify({"message": f"Error extracting {extract_function.__name__}!"}),
                500,
            )

    return wrapper


def initialise_column(df, column, fill_type):
    """
    Initialize the feature engineered or missing columns in dataset
    :param df: dataframe
    :param column: column name
    :param fill_type: fill type
    :return: dataframe with the column initialized. e.g. df["column"] = np.nan or df["column"] = [[]] * df.shape[0] if fill_type == "list" or fill_type == "integer" or fill_type == "string"
    """
    if column not in df.columns:
        print("-" * 100)
        print(f"Initializing column: {column}")
        # Initialize the column based on the fill_type
        if fill_type in ["string", "integer"]:
            df[column] = np.nan
        elif fill_type == "list":
            df[column] = [[]] * df.shape[0]
    return df


def generate_filled_stats(df, column, dtype, function):
    """
    Generate filled stats for a given column
    :param df: dataframe
    :param column: column name
    :param dtype: column data type
    :param function: function to fill the column
    :return: list of stats for the column filled with the function. e.g. [column, dtype, before_null_fill, after_null_fill]
    """
    temp = []
    before_null_fill, after_null_fill = 0, 0
    if column not in df.columns:
        return temp
    if dtype in ["string", "integer"]:
        before_null_fill = df[column].isna().sum()
        df = function(df)
        after_null_fill = df[column].isna().sum()
    if dtype == "list":
        df[f"{column}_val_count"] = df[column].apply(
            lambda x: len(x) if isinstance(x, list) else 0 if x is not None else 0
        )
        before_null_fill = df[df[f"{column}_val_count"] <= 0].shape[0]
        df = function(df)
        df[f"{column}_val_count"] = df[column].apply(
            lambda x: len(x) if isinstance(x, list) else 0 if x is not None else 0
        )
        after_null_fill = df[df[f"{column}_val_count"] <= 0].shape[0]
    temp.append([column, dtype, str(before_null_fill), str(after_null_fill)])
    return temp, df


def get_file_name(days, prefix="job_data"):
    """
    Get file name based on the days and prefix
    :param days: number of days
    :param prefix: prefix
    :return: file name
    """
    # Get today's date
    today_date = datetime.now().strftime("%Y-%m-%d")
    # Calculate the date 7 days ago
    days_ago = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    file_name = prefix + "_" + days_ago + "_" + today_date
    return file_name


def remove_file_from_local(file_path):
    """
    Remove file from local based on the file path
    """
    # Check if the file exists before attempting to remove it
    if os.path.exists(file_path):
        # Remove the file
        os.remove(file_path)
        print(f'File "{file_path}" has been successfully removed.')
    else:
        print(f'File "{file_path}" not found.')


def create_folder(folder_path):
    """
    Create folder based on the folder path
    """
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f'Folder "{folder_path}" has been successfully created.')
    else:
        print(f'Folder "{folder_path}" already exists.')


def sanitize_text(text):
    # Transliterate Unicode characters to ASCII equivalents
    sanitized_text = unidecode(text)
    # Remove any other non-ASCII characters
    sanitized_text = "".join(char for char in sanitized_text if ord(char) < 128)
    return sanitized_text
