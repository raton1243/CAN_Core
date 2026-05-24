import serial
import serial.tools.list_ports
import configparser
import os

class CoreMonitor:
    def __init__(self):
        self.port_serial = serial.Serial()
        self.log_file = None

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
        except:
            self.port_serial = serial.Serial()
            return False