from helper.helper import identify_types
from params.params import employer_types


def get_employer_type(text):
    """
    :param text: the job description
    :return: a dictionary with the key "employer_types" and the value of the list of employer types
    """
    return {"employer_types": identify_types(text, employer_types)}
