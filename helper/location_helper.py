def get_country(text):
    """
    This function extracts the country from the text.
    :param text: job description text
    :return: country name
    """

    if "united state" in text.lower() or "us" in text.lower() or "usa" in text.lower():
        return "United States"
