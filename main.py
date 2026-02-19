import argparse
import datetime
import os
import sys

from dotenv import load_dotenv
from loguru import logger

load_dotenv(override=True)

from fetch_papers import fetch_daily_papers
from construct_email import render_email, send_email
from llm import set_global_llm, get_llm

parser = argparse.ArgumentParser(description="HuggingFace Daily Papers Email")


def add_argument(*args, **kwargs):
    def get_env(key: str, default=None):
        v = os.environ.get(key)
        if v == "" or v is None:
            return default
        return v

    parser.add_argument(*args, **kwargs)
    arg_full_name = kwargs.get("dest", args[-1][2:])
    env_name = arg_full_name.upper()
    env_value = get_env(env_name)
    if env_value is not None:
        if kwargs.get("type") == bool:
            env_value = env_value.lower() in ["true", "1"]
        else:
            env_value = kwargs.get("type", str)(env_value)
        parser.set_defaults(**{arg_full_name: env_value})


if __name__ == "__main__":
    logger.remove()
    logger.add(sys.stdout, level="INFO")

    add_argument("--llm_api_key", type=str, help="LLM API key")
    add_argument(
        "--llm_api_base",
        type=str,
        help="LLM API base URL",
        default="https://api.openai.com/v1",
    )
    add_argument(
        "--model_name",
        type=str,
        help="LLM model name",
        default="gpt-4o-mini",
    )
    add_argument("--smtp_server", type=str, help="SMTP server")
    add_argument("--smtp_port", type=int, help="SMTP port")
    add_argument("--sender", type=str, help="Sender email address")
    add_argument("--sender_password", type=str, help="Sender email password")
    add_argument("--receiver", type=str, help="Receiver email address")

    args = parser.parse_args()

    date_str = datetime.datetime.utcnow().date().strftime("%Y-%m-%d")
    logger.info(f"Fetching HuggingFace daily papers for {date_str}...")

    papers = fetch_daily_papers(date_str, top_n=10)

    if not papers:
        logger.info("No papers found for today. Exiting.")
        sys.exit(0)

    logger.info(f"Fetched {len(papers)} papers. Generating Chinese summaries...")
    set_global_llm(
        api_key=args.llm_api_key,
        base_url=args.llm_api_base,
        model=args.model_name,
    )
    llm = get_llm()

    system_msg = {
        "role": "system",
        "content": "你是专业的学术论文摘要助手，请将英文摘要总结为简洁的中文，保留核心贡献和关键发现，不超过200字。",
    }

    for i, paper in enumerate(papers):
        logger.info(f"Summarizing paper {i + 1}/{len(papers)}: {paper.title[:60]}...")
        user_msg = {
            "role": "user",
            "content": f"请将以下论文摘要总结为中文：\n\n{paper.abstract}",
        }
        paper.summary_zh = llm.generate([system_msg, user_msg])

    logger.info("Rendering email...")
    html = render_email(papers, date_str)

    logger.info("Sending email...")
    send_email(
        sender=args.sender,
        receiver=args.receiver,
        password=args.sender_password,
        smtp_server=args.smtp_server,
        smtp_port=args.smtp_port,
        html=html,
        date_str=date_str,
    )
    logger.success(
        "Email sent successfully! If you don't receive it, check your configuration and junk folder."
    )
