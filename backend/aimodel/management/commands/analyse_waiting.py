"""Analyses scans that are still waiting, for example after the model files were added."""

from django.core.management.base import BaseCommand

from aimodel.analysis import analyse_waiting, model_ready


class Command(BaseCommand):
    help = "Analyse scans that are waiting for analysis."

    def handle(self, *args, **options):
        if model_ready() is None:
            self.stdout.write("No model is ready: release a version on the AI Model page first.")
            return
        self.stdout.write(f"Analysed {analyse_waiting()} scan(s).")
