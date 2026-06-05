import re


def extract_salary(text):
    """
    Extract the minimum and maximum salary from the job description text.
    :param text: job description text
    :return: minimum and maximum salary
    """
    # remove the currency symbols from the text

    # Define a regular expression pattern to extract salary information
    salary_pattern = r"\$([\d,]+)\s?-\s?\$([\d,]+)|\$\d{2,3},\d{3}(?=\s?[A-Za-z]+)"

    # Search for salary information in the job description
    salary_info = re.findall(salary_pattern, text)

    if salary_info:
        min_salary = ""
        max_salary = ""
        for match in salary_info:
            if match[0]:
                min_salary = match[0].replace(",", "")
            if match[1]:
                max_salary = match[1].replace(",", "")

        if min_salary and max_salary:
            # removing symbols from the salary
            min_salary = remove_currency_symbols(str(min_salary))
            max_salary = remove_currency_symbols(str(max_salary))
            return min_salary, max_salary
        else:
            return None, None
    else:
        return None, None


def remove_currency_symbols(text):
    """
    Remove the currency symbols from the text.
    :param text: job description text
    :return: job description text without currency symbols
    """
    # Remove the newline characters from the text
    text = text.replace("\n", " ")

    # Remove the tab characters from the text
    text = text.replace("\t", " ")

    # Remove the extra spaces from the text
    text = re.sub(r"\s+", " ", text)

    # Remove the dollar sign from the text
    text = text.replace("$", "")

    # Remove the pound sign from the text
    text = text.replace("#", "")

    # Remove the percent sign from the text
    text = text.replace("%", "")

    # Remove the asterisk sign from the text
    text = text.replace("*", "")

    # Remove the exclamation mark from the text
    text = text.replace("!", "")

    # Remove the question mark from the text
    text = text.replace("?", "")

    # Remove the comma from the text
    text = text.replace(",", "")

    # Remove the period from the text
    text = text.replace(".", "")

    # Remove the dash from the text
    text = text.replace("-", "")

    # Remove the plus sign from the text
    text = text.replace("+", "")

    # Remove the slash from the text
    text = text.replace("/", "")

    # Remove USD from the text
    text = text.replace("USD", "")

    # Remove EUR from the text
    text = text.replace("EUR", "")

    # Remove GBP from the text
    text = text.replace("GBP", "")

    return text


def get_salary(description):
    """
    Get the salary information from the job description text.
    :param description: job description text
    :return: formatted salary information
    """
    min_salary, max_salary = extract_salary(description)
    return {"min_salary": min_salary, "max_salary": max_salary}
