# using SendGrid's Python Library
# https://github.com/sendgrid/sendgrid-python
import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail

def xrai_recovery_email(key="thingy"):
    the_email = f'''
    <div style="font-family: Arial, sans-serif; color: #333; line-height: 1.5; max-width: 600px; margin: 7px; padding: 20px; border: 1px solid #e0e0e0; border-radius: 8px;">
        <div style="text-align: center;">
            <img src="https://xrai.me/static/images/xbones.png" alt="XRAI Logo" style="max-width: 150px; margin-bottom: 20px;">
        </div>

        <h2 style="text-align: center; color: #111;">XRAI - Password Reset Request</h2>

        <p>Hello,</p>

        <p>A password reset was requested for the account associated with this email. If you did not request this, you can safely ignore this message.</p>

        <p style="text-align: center;">
            <a href="https://xrai.me/resetpass?key={key}"
               style="display: inline-block; padding: 12px 24px; background-color: #007BFF; color: #fff; text-decoration: none; border-radius: 6px; font-weight: bold;">
               Reset Password
            </a>
        </p>

        <p style="font-size: 0.9em; color: #666; text-align: center;">
            If the button above does not work, copy and paste this link into your browser:<br>
            https://xrai.me/resetpass?key={key}
        </p>

        <p style="font-size: 0.8em; color: #999; text-align: center; margin-top: 30px;">
            &copy; 2025 XRAI. All rights reserved.
        </p>
    </div>
    '''
    return the_email

def xrai_send_email(to_emails, subject, content):
    message = Mail(
        from_email='no_reply@xrai.me',
        to_emails=to_emails,
        subject=subject,
        html_content=content
    )
    try:
        apiKey = os.getenv('SENDGRID_API_KEY')
        if apiKey is None:
            raise Exception("Invalid Sendgrid API KEY (or none present)!!")
        sg = SendGridAPIClient(apiKey)
        # sg.set_sendgrid_data_residency("eu")
        # uncomment the above line if you are sending mail using a regional EU subuser
        sg.send(message)
        # print(response.status_code)
        # print(response.body)
        # print(response.headers)
        return True
    except Exception as e:
        print(e.message)
        return False
    pass
