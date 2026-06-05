from helper.helper import identify_types
from helper.experience_helper import extract_experience
from helper.experience_level_helper import get_experience_level
from helper.location_helper import get_country
from helper.salary_helper import extract_salary
from params.params import job_types, employment_types, employer_types
import numpy as np
import pandas as pd


def get_missing_values_stats(df):
    """
    Get the missing values stats for the given dataframe.
    :param df: dataframe
    :return:
    """
    return round(df.isnull().sum() / len(df), 2)


def fill_null_type_features(
    df, description_col, actual_col, job_types, special_case=False
):
    """
    Fill null values in the actual column with the values from the description column.
    :param df: dataframe
    :param description_col: description column
    :param actual_col: actual column
    :param job_types: job types
    :param special_case: if true, then the actual column is not filled with the values from the description column.
    :return:
    """
    df[f"desc_{actual_col}"] = df[description_col].apply(
        lambda x: identify_types(str(x), job_types) if x is not None else np.nan
    )
    df[f"desc_{actual_col}_count"] = df[f"desc_{actual_col}"].apply(
        lambda x: len(x) if isinstance(x, list) else 0 if x is not None else 0
    )
    print(
        "Description based null counts:", df[df[f"desc_{actual_col}_count"] <= 0].shape
    )

    if special_case:
        df[f"{actual_col}_transformed"] = df[actual_col]
        df[actual_col] = df[actual_col].apply(
            lambda x: identify_types(str(x), job_types) if x is not None else np.nan
        )
    df[f"{actual_col}_count"] = df[actual_col].apply(
        lambda x: len(x) if isinstance(x, list) else 0 if x is not None else 0
    )
    print("Actual column based null counts:", df[df[f"{actual_col}_count"] <= 0].shape)

    df[actual_col] = np.where(
        (df[f"{actual_col}_count"] <= 0)
        | (df[f"{actual_col}_count"] < df[f"desc_{actual_col}_count"]),
        df[f"desc_{actual_col}"],
        df[actual_col],
    )
    df[f"{actual_col}_count"] = df[actual_col].apply(
        lambda x: len(x) if isinstance(x, list) else 0 if x is not None else 0
    )
    print("Final null counts:", df[df[f"{actual_col}_count"] <= 0].shape)
    return df


def fill_job_description(df):
    """
    Fill missing values of job description column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    if "description" in df.columns and "jobDescription" in df.columns:
        df["jobDescription"].fillna(df["description"], inplace=True)
    return df


def fill_experience_level(df):
    """
    Fill missing values of experience level column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    # Get experience level from jobDescription
    if "jobDescription" in df.columns:
        df = df[~df["jobDescription"].isna()]
        df["desc_exp_level"] = df["jobDescription"].apply(
            lambda x: get_experience_level(x)
        )
        df["desc_exp_level_count"] = df["desc_exp_level"].apply(lambda x: len(x))

        # desc_exp_level_count <=0
        print(
            "Missing values in desc exp level count:",
            df[df["desc_exp_level_count"] <= 0].shape[0],
        )

    # Get experience level from job title
    if "jobTitle" in df.columns:
        df["title_exp_level"] = df["jobTitle"].apply(lambda x: get_experience_level(x))
        df["title_exp_level_count"] = df["title_exp_level"].apply(lambda x: len(x))

        # title_exp_level_count <=0
        print(
            "Missing values in job title exp level count:",
            df[df["title_exp_level_count"] <= 0].shape[0],
        )

    # Combining the information of experience level using both description experience and job title experience
    df["experienceLevel"] = np.where(
        df["desc_exp_level_count"] <= 0, df["title_exp_level"], df["desc_exp_level"]
    )
    df["experienceLevel_count"] = df["experienceLevel"].apply(lambda x: len(x))

    # desc_exp_level_count <=0
    print(
        "Final missing values in exp level count:",
        df[df["experienceLevel_count"] <= 0].shape[0],
    )
    return df


