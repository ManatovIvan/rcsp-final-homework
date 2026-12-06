import logging

logger = logging.getLogger("notifications")


def send_task_email(email: str, title: str) -> None:
    """Фоновая отправка письма о создании задачи.

    В MVP письмо не уходит наружу, а пишется в лог. Точка замены на
    реальный SMTP или Celery-таск.
    """
    logger.info("Task '%s' created, email sent to %s", title, email)
