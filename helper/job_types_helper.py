from helper.helper import identify_types
from params.params import job_types


def get_job_type(text):
    """
    :param text: the job description
    :return: a dictionary with the key "job_types" and the value of the list of job types
    """
    return {"job_types": identify_types(text, job_types)}
