from fetch_papers import HFPaper
from email.header import Header
from email.mime.text import MIMEText
from email.utils import parseaddr, formataddr
import smtplib
from loguru import logger

framework = """
<!DOCTYPE HTML>
<html>
<head>
  <meta charset="utf-8">
  <style>
    body { font-family: Arial, sans-serif; }
  </style>
</head>
<body>

<div>
    __CONTENT__
</div>

<br><br>
<div>
To unsubscribe, remove your email in your Github Action setting.
</div>

</body>
</html>
"""


def get_block_html(rank: int, paper: HFPaper) -> str:
    num_authors = len(paper.authors)
    if num_authors <= 5:
        authors_str = ", ".join(paper.authors)
    else:
        authors_str = ", ".join(paper.authors[:3] + ["..."] + paper.authors[-2:])

    block = f"""
<table border="0" cellpadding="0" cellspacing="0" width="100%" style="font-family: Arial, sans-serif; border: 1px solid #ddd; border-radius: 8px; padding: 16px; background-color: #f9f9f9;">
  <tr>
    <td style="font-size: 20px; font-weight: bold; color: #333;">
      #{rank} <a href="{paper.hf_url}" style="color: #333; text-decoration: none;">{paper.title}</a>
    </td>
  </tr>
  <tr>
    <td style="font-size: 14px; color: #666; padding: 8px 0;">
      {authors_str}
    </td>
  </tr>
  <tr>
    <td style="font-size: 14px; color: #333; padding: 4px 0;">
      🔥 <strong>{paper.upvotes}</strong> upvotes
    </td>
  </tr>
  <tr>
    <td style="font-size: 14px; color: #333; padding: 8px 0;">
      <strong>中文摘要：</strong>{paper.summary_zh}
    </td>
  </tr>
  <tr>
    <td style="padding: 8px 0;">
      <a href="{paper.hf_url}" style="display: inline-block; text-decoration: none; font-size: 14px; font-weight: bold; color: #fff; background-color: #f5a623; padding: 8px 16px; border-radius: 4px;">HuggingFace</a>
      <a href="{paper.arxiv_url}" style="display: inline-block; text-decoration: none; font-size: 14px; font-weight: bold; color: #fff; background-color: #d9534f; padding: 8px 16px; border-radius: 4px; margin-left: 8px;">arXiv</a>
    </td>
  </tr>
</table>
"""
    return block


def render_email(papers: list[HFPaper], date_str: str) -> str:
    if not papers:
        content = """
<table border="0" cellpadding="0" cellspacing="0" width="100%" style="font-family: Arial, sans-serif; border: 1px solid #ddd; border-radius: 8px; padding: 16px; background-color: #f9f9f9;">
  <tr>
    <td style="font-size: 20px; font-weight: bold; color: #333;">
      No Papers Today. Take a Rest!
    </td>
  </tr>
</table>
"""
        return framework.replace("__CONTENT__", content)

    parts = [get_block_html(i + 1, p) for i, p in enumerate(papers)]
    content = "<br>".join(parts)
    return framework.replace("__CONTENT__", content)


def send_email(
    sender: str,
    receiver: str,
    password: str,
    smtp_server: str,
    smtp_port: int,
    html: str,
    date_str: str,
):
    def _format_addr(s):
        name, addr = parseaddr(s)
        return formataddr((Header(name, "utf-8").encode(), addr))

    msg = MIMEText(html, "html", "utf-8")
    msg["From"] = _format_addr("Github Action <%s>" % sender)
    msg["To"] = _format_addr("You <%s>" % receiver)
    display_date = date_str.replace("-", "/")
    msg["Subject"] = Header(f"HuggingFace Daily {display_date}", "utf-8").encode()

    try:
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
    except Exception as e:
        logger.warning(f"Failed to use TLS: {e}. Falling back to SSL.")
        server = smtplib.SMTP_SSL(smtp_server, smtp_port)

    server.login(sender, password)
    server.sendmail(sender, [receiver], msg.as_string())
    server.quit()
