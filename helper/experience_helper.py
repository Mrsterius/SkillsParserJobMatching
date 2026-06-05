import re
import numpy as np


def extract_experience(text):
    """
    This function extracts the min and max years of experience required from the text.
    :param text: job description text
    :return: min and max years of experience as a tuple
    """
    try:
        if not isinstance(text, str):
            text = str(text)

        # Regular expression pattern to find years of experience as a range
        range_pattern = r"(\d+)\s*(?:to|-)\s*(\d+)\s*(?:years?|yrs?)"

        # Regular expression pattern to find years of experience as a single value
        single_pattern = r"(\d+)\s*[+-]?\s*(?:years?|yrs?)"

        # Find all matches of the range pattern in the text
        range_matches = re.findall(range_pattern, text, re.IGNORECASE)

        # Find all matches of the single pattern in the text
        single_matches = re.findall(single_pattern, text, re.IGNORECASE)

        # Initialize min and max values to None
        min_experience = None
        max_experience = None

        # If there are range matches, use the min and max values from the range
        if range_matches and isinstance(range_matches, list) and len(range_matches) > 0:
            min_experience, max_experience = zip(
                *[(int(match[0]), int(match[1])) for match in range_matches]
            )
            min_experience = min(min_experience)
            max_experience = max(max_experience)
        elif (
            single_matches
            and isinstance(single_matches, list)
            and len(single_matches) > 0
        ):
            # Extract single values from the single matches
            single_experience = [int(match) for match in single_matches]
            min_experience = min(single_experience)
            max_experience = max(single_experience)

        return min_experience, max_experience
    except Exception as ex:
        print(f"Error processing job description: {ex}")
        return np.nan, np.nan


def get_experience(text):
    """
    This function extracts the min and max years of experience required from the text.
    :param text: job description text
    :return: min and max years of experience as a dictionary
    """
    min_experience, max_experience = extract_experience(text)
    return {"min_experience": min_experience, "max_experience": max_experience}
