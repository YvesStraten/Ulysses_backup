from typing import cast
from PySide6.QtGui import QFileOpenEvent, QGuiApplication
from PySide6.QtCore import QEvent, QUrlQuery, QUrl, QTimer
from PySide6.QtWidgets import QMainWindow, QPlainTextEdit, QVBoxLayout, QWidget, QApplication, QDialog
import subprocess
from urllib.parse import quote, unquote
import sys
import json

from fetcher import UlyssesFetcher
from ulysses.library import UlyssesLibrary
from ulysses.node import DecodedUlyssesSheet, UlyssesGroup, UlyssesSheet

class MyApp(QApplication):
    __access_token: str
    __fetcher: UlyssesFetcher

    def event(self, event: QEvent) -> bool: # custom event handler
        if event.type() == QEvent.Type.FileOpen:
            file_open_event = cast(QFileOpenEvent, event)  
            url = file_open_event.url()
            scheme = url.scheme()
            host = url.host()

            if scheme == "ulyssesbackuper" and host == "x-callback-url":
                path = url.path()
                query = QUrlQuery(url)

                match path:
                    case path if path == "/authorize":
                        if query.hasQueryItem("access-token"):
                            print("Got an access token from ulysses!")

                            access_token = query.queryItemValue("access-token")
                            self.__access_token = access_token

                            library_callback = "ulysses://x-callback-url/get-root-items?recursive=YES&access-token=" + access_token + "&x-success=ulyssesbackuper://x-callback-url/library" 
                            subprocess.run(["open", library_callback])
                        
                    case path if path == "/library":
                        if query.hasQueryItem("items"):
                            decoded_items = unquote(query.queryItemValue("items"))
                            items = json.loads(decoded_items)
                            items = map(lambda item: UlyssesGroup(**item), items)

                            library = UlyssesLibrary(nodes=list(items))

                            sheet_queue: list[UlyssesSheet] = []
                            for node in library.nodes: 
                                sheets = node.get_group_sheets()
                                sheet_queue.extend(sheets)

                            self.__fetcher = UlyssesFetcher(self.__access_token, sheet_queue)
                            self.__fetcher.start_fetch()

                    case path if path == "/write-item":
                        if query.hasQueryItem("sheet") and query.hasQueryItem("path"):
                            decoded_sheet = json.loads(unquote(query.queryItemValue("sheet")))
                            decoded_path = unquote(query.queryItemValue("path"))

                            sheet = DecodedUlyssesSheet(**decoded_sheet)

                            self.__fetcher.write_sheet(decoded_path, sheet)

                    case _:
                        print("Ignoring path", path)
            else:
                print("Ignoring open event", file_open_event.url())  # log the deeplink to console
        return super().event(event)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        text = QPlainTextEdit("Asking Ulysses for authorization", readOnly=True)
        layout = QVBoxLayout()
        layout.addWidget(text)

        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget) 

        app_name = quote("Ulysses Backuper")
        subprocess.run(["open", f"ulysses://x-callback-url/authorize?appname={app_name}&x-success=ulyssesbackuper://x-callback-url/authorize"])

if __name__ == "__main__":
    app = MyApp(sys.argv)

    w = MainWindow()
    w.show()
    app.exec()