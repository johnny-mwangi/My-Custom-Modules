from odoo.exceptions import ValidationError, MissingError
from datetime import timedelta


def full_time_calc(t1, t2):
    if t1 and t2:
        t_diff = t2 - t1
        days, seconds = divmod(t_diff.total_seconds(), 24 * 3600)
        hours, seconds = divmod(seconds, 3600)
        minutes, _ = divmod(seconds, 60)
        result = "{} days, {} hours, {} minutes".format(int(days), int(hours), int(minutes))
        return result
    else:
        raise MissingError("Cannot calculate time taken without either start/end time.")


def send_email_activity(s, to, msg, tmp, sub):
    to_mails = ', '.join(str(email) for email in to if isinstance(email, str))
    if sub and to and msg:
        if sub and to and msg:
            tmp.write({'email_to': to_mails,
                       'subject': sub,
                       'body_html': msg})
            tmp.send_mail(force_send=True)
    else:
        raise ValidationError("email requires an address, subject and message")