def fill_country(df):
    """
    Fill missing values of country column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    # Get country from jobDescription
    if "jobLocation" in df.columns:
        df = df[~df["jobLocation"].isna()]
        df["country"] = df["jobLocation"].apply(lambda x: get_country(x))
    return df


def fill_employment_type(df):
    """
    Fill missing values of employment type column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    # Get employment type from jobDescription
    if "jobDescription" in df.columns:
        df = df[~df["jobDescription"].isna()]
        df = fill_null_type_features(
            df, "jobDescription", "employmentType", employment_types
        )
    if "jobType" in df.columns:
        df["jobType_copy"] = df["jobType"]
        fill_null_type_features(
            df, "jobDescription", "jobType_copy", employment_types, special_case=True
        )

        # After handling missing values from jobType + description and Employment Type
        actual_col = "employmentType"
        df[actual_col] = np.where(
            (df[f"{actual_col}_count"] <= 0)
            | (df[f"{actual_col}_count"] < df[f"jobType_copy_count"]),
            df[f"jobType_copy"],
            df[actual_col],
        )
        df[f"{actual_col}_count"] = df[actual_col].apply(
            lambda x: len(x) if x is not None else np.nan
        )
        print(
            "Final null counts:",
            df[df[f"{actual_col}_count"] <= 0].shape,
            df[df[f"{actual_col}_count"] <= 0].shape[0] * 100 / df.shape[0],
        )
    return df


def fill_employer_type(df):
    """
    Fill missing values of employer type column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    # Get employer type from jobDescription
    if "jobDescription" in df.columns:
        df = df[~df["jobDescription"].isna()]
        df = fill_null_type_features(
            df, "jobDescription", "employerType", employer_types
        )
    return df


def fill_job_type(df):
    """
    Fill missing values of job type column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    if "jobType" in df.columns:
        # copying jobType in 1 more column
        df["jobType_original"] = df["jobType"]
        # Convert string-type values in the "jobType" column into a list by splitting them using ","
        df["jobType"] = df["jobType"].apply(
            lambda x: x.split(",") if isinstance(x, str) else x
        )
    # Get job type from jobDescription
    if "jobDescription" in df.columns:
        df = df[~df["jobDescription"].isna()]
        df = fill_null_type_features(
            df, "jobDescription", "jobType", job_types, special_case=True
        )

    # Replacement value with the same length as the DataFrame
    df["jobType_replacement"] = [["Other-Onsite"]] * len(df)

    # Use numpy.where() to replace values based on the condition
    df["jobType"] = np.where(
        df["jobType_count"] <= 0, df["jobType_replacement"], df["jobType"]
    )

    return df


def fill_salary(df):
    """
    Fill missing values of salary column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    # Get salary from jobDescription
    if "jobDescription" in df.columns:
        df = df[~df["jobDescription"].isna()]
        df[["descMinSalary", "descMaxSalary"]] = df["jobDescription"].apply(
            lambda x: pd.Series(extract_salary(str(x)))
            if isinstance(x, (str, bytes))
            else pd.Series([None, None])
        )
        df["minSalary"] = np.where(
            df["minSalary"].isna(), df["descMinSalary"], df["minSalary"]
        )
        df["maxSalary"] = np.where(
            df["maxSalary"].isna(), df["descMaxSalary"], df["maxSalary"]
        )

    return df


def fill_experience(df):
    """
    Fill missing values of experience column with description column values
    :param df: The dataframe
    :return: The dataframe
    """
    # Get experience from jobDescription
    if "jobDescription" in df.columns:
        df = df[~df["jobDescription"].isna()]

        # Apply the extract_experience function to the DataFrame
        df[["minExperience", "maxExperience"]] = df["jobDescription"].apply(
            lambda x: pd.Series(extract_experience(str(x)))
            if isinstance(x, (str, bytes))
            else pd.Series([None, None])
        )
    return df


def col_function_mapping(col):
    """
    Map column with the associated function
    """
    if col == "jobDescription":
        return fill_job_description
    elif col == "experienceLevel":
        return fill_experience_level
    elif col == "country":
        return fill_country
    elif col == "employmentType":
        return fill_employment_type
    elif col == "jobType":
        return fill_job_type
    elif col == "employerType":
        return fill_employer_type
    elif col == "minSalary":
        return fill_salary
    elif col == "minExperience":
        return fill_experience


def get_missing_val_stats(df, missing_df):
    """
    Get missing value stats and convert them into dataframe
    :param df: dataframe
    :param missing_df: missing value stats
    :return: dataframe with missing value stats
    """
    temp1 = pd.DataFrame(
        missing_df, columns=["column", "type", "before_null_fill", "after_null_fill"]
    )
    temp1["before_null_fill"] = temp1["before_null_fill"].astype("int")
    temp1["after_null_fill"] = temp1["after_null_fill"].astype("int")
    temp1["pct_before_null_fill"] = round(
        temp1["before_null_fill"] / df.shape[0] * 100, 2
    )
    temp1["pct_after_null_fill"] = round(
        temp1["after_null_fill"] / df.shape[0] * 100, 2
    )
    return temp1
