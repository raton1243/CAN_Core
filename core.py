import serial
import serial.tools.list_ports
import configparser
import os
import struct
from datetime import datetime

class CoreMonitor:
    def __init__(self):
        self.port_serial = serial.Serial()
        self.log_file = None
        self.flush_line_counter = 0
        self.can_values = {
            "line": 0,
            "hour": "",
            "stdid": "",
            "extid": "",
            "ide": False,
            "rtr": False,
            "dlc": 0,
            "timestamp": 0,
            "data": ""
        }

        if not os.path.exists("config.ini"):
            self.create_config()
        self.read_config()

    def create_config(self):
        config = configparser.ConfigParser()
        config["CONFIG"] = {
            "baudrate": 115200,
            "baudrate_list": "230400,115200,57600,38400,19200,9600",
            "pid": 14155,
            "vid": 1155,
            "loop_ms": 50,
            "max_log_lines": 100,
            "flush_interval": 10,
            "columns_treeview": "line,hour,stdid,extid,ide,rtr,dlc,timestamp,data",
            "columns_log": "line,hour,stdid,extid,ide,rtr,dlc,timestamp,data"
        }
        with open("config.ini", "w") as configfile:
            config.write(configfile)

    def read_config(self):
        config = configparser.ConfigParser()
        config.read("config.ini")
        self.DEFAULT_BAUDRATE = int(config["CONFIG"]["baudrate"])
        self.BAUDRATE_LIST = config["CONFIG"]["baudrate_list"].split(",")
        self.DEFAULT_PID = int(config["CONFIG"]["pid"])
        self.DEFAULT_VID = int(config["CONFIG"]["vid"])
        self.LOOP_MS = int(config["CONFIG"]["loop_ms"])
        self.MAX_LOG_LINES = int(config["CONFIG"]["max_log_lines"])
        self.FLUSH_INTERVAL = int(config["CONFIG"]["flush_interval"])
        self.COLUMNS_TREEVIEW = config["CONFIG"]["columns_treeview"].split(",")
        self.COLUMNS_LOG = config["CONFIG"]["columns_log"].split(",")

    def get_ports(self):
        return [port.device for port in serial.tools.list_ports.comports()]

    def search_default_port(self):
        for port in serial.tools.list_ports.comports():
            if port.pid == self.DEFAULT_PID and port.vid == self.DEFAULT_VID:
                return port.device
        return None

    def update_port(self, device, baudrate):
        if self.port_serial.is_open:
            self.port_serial.close()

        try:
            self.port_serial = serial.Serial(device, baudrate, timeout=0)
            return True
        except Exception:
            self.port_serial = serial.Serial()
            return False

    def read_port(self):
        if self.port_serial.is_open and self.port_serial.in_waiting >= 32:
            return self.port_serial.read(32)
        return None

    def process_can_message(self, data, line_count):
        std_id, ext_id, ide, rtr, dlc, timestamp, can_data = struct.unpack('<IIIIII8s', data)

        self.can_values["line"] = line_count
        self.can_values["hour"] = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        self.can_values["stdid"] = hex(std_id)
        self.can_values["extid"] = hex(ext_id)
        self.can_values["ide"] = bool(ide)
        self.can_values["rtr"] = bool(rtr)
        self.can_values["dlc"] = dlc
        self.can_values["timestamp"] = timestamp
        self.can_values["data"] = can_data[:dlc].hex(' ').upper()

        return self.can_values

    def create_log_file(self, file_route):
        if not file_route:
            return False

        try:
            self.log_file = open(file_route, "w", encoding="utf-8")
            self.log_file.write(",".join(self.COLUMNS_LOG) + "\n")
            return True
        except Exception:
            self.log_file = None
            return False

    def write_log_line(self):
        if not self.log_file:
            return

        try:
            filtered_values = [str(self.can_values[col]) for col in self.COLUMNS_LOG]
            self.log_file.write(",".join(filtered_values) + "\n")

            self.flush_line_counter += 1
            if self.flush_line_counter >= self.FLUSH_INTERVAL:
                self.log_file.flush()
                self.flush_line_counter = 0
        except Exception:
            self.close_log_file()

    def close_log_file(self):
        if self.log_file:
            try:
                self.log_file.close()
            except Exception:
                pass

            self.log_file = None