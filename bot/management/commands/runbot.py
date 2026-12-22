import logging

from django.core.management.base import BaseCommand

from bot.bot import run_polling

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Запуск Telegram бота для поиска и отправки песен"

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Запуск Telegram бота..."))
        try:
            run_polling()
        except KeyboardInterrupt:
            self.stdout.write(self.style.NOTICE("Бот остановлен."))
