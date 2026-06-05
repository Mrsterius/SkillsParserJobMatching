def get_experience_level(text):
    """
    Get if the job description contains any experience level ie Entry-level, Senior Level etc.
    :param text: job description text
    :return: List of experience levels, empty list if no experience level is found
    """

    temp = []
    if (
        str(text).lower().find("internship") != -1
        or str(text).lower().find("intern") != -1
    ):
        temp.append("Internship Level")

    if str(text).lower().find("grad") != -1 or str(text).lower().find("graduate") != -1:
        temp.append("Graduate Level")

    if str(text).lower().find("fresher") != -1:
        temp.append("Fresher Level")

    if str(text).lower().find("entry") != -1:
        temp.append("Entry Level")

    if str(text).lower().find("associate") != -1:
        temp.append("Associate Level")

    if (
        str(text).lower().find("junior") != -1
        or str(text).lower().find("juniour") != -1
        or str(text).lower().find("jr.") != -1
    ):
        temp.append("Junior Level")

    if (
        str(text).lower().find("senior") != -1
        or str(text).lower().find("seniour") != -1
        or str(text).lower().find("sr.") != -1
    ):
        temp.append("Senior Level")

    if str(text).lower().find("mid") != -1:
        temp.append("Mid-Senior Level")

    if str(text).lower().find("lead") != -1:
        temp.append("Lead Level")

    if str(text).lower().find("manager") != -1:
        temp.append("Manager Level")

    if str(text).lower().find("director") != -1:
        temp.append("Director Level")

    if str(text).lower().find("assistant") != -1:
        temp.append("Assistant Level")

    if str(text).lower().find("ceo") != -1:
        temp.append("CEO Level")

    if str(text).lower().find("cfo") != -1:
        temp.append("CFO Level")

    if str(text).lower().find("coo") != -1:
        temp.append("COO Level")

    if str(text).lower().find("cto") != -1:
        temp.append("CTO Level")

    if str(text).lower().find("cta") != -1:
        temp.append("CTA Level")

    if str(text).lower().find("cma") != -1:
        temp.append("CMA Level")

    if str(text).lower().find("executive") != -1:
        temp.append("Executive Level")
    return temp
