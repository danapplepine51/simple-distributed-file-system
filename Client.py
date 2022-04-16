from threading import Thread
from typing import DefaultDict
import sys
import glob
import json
import random
import time

sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])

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
    def __init__(self, config_filename, id) -> None:
        self.config = readConfig(config_filename, id)
        self.server_size = len(self.config["list_server"])
        self.list_server = self.config['list_server']

    def read(self, filename):
        # random_id = random.randint(0, self.server_size - 1)
        random_id = 0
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
        # random_id = random.randint(0, self.server_size - 1)
        random_id = 0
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

    def run(self):
        terminate = False

        while not terminate:
            option_str = "Choose your option: 1.read 2.write 3.terminate: "
            option = input(option_str)

            if 'read' in option or '1' in option:
                filename = input("Name of file to read: ")
                content = self.read(filename)
                print("Content: " + content)

            elif 'write' in option or '2' in option:
                filename = input("Name of file to write: ")
                content = input("Content to write: ")
                self.write(filename, content)

            elif 'termiate' in option or '3' in option:
                terminate = True
        
    def read_test(self):
        filename = "file1"
        print("id: {}, content:{}".format(self.config['id'], self.read(filename)))

    def write_test(self):
        filename = "file1"
        content = "test" + self.config['id']
        print("id: {}, content:{}".format(self.config['id'], self.write(filename, content)))
    
    def multiple_test(self):
        self.write_test()
        self.write_test()
        self.read_test()
        self.write_test()
        self.read_test()
        self.write_test()
        self.write_test()
        self.write_test()
        self.read_test()
        self.read_test()
        self.read_test()
        self.read_test()

    def reading_heavy(self):
        for i in range(10):
            self.read_test()

    def writing_heavy(self):
        for i in range(10):
            self.write_test()

def test():
    client0 = Client('dfs_config.json', "0")
    client1 = Client('dfs_config.json', "1")
    client2 = Client('dfs_config.json', "2")
    
    th1 = Thread(target=client0.multiple_test, args=())
    th2 = Thread(target=client1.multiple_test, args=())
    th3 = Thread(target=client2.multiple_test, args=())
    th_lst = [th1, th2, th3]

    start = time.time()
    for th in th_lst:
        th.start()

    for th in th_lst:
        th.join()
    end = time.time()
    print("Elapsed: {}".format(end - start))
    
    # th1 = Thread(target=client0.write_test, args=())
    # th2 = Thread(target=client1.write_test, args=())
    # th3 = Thread(target=client2.read_test, args=())

    # th1.start()
    # th1.join()

    # th1.start()
    # time.sleep(0.01)
    # th2.start()
    # time.sleep(0.01)
    # th3.start()

    # th1.join()
    # th2.join()
    # th3.join()

if __name__ == '__main__':
    test()
    # id = sys.argv[1]
    # client = Client('dfs_config.json', id)
    # client.run()