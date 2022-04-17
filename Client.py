from threading import Thread
from typing import DefaultDict
import sys
import glob
import json
import random
import time

# sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])
sys.path.insert(0, glob.glob('./lib/*')[0])

from thrift.transport import TSocket
from thrift.transport import TTransport
from thrift.protocol import TBinaryProtocol

from SimpleDFS import FileService

def readConfig(filename, id):
    config = {}
    with open(filename, 'r') as json_file:
        json_data = json.load(json_file)
        client_data = json_data['client']
        config["id"] = id
        config["ip"] = client_data[id]["ip"]
        config["port"] = int(client_data[id]["port"])
        config["read_quorum"] = json_data["read_quorum"]
        config["write_quorum"] = json_data["write_quorum"]
        config["num_server"] = json_data["num_server"]

        server_list = []
        for id, server_id in enumerate(json_data['server']):
            if id >= config["num_server"]:
                break
            server_list.append(json_data['server'][server_id])

        config["list_server"] = server_list

    return config

class Client:
    def __init__(self, id, config_filename='Config_Files/dfs_config.json') -> None:
        self.config = readConfig(config_filename, id)
        self.server_size = len(self.config["list_server"])
        self.list_server = self.config['list_server']

    def read(self, filename):
        random_id = random.randint(0, self.server_size - 1)
        # random_id = 0
        server_ip = self.list_server[random_id]['ip']
        server_port = self.list_server[random_id]['port']
        
        transport = TSocket.TSocket(server_ip, server_port)
        transport = TTransport.TBufferedTransport(transport)
        protocol = TBinaryProtocol.TBinaryProtocol(transport)
        client = FileService.Client(protocol)

        transport.open()
        content = client.read(filename, self.config['id'])
        transport.close()
        return content

    def write(self, filename, content):
        random_id = random.randint(0, self.server_size - 1)
        # random_id = 0
        server_ip = self.list_server[random_id]['ip']
        server_port = self.list_server[random_id]['port']
        
        transport = TSocket.TSocket(server_ip, server_port)
        transport = TTransport.TBufferedTransport(transport)
        protocol = TBinaryProtocol.TBinaryProtocol(transport)
        client = FileService.Client(protocol)

        transport.open()
        succ = client.write(filename, content, self.config['id'])
        transport.close()
        return succ

    def showFiles(self):
        random_id = random.randint(0, self.server_size - 1)
        # random_id = 0
        server_ip = self.list_server[random_id]['ip']
        server_port = self.list_server[random_id]['port']
        
        transport = TSocket.TSocket(server_ip, server_port)
        transport = TTransport.TBufferedTransport(transport)
        protocol = TBinaryProtocol.TBinaryProtocol(transport)
        client = FileService.Client(protocol)

        transport.open()
        result = client.checkFiles()
        transport.close()
        return result

    def run(self):
        terminate = False

        while not terminate:
            option_str = "Choose your option: 1.read 2.write 3.show_files 4.terminate: "
            option = input(option_str)

            if 'read' in option or '1' in option:
                filename = input("Name of file to read: ")
                content = self.read(filename)
                print("Content: " + content)

            elif 'write' in option or '2' in option:
                filename = input("Name of file to write: ")
                content = input("Content to write: ")
                print(self.write(filename, content))
            
            elif 'show' in option or '3' in option:
                result = self.showFiles()
                for lst in result:
                    print(lst)

            elif 'termiate' in option or '4' in option:
                terminate = True

if __name__ == '__main__':
    id = sys.argv[1]
    config_file = 'Config_Files/dfs_config.json'
    if len(sys.argv) == 3:
        config_file = sys.argv[2]
    client = Client(id, config_file)
    client.run()