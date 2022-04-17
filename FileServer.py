from collections import defaultdict
from distutils.command.config import config
from readline import read_init_file
from threading import Lock, Thread
from queue import Queue

import glob
import sys
import json
import random
import os
from typing import List

# sys.path.insert(0, glob.glob('/project/song0254/csci5105/lib/thrift-0.15.0/lib/py/build/lib*')[0])
sys.path.insert(0, glob.glob('./lib/*')[0])

from thrift.transport import TSocket
from thrift.transport import TTransport
from thrift.protocol import TBinaryProtocol
from thrift.server import TServer

from SimpleDFS import FileService

def readConfig(filename, id):
    config = {}
    with open(filename, 'r') as json_file:
        json_data = json.load(json_file)
        server_data = json_data['server']
        config["id"] = id
        config["ip"] = server_data[id]["ip"]
        config["port"] = int(server_data[id]["port"])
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


class Server:
    def __init__(self, id, config_filename) -> None:
        self.config = readConfig(config_filename, id)
        self.ip = self.config["ip"]
        self.port = self.config["port"]
        self.id = self.config["id"]
        self.ip_coord = self.config['list_server'][0]['ip']
        self.port_coord = int(self.config['list_server'][0]['port'])
        self.is_coord = self.id == '0'
        self.num_read_quorum = self.config['read_quorum']
        self.num_write_quorum = self.config['write_quorum']
        self.list_server = []
        self.dfs_path = "DFS_Dir/" + self.id + "/"

        isExist = os.path.exists(self.dfs_path)
        if not isExist:
            os.makedirs(self.dfs_path)

        self.list_server = self.config['list_server']
        # print(self.list_server)
        ###### Coordinator Only ######
        if self.is_coord:
            self.request_queue_by_file = defaultdict(Queue)
            self.file_lock = defaultdict(Lock)


    #####################################
    ###### Client Request Function ######
    #####################################
    def read(self, filename, client_id) -> str:
        if self.is_coord:
            content = self.requestCoord(filename, None, 'r', client_id)
            return content
        else:
            transport = TSocket.TSocket(self.ip_coord, self.port_coord)
            transport = TTransport.TBufferedTransport(transport)
            protocol = TBinaryProtocol.TBinaryProtocol(transport)
            client = FileService.Client(protocol)

            transport.open()
            content = client.requestCoord(filename, None, 'r', client_id)
            transport.close()

            return content
    
    def write(self, filename, content, client_id) -> bool:
        if self.is_coord:
            succ = self.requestCoord(filename, content, 'w', client_id)
            return succ
        else:
            transport = TSocket.TSocket(self.ip_coord, self.port_coord)
            transport = TTransport.TBufferedTransport(transport)
            protocol = TBinaryProtocol.TBinaryProtocol(transport)
            client = FileService.Client(protocol)

            transport.open()
            succ = client.requestCoord(filename, content, 'w', client_id)
            transport.close()

            return succ

    def checkFiles(self) -> List[List[str]]:
        result = []
        for server in self.list_server:
            if server['ip'] == self.ip and server['port'] == self.port:
                msg = self.readFilesList()
                result.append(msg)
            else:
                transport = TSocket.TSocket(server['ip'], server['port'])
                transport = TTransport.TBufferedTransport(transport)
                protocol = TBinaryProtocol.TBinaryProtocol(transport)
                client = FileService.Client(protocol)

                transport.open()
                msg = client.readFilesList()
                result.append(msg)
                transport.close()
        return result

    ###################################
    ######### Helper Function #########
    ###################################
    def readVersion(self, filename) -> int:
        filepath = os.path.join(self.dfs_path, filename)
        isExist = os.path.exists(filepath)
        if isExist:
            with open(filepath, 'r') as file:
                version = int(file.readline())
        else:
            version = -1
        return version

    def readFilesList(self) -> List[str]:
        result = [self.id]
        for file in os.listdir(self.dfs_path):
            if os.path.isfile(os.path.join(self.dfs_path, file)):
                version = str(self.readVersion(file))
                result.append(file)
                result.append(version)
        return result

    ####################################
    ####### Coordinator Function #######
    ####################################
    def requestCoord(self, filename, content, op, client_id) -> str:
        if filename not in self.file_lock:
            self.file_lock[filename] = Lock()

        if filename not in self.request_queue_by_file:
            self.request_queue_by_file[filename] = Queue()
        
        result = "error"

        # Locked. Put to queue
        if self.file_lock[filename].locked():
            self.request_queue_by_file[filename].put((content, op, client_id))

            while not self.request_queue_by_file[filename].empty():
                # Waiting for the locked file
                while self.file_lock[filename].locked():                    
                    continue

                if self.request_queue_by_file[filename].empty():
                    break
                
                 # If the first element of queue matches with the client_id(since it's multi-threaded),
                 # the thread with the matched client_id will dequeue and execute
                if client_id == self.request_queue_by_file[filename].queue[0][2]:
                    # print(self.request_queue_by_file[filename].queue)
                    self.file_lock[filename].acquire()
                    (content, op, _) = self.request_queue_by_file[filename].get()
                    # print("acquired by: {} Client:{}".format(content, client_id))
                    if op == 'r':
                        result = self.readCoord(filename)
                        self.file_lock[filename].release()
                        return result
                    elif op == 'w':
                        result = self.writeCoord(filename, content)
                        self.file_lock[filename].release()
                        # print("write release() by: {} Client:{}".format(content, client_id))
                        return result
                    else:
                        return "error"                    
        else:
            if op == 'r':
                # self.file_lock[filename].acquire()
                result = self.readCoord(filename)
                # self.file_lock[filename].release()
                # print("read release() by: {} Client:{}".format(content, client_id))
                return result
                
            elif op == 'w':
                self.file_lock[filename].acquire()
                result = self.writeCoord(filename, content)
                # time.sleep(30)
                self.file_lock[filename].release()
                # print("write release() by: {} Client:{}".format(content, client_id))
                return result        
            else:
                return "error"

        # print("Shouldn't print")
        return "error"

    def readCoord(self, filename) -> str:
        server_list = random.sample(self.list_server, k=self.num_write_quorum)
        # server_list = [self.list_server[0]]
        current_version = -1
        recent_node_ip = ""
        recent_node_port = -1

        for server in server_list:
            if server['ip'] == self.ip and server['port'] == self.port:
                version = self.readVersion(filename)
                if version > current_version:
                    current_version = version
                    recent_node_ip = server['ip']
                    recent_node_port = server['port']
            else:
                transport = TSocket.TSocket(server['ip'], server['port'])
                transport = TTransport.TBufferedTransport(transport)
                protocol = TBinaryProtocol.TBinaryProtocol(transport)
                client = FileService.Client(protocol)

                transport.open()
                version = client.readVersion(filename)
                if version > current_version:
                    current_version = version
                    recent_node_ip = server['ip']
                    recent_node_port = server['port']
                transport.close()

        if version == -1:
            return "Cannot Find the File"

        if self.ip == recent_node_ip and self.port == recent_node_port:
            return self.readQuorum(filename)
        else:
            transport = TSocket.TSocket(recent_node_ip, recent_node_port)
            transport = TTransport.TBufferedTransport(transport)
            protocol = TBinaryProtocol.TBinaryProtocol(transport)
            client = FileService.Client(protocol)

            transport.open()
            content = client.readQuorum(filename)
            transport.close()
            return content
    
    def writeCoord(self, filename, content) -> bool:
        server_list = random.sample(self.list_server, k=self.num_write_quorum)
        # server_list = [self.list_server[0]]
        current_version = -1
        for server in server_list:
            if server['ip'] == self.ip and server['port'] == self.port:
                current_version = max(self.readVersion(filename), current_version)     
            else:
                transport = TSocket.TSocket(server['ip'], server['port'])
                transport = TTransport.TBufferedTransport(transport)
                protocol = TBinaryProtocol.TBinaryProtocol(transport)
                client = FileService.Client(protocol)

                transport.open()
                current_version = max(client.readVersion(filename), current_version)
                transport.close()
        
        result = "error"
        for server in server_list:
            if server['ip'] == self.ip and server['port'] == self.port:
                result = self.writeQuorum(filename, content, current_version)
            else:
                transport = TSocket.TSocket(server['ip'], server['port'])
                transport = TTransport.TBufferedTransport(transport)
                protocol = TBinaryProtocol.TBinaryProtocol(transport)
                client = FileService.Client(protocol)

                transport.open()
                result = client.writeQuorum(filename, content, current_version)
                transport.close()
        
        return result

    #####################################
    ########## Quorum Function ##########
    #####################################
    def readQuorum(self, filename) -> str:
        filepath = os.path.join(self.dfs_path, filename)
        isExist = os.path.exists(filepath)
        if not isExist:
            return "Not Found"
        else:
            with open(filepath, 'r') as file:
                file.readline()
                content = ''.join(line.rstrip() for line in file)
                return content
    
    def writeQuorum(self, filename, content, version) -> bool:
        filepath = os.path.join(self.dfs_path, filename)
        if version == -1:
            version = 1
        else:
            version += 1
        with open(filepath, 'w') as file:
            file.write(str(version) + '\n')
            file.write(content)
        return "Success!"

# I'll just leave here for the testing efficiency.
# You can boot up all the server with this method.
def local_bootup():

    th_lst = []
    for i in range(7):
        th = Thread(target=main, args=(str(i), 'Config_Files/dfs_config.json'))
        th.start()
        th_lst.append(th)

    for th in th_lst:
        th.join()

def main(id, config_file='Config_Files/dfs_config.json'):
    handler = Server(id, config_file)
    processor = FileService.Processor(handler)
    transport = TSocket.TServerSocket(host=None, port=handler.port)
    tfactory = TTransport.TBufferedTransportFactory()
    pfactory = TBinaryProtocol.TBinaryProtocolFactory()

    # server = TServer.TSimpleServer(processor, transport, tfactory, pfactory)

    # You could do one of these for a multithreaded server
    server = TServer.TThreadedServer(
        processor, transport, tfactory, pfactory)
    # server = TServer.TThreadPoolServer(
    #     processor, transport, tfactory, pfactory)
    try:
        print('Starting the server...')
        server.serve()
    except:
        print('Exception')

    print('done.')

if __name__ == '__main__':
    id = sys.argv[1]
    config_file = sys.argv[2]
    main(id, config_file)
    # local_bootup()