import os
import subprocess
import sys
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QTextEdit, QLineEdit, QFileDialog, QMessageBox)
from desktop.adb import AndroidBridge
from desktop.storage import DATA, add_note

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SAEM TECH MOBILE — Windows Workstation")
        self.resize(980, 680)
        self.bridge = AndroidBridge()
        self.serial = None
        root = QWidget()
        layout = QVBoxLayout(root)
        title = QLabel("<h1>SAEM TECH MOBILE</h1><p>Android USB servicing workstation</p>")
        layout.addWidget(title)
        row = QHBoxLayout()
        self.devices = QComboBox()
        self.devices.currentIndexChanged.connect(self.select_device)
        row.addWidget(self.devices, 1)
        refresh = QPushButton("Refresh devices")
        refresh.clicked.connect(self.refresh_devices)
        row.addWidget(refresh)
        fastboot = QPushButton("Check Fastboot")
        fastboot.clicked.connect(self.check_fastboot)
        row.addWidget(fastboot)
        layout.addLayout(row)
        self.info = QTextEdit()
        self.info.setReadOnly(True)
        self.info.setPlaceholderText("Device information appears here.")
        layout.addWidget(self.info, 1)
        self.remote = QLineEdit("/sdcard")
        layout.addWidget(QLabel("Phone path (shared storage only)"))
        layout.addWidget(self.remote)
        actions = QHBoxLayout()
        for label, callback in (("List files", self.list_files),
                                ("Copy phone files to PC", self.pull_files),
                                ("Send PC file to phone", self.push_file)):
            button = QPushButton(label)
            button.clicked.connect(callback)
            actions.addWidget(button)
        layout.addLayout(actions)
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        self.output.setPlaceholderText("ADB output and operation logs.")
        layout.addWidget(self.output, 1)
        self.setCentralWidget(root)
        self.statusBar().showMessage("Install Platform Tools, connect a phone and approve USB debugging.")
        self.refresh_devices()

    def refresh_devices(self):
        rows = self.bridge.devices()
        self.devices.clear()
        for serial, state, details in rows:
            self.devices.addItem(f"{serial} — {state}", serial)
        self.statusBar().showMessage(f"{len(rows)} ADB device(s) detected.")
        if rows:
            self.serial = rows[0][0]
            self.show_info()
        else:
            self.serial = None
            self.info.clear()

    def select_device(self, index):
        if index >= 0:
            self.serial = self.devices.currentData()
            self.show_info()

    def show_info(self):
        if self.serial:
            self.info.setPlainText(self.bridge.info(self.serial))

    def require_device(self):
        if not self.serial:
            QMessageBox.warning(self, "No device", "Connect and select an ADB-authorised phone first.")
            return False
        return True

    def check_fastboot(self):
        ok, output = self.bridge.fastboot_devices()
        QMessageBox.information(self, "Fastboot devices", output or ("No Fastboot device detected." if ok else output))

    def list_files(self):
        if not self.require_device():
            return
        ok, output = self.bridge.list_files(self.serial, self.remote.text().strip() or "/sdcard")
        self.output.setPlainText(output or ("Folder is empty." if ok else "Could not list this location."))

    def pull_files(self):
        if not self.require_device():
            return
        destination = QFileDialog.getExistingDirectory(self, "Choose backup destination", str(DATA / "backups"))
        if destination:
            ok, output = self.bridge.pull(self.serial, self.remote.text().strip(), destination)
            self.output.setPlainText(output or ("Transfer completed." if ok else "Transfer failed."))

    def push_file(self):
        if not self.require_device():
            return
        path, _ = QFileDialog.getOpenFileName(self, "Choose file to send")
        if path:
            ok, output = self.bridge.push(self.serial, path, self.remote.text().strip() or "/sdcard")
            self.output.setPlainText(output or ("Transfer completed." if ok else "Transfer failed."))
