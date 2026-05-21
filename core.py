import serial
import serial.tools.list_ports
import configparser
import os

class CoreMonitor:
    def __init__(self):
        self.port_serial = None
        self.port_buffer = ""
        self.log_file = None
        self.line_count = 0
        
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
            "show_columns": "datetime,timestamp,id,dlc,data",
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
        self.SHOW_COLUMNS = config["CONFIG"]["show_columns"].split(",")

    def get_ports(self):
        return [port.device for port in serial.tools.list_ports.comports()]

    def search_default_port(self):
        for port in serial.tools.list_ports.comports():
            if port.pid == self.DEFAULT_PID and port.vid == self.DEFAULT_VID:
                self.gui_label_info.config(text=f"Puerto por defecto encontrado: {port.device}", fg="green")
                return str(port.device)
        return "Desconectado"

    def update_port(self):
        if self.port_serial is not None and self.port_serial.is_open:
            self.port_serial.close()
        
        port_baudrate = self.gui_combobox_baudrate.get()
        if not port_baudrate.isdigit():
            self.gui_label_info.config(text="El baudrate debe ser un número", fg="red")
            return
        
        port_device = self.gui_combobox_port.get()
        port_baudrate = int(port_baudrate)
        
        try:
            self.port_serial = serial.Serial(port_device, port_baudrate, timeout=0)
            self.gui_label_info.config(text=f"Conectado al puerto {port_device} de baudrate {port_baudrate}", fg="green")
            self.line_count = 0
        except:
            self.port_serial = None
            self.gui_label_info.config(text=f"No se pudo conectar al puerto {port_device}", fg="red")

    def gui_close(self):
        if self.port_serial is not None and self.port_serial.is_open:
            self.port_serial.close()
        if self.log_file is not None:
            self.log_file.close()
        self.gui_window.destroy()

    def main(self):
        self.gui_create()
        self.gui_window.after(0, self.loop)
        self.gui_window.mainloop()