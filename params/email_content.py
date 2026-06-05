subject = "Job Data Stats Report - {date}"

# Your HTML email template with the styled observations table
body = """
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Job Data Stats Report</title>
    <style>
        .table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 20px;
        }}
        .table th, .table td {{
            border: 1px solid #dddddd;
            text-align: left;
            padding: 8px;
        }}
        .table th {{
            background-color: #f2f2f2;
        }}
    </style>
</head>

<body style="font-family: Arial, sans-serif;">

    <div style="max-width: 600px; margin: 0 auto;">
        <h2 style="text-align: center;">Job Data Stats Report</h2>

        <p>Dear Team,</p>

        <p>I hope this email finds you well. We are pleased to provide you with the job data stats report for {date}. This report includes valuable insights into the current job market trends and our platform's performance in gathering and processing job data.</p>

        <h3>Summary of Job Data Stats:</h3>
        <ul>
            <li>Total Jobs Scraped: {jobs_count}</li>
        </ul>

        <h3>Significant Observations and Trends:</h3>
        <div>
            {observations_html}
        </div>

        <p>Please feel free to reach out if you have any questions or need further details regarding the data presented. We value your feedback, and it's essential for us to ensure the information we provide aligns with your needs.</p>

        <p>Thank you for your attention, and we look forward to supporting your job-related endeavors further.</p>

        <p>Best Regards,<br>Rajan Garg</p>
    </div>

</body>

</html>
"""
