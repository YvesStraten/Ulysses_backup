import os
from pathlib import Path
import subprocess
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QMessageBox, QApplication
from urllib.parse import quote
from ulysses.node import DecodedUlyssesSheet, UlyssesSheet

"""
This class handles fetching of Ulysses sheets
Adding sleep time to each request so that the 
OS is not overloaded
"""
class UlyssesFetcher:
    __access_token: str
    __sheet_queue: list[UlyssesSheet]
    __is_fetching: bool
    __timeout_timer: QTimer

    def __init__(self, access_token: str, sheet_queue: list[UlyssesSheet]) -> None:
        self.__access_token = access_token
        self.__sheet_queue = sheet_queue
        self.__is_fetching = False

        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(self.on_timeout)
        self.__timeout_timer = timer
        
    def start_fetch(self):
        if not self.__is_fetching and self.__sheet_queue:
            self.__is_fetching = True
            self.fetch_sheet()

    def fetch_sheet(self):
        queue = self.__sheet_queue
        if not queue:
            print("Done with all sheets!")
            message = QMessageBox()
            message.setWindowTitle("Done!")
            message.setText("Successfully exported all sheets")
            message.exec()

            instance = QApplication.instance()
            if instance:
                QTimer.singleShot(1000, instance.quit) 

            return
        else: 
            next_sheet = queue.pop(0)
            print("Processing sheet", next_sheet.get_path())
            self.__timeout_timer.start(5000)

            end_point = quote("ulyssesbackuper://x-callback-url/write-item?path=" + next_sheet.get_path())
            library_callback = "ulysses://x-callback-url/read-sheet?text=YES&access-token=" + self.__access_token + "&id=" + next_sheet.identifier + "&x-success=" + end_point
            subprocess.run(["open", "-g", library_callback])

    def write_sheet(self, decoded_path: str, sheet: DecodedUlyssesSheet):
        if self.__timeout_timer.isActive():
            self.__timeout_timer.stop()

        path = f"{Path.home()}/Downloads/Ulysses_backuped/{decoded_path}.md"
        os.makedirs(os.path.dirname(path), exist_ok=True)
        lines = sheet.text.splitlines(keepends=True)[1:]
        with open(path, "w") as file:
            file.writelines(lines)

        QTimer.singleShot(50, self.fetch_sheet)

    def on_timeout(self):
        message = QMessageBox()
        message.setWindowTitle("Something went wrong!")
        message.setText(f"Ulysses seems to have crashed, there were {len(self.__sheet_queue)} sheets remaining")
        message.exec()

        instance = QApplication.instance()
        if instance:
            QTimer.singleShot(1000, instance.quit)