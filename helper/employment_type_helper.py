from helper.helper import identify_types
from params.params import employment_types


def get_employment_type(text):
    """
    :param text: the job description
    :return: a dictionary with the key "employment_type" and the value of the list of employment types
    """
    return {"employment_type": identify_types(text, employment_types)}
